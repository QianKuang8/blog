---
title: "多 Agent 协作阅读路径"
description: "从拆分与合并的判断、分工交接，到编排选型与结果整合，串起 Qian's blog 中关于子 Agent 与多 Agent 系统的文章。"
summary: "一个 Agent 不够用时，什么时候拆成多个，怎样交接上下文，怎样整合和验收结果；拆得太多时，又怎样并回一个。"
lastmod: '2026-12-10T17:51:12+08:00'
hideMeta: true
showToc: true
isCJKLanguage: true
---

一个 Agent 的上下文装不下全部材料，或者几件事可以同时做，就会想到再开几个 Agent。拆开以后，每个 Agent 只看到自己那一部分，交接时可能丢掉细节，几份结果也要有人整合和验收；拆得太多，又会出现提示词互相冲突、延迟上升。这条路径的 8 篇文章先看什么时候值得拆、什么时候应该并回一个，再看几种分工方式怎样定义交接，最后看怎样按任务挑选编排、整合并行产出的结果。

## 先分清几篇相近的文章

路径里有几篇文章容易混在一起读：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Claude Code Subagents]({{< relref "/posts/subagents-in-claude-code.md" >}}) | Anthropic，2026-04 | 单个编码会话里，哪些任务值得交给子 Agent，交回主会话的结果要包含什么 |
| [Anthropic 谈子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop.md" >}}) | Diane Sarkis（Anthropic），2026-10 | 企业按团队搭起来的对客系统里，子 Agent 越建越多以后，怎样一次并入一个，用评估决定保不保留 |
| [Devin Fusion]({{< relref "/posts/cognition-local-fusion.md" >}}) | Cognition，2026-09 | 规划审查和代码执行长期分给两个模型、各自保留上下文时，交接要写到什么程度，总成本怎样算 |
| [周星星谈 Antigravity CLI]({{< relref "/posts/antigravity-cli-agent-orchestration.md" >}}) | 周星星（知乎），编辑于 2026-12 | 一个 CLI 内置的六种编排各适合什么任务，什么时候不必拉起多个 Agent |
| [周星星谈 Agent Swarm]({{< relref "/posts/from-agent-team-to-agent-swarm.md" >}}) | 周星星（青稞社区转载），2026-08 | 综合 MiniMax、Cursor、Kimi、Apodex 的材料，讨论并行以后怎样整合和验收结果 |

前两篇都出自 Anthropic，场景不同：一篇是单个编码会话里的临时委派，一篇是企业按团队搭起来的对客系统。合并一篇也把 Claude Code 的用法当作按上下文拆分的例子，两篇的拆分标准相近：子任务几乎不依赖系统其余部分，交回紧凑、可以复核的结果。Fusion 和 Antigravity 的 Orchestrator 都让强模型规划、另一个模型执行，区别在上下文：Fusion 的两个 Agent 各自保留上下文；Orchestrator 共享同一份会话历史，执行模型能直接看到规划时读过的代码，代价是翻过的代码和报错都堆在主上下文里。后两篇都出自周星星：Antigravity 一篇比较一个产品里的六种内置编排，Agent Swarm 一篇综合几家团队的一手材料。

## 路径怎样展开

**先判断要不要拆。** Building Effective Agents 把多次调用的系统分成几种模式：路由处理分支，并行处理可独立完成的部分或多视角投票，orchestrator-workers 处理事先列不出全部子任务的工作，evaluator-optimizer 让一个调用生成、另一个检查。文章建议先找足够简单的方案，只有评估表明新增复杂度改善了结果，才继续增加步骤或自主性。Anthropic 的长任务实验在同一提示下比较单 Agent 与 planner、generator、evaluator 分工的完整 Harness：后者做出了更完整的应用，但时长约为 18 倍、费用约为 22 倍，需求范围也扩大了，原文没有分开这几项各自的贡献。独立 evaluator 起初也会说服自己问题“影响不大”、只做浅层测试，团队对照人工判断调整提示，迭代了数轮。模型升级后，作者逐个移除组件，去掉了 sprint 结构，保留了 planner 和 evaluator。合并一篇沿着同样的思路处理企业系统：子 Agent 只在三种情况下仍值得用，即上下文膨胀导致可测量的效果下降、需要并行处理、单 Agent 难以选对工具或提示词里有相互冲突的指令；具体保不保留，看并入后评估得分是否下降。

**再看怎样分工与交接。** 三篇的协作时间依次变长。Claude Code Subagents 讲单个会话里的临时委派：交回主会话的内容应包含结论、证据位置和未解决问题，并行修改前要先划分文件归属。Devin Fusion 让两个模型长期配对，解读用任务总账检查分工是否划算：执行变便宜以后，负责人补充说明、纠正实现和重新调查的轮次有没有增加。解读选取的 Astra 与 Astra + SWE-2 对比中，两项评测的成本都降了约四成，DeepSWE 1.1 的分数接近，Terminal-Bench 4 从 55.6 降到 50.0。DeepSeek Harness 团队的 Super-agent 设计让常驻的 Router 跨任务协调，Worker 在独立上下文里执行；任务归属确定以后，后续消息通过订阅直接送到 Worker，不必再由 Router 转发。

**最后看编排选型与结果整合。** Antigravity 一篇的解读把选型表归纳成三个问题：过程信息留在共享上下文里，还是隔离到独立窗口；下一步由模型在对话里决定，还是由脚本决定；结果由谁检验，检验者是否带着前一轮的思路。Agent Swarm 一篇讨论并行以后怎样得到一致的结果：拆任务时一并规定交付物，隔离上下文以后仍要共享全局约束，由运行时记录每项结果是否通过验收；几个答案引用同一份材料时，同一结论重复出现并不增加独立证据，要回到来源和推导过程判断。

读完这条路径，应该能回答三个问题：一个任务拆开以后，省下的上下文和等待时间是否抵得上交接成本；交给另一个 Agent 的任务说明和交回的结果，各自要写到什么程度，才能独立执行、独立复核；几个 Agent 的产出由谁整合，凭什么证据判断它们合格。

{{% reading_path %}}

## 继续探索

- [Context Engineering 阅读路径]({{< relref "/topics/context-engineering.md" >}})：继续看上下文隔离、压缩和交接各会丢失什么。
- [Harness Engineering 阅读路径]({{< relref "/topics/harness-engineering.md" >}})：继续看工具、权限、验证与成本。
- [Coding Agent 阅读路径]({{< relref "/topics/coding-agent.md" >}})：继续看子 Agent 和编排在 Coding Agent 产品与工作流里的位置。
- [Agent 评估阅读路径]({{< relref "/topics/agent-evals.md" >}})：继续看怎样用评估判断一次架构调整是否有效。
