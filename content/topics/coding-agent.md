---
title: "Coding Agent 阅读路径"
description: "从执行循环、产品工作流到验收与审查，串起 Qian's Blog 中关于 Coding Agent 的文章。"
summary: "从一个目标怎样变成跨文件修改，到生成速度提高以后，验收和审查怎样跟上。"
lastmod: "2026-12-23T11:22:23+08:00"
---

Coding Agent 接到一个目标以后，会自己读代码、改多个文件、运行命令，再根据结果决定下一步。开发者的工作随之从逐行编写，转向说明目标、提供上下文和检查交付。这条路径的 {{< reading_path_count >}} 篇文章先拆开执行循环，再看几款产品和团队的工作流，最后讨论生成变快以后，验收和审查怎样跟上。

## 先看结论

没有时间逐篇读，可以先看三个概念页，它们综合了这条路径和其他专题的文章：

- [子 Agent：拆还是合]({{< relref "/concepts/subagents" >}})：翻很多材料但只要结论、互不阻塞的并行工作、不受实现过程影响的审查，适合交给子 Agent；先后依赖、要看同样材料的工作留在一起。
- [Agent 的权限与隔离]({{< relref "/concepts/agent-permissions" >}})：先用隔离限定最坏后果，再放行安全的动作，剩下的交给分类器或人判断。
- [代码编辑：输出格式与下一处预测]({{< relref "/concepts/code-edit-formats" >}})：片段小，又能用专用模型或推测解码时，可以整段重写，文件大时用不带行号的 diff。

{{% reading_path %}}

## 几篇相近的文章怎样区分

三篇文章都在解释执行循环，另有两篇 Claude Code 团队的访谈，相隔一年多：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Anthropic 介绍 Agentic Coding]({{< relref "/posts/introduction-to-agentic-coding" >}}) | Anthropic，2025-10 | 从使用者的角度看，一个高层目标怎样变成跨文件修改，开发者还要做哪些事：说清目标、审查改动、定验收标准 |
| [Coding Agent 的六个组件]({{< relref "/posts/components-of-a-coding-agent" >}}) | Sebastian Raschka，2026-04 | 从实现者的角度，用一个简化的 Python Agent 拆出六类组件，说明各自的输入和输出 |
| [Codex Agent Loop]({{< relref "/posts/unrolling-codex-agent-loop" >}}) | Michael Bolin（OpenAI），2026-01 | 一个生产系统的请求细节：工具结果怎样对应到调用，历史怎样保持缓存前缀，压缩怎样重建输入 |
| [Latent Space 访谈 Claude Code 团队]({{< relref "/posts/claude-code-anthropic-agent-terminal" >}}) | Latent Space，2025-05 | 功能放在模型、运行框架还是外部工作流里，终端为什么方便接入脚本和 CI |
| [Claude Code 团队怎样用 Claude Code]({{< relref "/posts/how-claude-code-team-uses-claude-code" >}}) | Claude 官方频道，2026-09 | 团队成员把目标交给 Agent 以后，注意力怎样转向验证、审查和真实反馈 |

前三篇按抽象程度排列：先是“目标、上下文、修改、验证”的整体印象，再把循环拆成组件，最后落到一个生产系统的请求格式。读完再看八个层级和 CLI 选型，功能表里的条目就能对应到循环中的具体环节。想知道评测分数能说明什么，见 Agent 评估路径里的 [SWE-bench Verified 审查]({{< relref "/posts/why-swe-bench-verified-no-longer-measures-frontier-coding-capabilities" >}}) 和 [CursorBench]({{< relref "/posts/cursorbench" >}})。

## 连着读能看出什么

**同一个团队，一年多里把注意力从过程移到了结果。** 2025 年的访谈讲怎样限定 Agent 能做的动作，再从只读任务逐步放开；2026 年的访谈里，团队回顾一年前还要逐次确认权限，现在更多是交出整个目标，由验证、审查和真实反馈把关。

**审查跟不上时，几篇文章给出的办法不同。** tisonkun 认为，需求里没写的判断要靠人补，追随实现的测试约束不了 Agent。Ankit Jain 主张把人工检查前移到规范和验收标准，后面交给分层的自动检查；我的理解是，各层依据同一份有遗漏的规范时，可能一起漏掉同一个问题。HTML 实践和建筑可视化则换了审查材料：长方案改成能比较、能标注的页面，三维场景按阶段看平面图、几何和近景渲染。

读完这条路径，应该能回答三个问题：交给 Agent 的任务缺了哪类信息时容易出错；一次修改从生成到可信，需要哪些证据；审查跟不上时，哪些检查可以前移或交给自动化，哪些仍要人直接阅读。

## 继续探索

- [agentic-coding 标签]({{< relref "/tags/agentic-coding" >}})
- [我的 Claude Code 状态栏配置]({{< relref "/posts/ai-coding-tools" >}})：把模型、上下文长度和 Git 状态放在一行里，方便在长会话中随时查看。
- [代码编辑阅读路径]({{< relref "/topics/code-editing" >}})：继续看修改怎样写回文件，以及下一处编辑怎样预测。
- [Agent 评估阅读路径]({{< relref "/topics/agent-evals" >}})：继续看 SWE-bench、CursorBench 等评测能测出什么。
