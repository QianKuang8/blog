---
title: "Coding Agent 阅读路径"
description: "从执行循环、产品工作流到验收与审查，串起 Qian's blog 中关于 Coding Agent 的文章。"
summary: "从一个目标怎样变成跨文件修改，到生成速度提高以后，验收和审查怎样跟上。"
lastmod: "2026-12-10T15:33:54+08:00"
hideMeta: true
showToc: true
isCJKLanguage: true
---

Coding Agent 接到一个目标以后，会自己读代码、改多个文件、运行命令，再根据结果决定下一步。开发者的工作随之从逐行编写，转向说明目标、提供上下文和检查交付。这条路径的 14 篇文章先拆开 Agent 的执行循环、建立全局地图，再看几款产品的设计、团队工作流和生成之后的交付环境，最后讨论生成速度提高以后，验收和审查怎样跟上。

## 先分清几篇相近的文章

路径里有三篇文章都在解释执行循环，另有两篇 Claude Code 团队的访谈，相隔一年多：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Anthropic 介绍 Agentic Coding]({{< relref "/posts/introduction-to-agentic-coding.md" >}}) | Anthropic，2025-10 | 从使用者的角度看，一个高层目标怎样变成跨文件修改，开发者还要提供哪些上下文和验收标准 |
| [Coding Agent 的六个组件]({{< relref "/posts/components-of-a-coding-agent.md" >}}) | Sebastian Raschka，2026-04 | 从实现者的角度，用一个简化的 Python Agent 拆出六类组件，说明各自的输入和输出 |
| [Codex Agent Loop]({{< relref "/posts/unrolling-codex-agent-loop.md" >}}) | Michael Bolin（OpenAI），2026-01 | 一个生产系统的请求细节：工具结果怎样对应到调用，历史怎样保持缓存前缀，压缩怎样重建输入 |
| [Latent Space 访谈 Claude Code 团队]({{< relref "/posts/claude-code-anthropic-agent-terminal.md" >}}) | Latent Space，2025-05 | 功能放在模型、运行框架还是外部工作流里，终端为什么方便接入脚本和 CI |
| [Claude Code 团队怎样用 Claude Code]({{< relref "/posts/how-claude-code-team-uses-claude-code.md" >}}) | Claude 官方频道，2026-09 | 团队成员把目标交给 Agent 以后，注意力怎样转向验证、审查和真实反馈 |

前三篇按抽象程度排列：Anthropic 的入门文章先给出“目标、上下文、修改、验证”的整体印象，六个组件一篇把这个循环拆开，Codex 一篇再落到一个生产系统的请求格式。读完这三篇再看八个层级和 CLI 选型，功能表里的条目就能对应到循环中的具体环节；层级表的后几级则延伸到跨会话的经验沉淀和多任务协调。两篇 Claude Code 访谈放在第二段开头，连着读，可以看到同一个团队怎样从逐次确认工具调用和权限，转向委派整个目标，验证、审查和真实反馈也随之承担更多工作。

## 路径怎样展开

**先建立全局地图。** 前三篇见上表。八个层级一篇是作者的经验框架，适合用来检查自己的工作流缺了哪一类能力：项目知识、自动反馈，还是任务协调；作者也说明这个顺序并不严格。CLI 选型一篇的原文是 2026 年 2 月的盘点，列出 36 个终端 Agent 的功能表，具体功能和排序只代表当时的状态；解读的重点是读表的方法：先把 MCP、子 Agent、headless、沙箱这些条目对应到执行循环的环节，再用同一组真实任务比较候选产品。

**再看产品和工作流。** 两篇 Claude Code 访谈之后，会话管理一篇补上日常操作：长会话里什么时候继续、回退、清空、压缩或委派，各自要保住哪些信息。Antigravity 一篇从一个会话扩展到多个 Agent：六种内置编排在上下文共享还是隔离、由谁检验结果上各不相同，可以据此判断一项任务该派子 Agent、换新窗口复查，还是交给消息板或脚本调度。Cursor 团队 2024 年的访谈换到编辑器内的循环：预测下一次编辑、用 Apply 模型应用修改，以及怎样审查一个大 diff；其中的编辑技术在代码编辑路径里有更细的展开。美团一篇是一个 31 万行存量代码库的团队案例：先圈定高危方向、让 AI 定向排查技术债，再统一分层与业务建模规范并写进 Rule 和 Skill，然后用复杂样例沉淀迁移 SOP；测试的范围和风险由人界定。Stanford Week 8 把视角推到代码生成之后：部署、长时任务的状态与恢复，以及沙箱和权限。

**最后看验收与审查。** tisonkun 的文章讨论在质量要求高的软件里，代码能编译、测试通过以后还差什么：现有结构和过度抽象会被 Agent 沿用，需求里没有写出的判断要靠人补，只追随实现的测试难以约束修改，审查带宽也成为限制。Ankit Jain 的文章给出一种应对：把人工检查前移到规范和验收标准，让分层的自动检查和独立验证承担更多工作。这篇解读也指出，各层检查依据同一份有遗漏的规范时，可能一起漏掉同一个问题；原文没有给出对照实验。SWE-bench、CursorBench 等评测方法放在 Agent 评估路径里。

读完这条路径，应该能回答三个问题：交给 Agent 的任务缺了哪类信息时容易出错；一次修改从生成到可信，需要哪些证据；审查跟不上时，哪些检查可以前移或交给自动化，哪些仍要人直接阅读。

{{% reading_path %}}

## 继续探索

- [agentic-coding 标签]({{< relref "/tags/agentic-coding" >}})
- [代码编辑阅读路径]({{< relref "/topics/code-editing.md" >}})：继续看修改怎样写回文件，以及下一处编辑怎样预测。
- [Agent 评估阅读路径]({{< relref "/topics/agent-evals.md" >}})：继续看 SWE-bench、CursorBench 等评测能测出什么。
