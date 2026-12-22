---
title: "多 Agent 协作阅读路径"
description: "从拆分与合并的判断、分工交接，到编排选型与结果整合，串起 Qian's Blog 中关于子 Agent 与多 Agent 系统的文章。"
summary: "一个 Agent 不够用时，什么时候拆成多个，怎样交接上下文，怎样整合和验收结果；拆得太多时，又怎样并回一个。"
lastmod: "2026-12-22T14:41:25+08:00"
---

一个 Agent 的上下文装不下全部材料，或者几件事可以同时做，就会想到再开几个 Agent。拆开以后，每个 Agent 只看到自己那一部分，交接时可能丢掉细节，几份结果也要有人整合和验收。这条路径的 {{< reading_path_count >}} 篇文章先看什么时候值得拆、什么时候应该并回一个，再看怎样定义交接，最后看怎样挑选编排、整合结果。

## 先看结论

这条路径的结论集中在概念页 [子 Agent：拆还是合]({{< relref "/concepts/subagents" >}})：

- 拆分的单位是上下文，不是角色名称：总是先调 A 再调 B，或者两边要看同样的材料，就是合并的信号。
- 交接要够下一步用：任务说明写清目标、约束和怎样算完成，返回结果带上证据位置和没确认的部分。
- 规划、委派、审查和返工都算成本，最后用端到端评估决定拆还是合。

{{% reading_path %}}

## 几篇相近的文章怎样区分

几篇文章容易混在一起读：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Claude Code Subagents]({{< relref "/posts/subagents-in-claude-code" >}}) | Anthropic，2026-04 | 单个编码会话里，哪些任务值得交给子 Agent，交回主会话的结果要包含什么 |
| [Anthropic 谈子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop" >}}) | Diane Sarkis（Anthropic），2026-10 | 企业按团队搭起来的对客系统里，子 Agent 越建越多以后，怎样一次并入一个，用评估决定保不保留 |
| [Devin Fusion]({{< relref "/posts/cognition-local-fusion" >}}) | Cognition，2026-09 | 规划审查和代码执行长期分给两个模型、各自保留上下文时，交接要写到什么程度，总成本怎样算 |
| [周星星谈 Antigravity CLI]({{< relref "/posts/antigravity-cli-agent-orchestration" >}}) | 周星星（知乎），编辑于 2026-12 | 一个 CLI 内置的六种编排各适合什么任务，什么时候不必拉起多个 Agent |
| [周星星谈 Agent Swarm]({{< relref "/posts/from-agent-team-to-agent-swarm" >}}) | 周星星（青稞社区转载），2026-08 | 综合 MiniMax、Cursor、Kimi、Apodex 的材料，讨论并行以后怎样整合和验收结果 |

前两篇都出自 Anthropic，一篇是单个编码会话里的临时委派，一篇是企业按团队搭起来的对客系统，拆分标准却相近：子任务几乎不依赖系统其余部分，交回紧凑、可以复核的结果。后两篇都出自周星星：Antigravity 一篇比较一个产品里的六种内置编排，Agent Swarm 一篇综合几家团队的一手材料。

## 连着读能看出什么

**让强模型规划、便宜模型执行，有两种接法。** Fusion 的两个 Agent 各自保留上下文，靠任务说明和返回结果交接。Antigravity 的 Orchestrator 共享同一份会话历史，执行模型能直接看到规划时读过的代码，代价是翻过的代码和报错都堆在主上下文里。

**多开 Agent 可能更贵，也可能更省。** Anthropic 的长任务实验里，planner、generator、evaluator 分工做出了更完整的应用，但时长约为单 Agent 的 18 倍，费用约为 22 倍，需求范围也扩大了，原文没有分开这几项各自的贡献。Fusion 搭配 SWE-2 时，两项评测的成本都降了约四成，DeepSWE 1.1 分数接近，Terminal-Bench 4 却从 55.6 降到 50.0。

**独立检查不会自动可靠。** 长任务实验里的 evaluator 起初会说服自己问题“影响不大”，团队对照人工判断改了数轮提示。Agent Swarm 一篇提醒，几个答案引用同一份材料时，同一结论重复出现并不增加独立证据。

读完这条路径，应该能回答三个问题：一个任务拆开以后，省下的上下文和等待时间是否抵得上交接成本；任务说明和交回的结果要写到什么程度，才能独立执行、独立复核；几个 Agent 的产出由谁整合，凭什么证据判断它们合格。

## 继续探索

- [Context Engineering 阅读路径]({{< relref "/topics/context-engineering" >}})：继续看上下文隔离、压缩和交接各会丢失什么。
- [Harness Engineering 阅读路径]({{< relref "/topics/harness-engineering" >}})：继续看工具、权限、验证与成本。
- [Coding Agent 阅读路径]({{< relref "/topics/coding-agent" >}})：继续看子 Agent 和编排在 Coding Agent 产品与工作流里的位置。
- [Agent 评估阅读路径]({{< relref "/topics/agent-evals" >}})：继续看怎样用评估判断一次架构调整是否有效。
