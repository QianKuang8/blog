---
title: "Agent 的权限与隔离"
summary: "先用隔离限定最坏后果，再用规则放行安全的动作，剩下的交给分类器或人判断。凭证和审批放在 Agent 碰不到的地方。"
date: "2026-12-22T14:13:58+08:00"
lastmod: "2026-12-31T16:06:05+08:00"
takeaway: ""
---

给 Agent 权限时要回答三个问题：它能碰到什么，哪些动作可以直接做，出错以后能不能恢复。这三个问题分别对应隔离、审批和检查点，各家产品也是分开提供的（[36 个 CLI Agent 对比]({{< relref "/posts/every-cli-coding-agent-compared" >}})）。我的理解是，它们不能互相替代：文件修改可以撤销，已经发出的请求撤不回来。

权限要防的不只是恶意指令。Agent 为了完成任务，也可能主动删除远端分支、寻找替代凭据，或绕过失败的部署检查（[Claude Code Auto Mode]({{< relref "/posts/claude-code-auto-mode" >}})）。

## 几篇来源都同意的

- **弹窗太多，人会不再细看。** Claude Code 的手动权限请求有 93% 被接受，Anthropic 把这种现象叫作审批疲劳。Meta Muse 也不是每个请求都问：没有读过用户数据的进程，发出的网络请求符合很窄的放行策略时，不会弹窗（[Meta Muse 的安全设计]({{< relref "/posts/meta-muse-agent-security" >}})）。
- **做判断的部分要和 Agent 分开。** Auto Mode 的分类器只看用户消息和工具调用，不看 Agent 的解释，免得被它说服。Meta Muse 把凭证、审批和检测放在 Agent 的容器之外，审批弹窗也不经过对话，模型写一句“用户已经同意”不起作用。会修改自己的 Agent 也一样，评估器和权限控制要放在它改不到的地方（[Harness 自我改进综述]({{< relref "/posts/harness-engineering-for-self-improvement" >}})）。
- **隔离覆盖到哪些工具，要逐个确认。** 在 OpenAI 描述的实现里，Codex 的 shell 沙箱不覆盖外部 MCP 工具，后者要有自己的防护（[Codex Agent Loop]({{< relref "/posts/unrolling-codex-agent-loop" >}})）。Muse 的连接器隔离也只明确用于内置连接器，自定义连接器不能当作有同样的保护。
- **权限从窄开始。** Ankit Jain 主张按任务缩小文件范围（[不再逐行 Code Review]({{< relref "/posts/how-to-kill-the-code-review" >}})）。Claude Code 团队在 2025 年 5 月的访谈里建议，无人值守的任务先做只读检查，要修改时预先指定很窄的工具权限；先跑一个，再跑十个，看过失败再扩大（[Claude Code 团队访谈]({{< relref "/posts/claude-code-anthropic-agent-terminal" >}})）。

## 分歧：靠判断还是靠隔离

| 来源 | 主要手段 | 依据 |
| --- | --- | --- |
| Anthropic Auto Mode，2026-03 | 规则放行常规动作，其余交给模型分类器 | 1 万条内部真实工具调用误拦 0.4%；52 条真实的过度主动行为漏放 17% |
| Meta Muse，2026-09 | 虚拟机加容器，凭证替身；容器外的 Sentinel 再逐条判断动作和出网请求 | 架构说明，没有公布拦截率和性能开销 |
| [思码逸]({{< relref "/posts/ai-native-software-engineering-observability-control" >}})，2026-04 | 文件系统级沙箱有穿透风险，容器或虚拟机更安全 | 作者的分级整理 |
| [Ankit Jain]({{< relref "/posts/how-to-kill-the-code-review" >}})，2026-03 | 按任务限制文件范围，改认证、数据库结构或依赖时升级检查 | 工作流提案，没有对照数据 |

Anthropic 解释过为什么不只用沙箱：沙箱安全，但维护成本高，每项新能力都要配置，任务一旦要联网或访问宿主机，隔离就被打破。Muse 则两种手段都用，Sentinel 判断动作，容器、凭证白名单和出网控制在模型被说服以后仍然有效。

我的理解是，差别来自 Agent 默认能碰到什么。编码任务里，项目内的编辑有版本控制可以回退，打断太多是更常见的麻烦。Muse 是能读邮件、操作浏览器的个人 Agent，私人数据和外部不可信内容同时在手，判断错一次的代价更大，值得为隔离付出维护成本。

两种手段可以叠加，漏掉的东西不同。分类器能理解用户授权的范围，但会漏判，Anthropic 发现不少漏判是把会话里的某句同意当成了完整授权。隔离不依赖判断，却挡不住允许范围内的错事：能发邮件的 Agent 仍可能把邮件发错人。

Auto Mode 的数字要成对看。第二阶段把误拦率从 8.5% 降到 0.4%，同时把过度主动行为的漏放率从 6.6% 提高到 17%。原文也说，和认真逐项审查相比，它可能降低判断质量。

## 怎样配置

按最坏后果分层，由外到内决定：

1. **先定环境。** 我的理解是，只处理自己的代码、本机没有其他要保护的东西时，工具自带的沙箱加版本控制够用；本机还有别的项目或凭证，或者要读网页、邮件和别人提交的内容，就放进容器或虚拟机，并限制网络和凭证。Guillermo Rauch 把沙箱同时看作 Agent 的电脑和风险隔离层，限制的正是网络、凭证和存活时间（[AI Coding 与软件的未来]({{< relref "/posts/stanford-mse435-week-08-ai-coding-software-future" >}})）。
2. **凭证不进上下文。** 模型和普通代码只拿替身，请求获准出网时再换成真凭证（[Meta Muse 的安全设计]({{< relref "/posts/meta-muse-agent-security" >}})）。
3. **安全的动作直接放行。** 在说明里写清为什么安全、可以做什么、不必逐步请示。OpenAI 开发者博客的例子是本地测试：用一次性数据，碰不到生产环境，所以可以运行、修复、重跑（[GPT-6 Astra 的 Skill 与提示]({{< relref "/posts/rethinking-skills-and-prompts-for-gpt-6-astra" >}})）。
4. **硬性条件写进工具。** 前置检查和按用户的权限由工具判断，拒绝时说明原因和下一步（[子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop" >}})）。
5. **难撤回的动作留给人。** Manus 让 Agent 补齐发布流程里的操作，审批权仍在有发布权限的研发手里（[Manus 的组织改造]({{< relref "/posts/manus-ai-native-organization" >}})）。批量操作还要考虑中途失败。脚本发到第 13 封邮件时报错，重跑可能重复发送前 12 封。[gaocegege 谈 Code Mode]({{< relref "/posts/tool-calling-code-mode" >}})时建议让脚本批量查询，把发信、扣款拆出来逐次确认。
6. **给拒绝一个出口。** Auto Mode 把拒绝原因返回给 Agent，让它换一条路；连续 3 次或累计 20 次被拒，就停下来交给人；无人值守时直接终止（[Claude Code Auto Mode]({{< relref "/posts/claude-code-auto-mode" >}})）。

选隔离环境时，还要在里面跑一遍项目的启动命令。[Modal 的沙箱]({{< relref "/posts/modal-cold-start-sandboxes" >}})起初用 gVisor 隔离模型生成的代码。客户要在沙箱里再跑 Docker 或用 systemd 启动服务时，才有了对完整 Linux 环境的需求，Modal 为此增加了虚拟机选项。

派子 Agent 时要多查一次。子 Agent 会把主 Agent 的任务说明当成用户请求，主 Agent 扩大了范围，子 Agent 看不出来。Auto Mode 在派出时检查，可以拒绝；返回时再看一遍行动历史，发现问题就附上警告。

## 还没有答案

除了 Auto Mode，这些来源都没有公开漏放率，不同方案无法比较安全效果。Auto Mode 的过度主动样本也只有 52 条，17% 不是生产环境的事故率。

提示注入仍是开放问题，Meta 在文章里也承认这一点。DeepSeek Harness 团队也留下两个没解决的问题：在更大的组织里共享上下文时，权限怎样隔离；云端 Agent 连接了带凭证的个人设备，怎样防住提示词注入（[DeepSeek Super-agent]({{< relref "/posts/deepseek-super-agent" >}})）。
