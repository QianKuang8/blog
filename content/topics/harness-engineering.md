---
title: "Harness Engineering 阅读路径"
description: "从工具、权限、反馈、评估和可观测性，串起 Qian's Blog 中关于 Harness Engineering 的文章。"
summary: "模型周围的系统怎样影响结果：约束怎样被读到，工具和权限怎样设计，反馈怎样让 Harness 持续改进。"
lastmod: "2026-12-22T14:35:47+08:00"
---

模型能读写代码、调用工具以后，结果好坏越来越取决于它周围的系统：能读到哪些约束，能调用哪些工具、在什么权限下调用，修改以后能拿到什么反馈。这条路径的 {{< reading_path_count >}} 篇文章先看为什么要在 Harness 上投入，再看工具和权限怎样设计，最后看反馈、观测和自我改进。

## 先看结论

三个概念页综合了这条路径里最常要做的选择：

- [Agent 的权限与隔离]({{< relref "/concepts/agent-permissions" >}})：凭证和审批放在 Agent 碰不到的地方；模型分类器会漏判，隔离挡不住允许范围内的错事，两种手段可以叠加。
- [评估器校准]({{< relref "/concepts/evaluator-calibration" >}})：改 Harness 之前先确认评分可信，否则分数上涨可能只说明输出更合评分器的口味。
- [Skill：怎样写，怎样触发]({{< relref "/concepts/skill-design" >}})：正文重点写模型自己不知道的事实和坑，硬性限制交给工具检查。

{{% reading_path %}}

## 几篇相近的文章怎样区分

第一段的四篇都在回答“Harness 为什么重要”，路径末尾的三篇讨论自我改进：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Building Effective Agents]({{< relref "/posts/building-effective-agents" >}}) | Anthropic，2024-12 | 工作流和 Agent 怎样区分，什么时候值得增加调用次数和自主性，工具接口怎样设计 |
| [先加评价器，模型升级后再拆编排]({{< relref "/posts/harness-design-long-running-apps" >}}) | Anthropic，2026-03 | 一组实验：用独立的评价器检查生成结果、驱动返工，以及模型升级后怎样逐个移除组件 |
| [不手写代码，改为设计 Agent 的工作环境]({{< relref "/posts/harness-engineering-leveraging-codex-in-an-agent-first-world" >}}) | Ryan Lopopolo（OpenAI），2026-02 | 一个从空仓库开始、坚持由 Codex 写代码的五个月项目：怎样让 Agent 看到运行行为、找到长期约束 |
| [Harness 与 SDD]({{< relref "/posts/harness-engineering-vs-sdd" >}}) | 何艺萍，2026-03 | 执行环境和规范各管什么：工具再齐全，也补不上缺失的业务语义 |
| [反馈写进产物、Harness 还是模型]({{< relref "/posts/a-taxonomy-of-self-evolving-agents" >}}) | Shilong Liu，2026-07 | 按反馈改写的对象，区分产物搜索、Harness 改进和模型学习 |
| [Agent 能改进自己的 Harness 吗]({{< relref "/posts/harness-engineering-for-self-improvement" >}}) | Lilian Weng，2026-07 | 从上下文管理到 Harness 代码，看失败证据、候选提案和回归验证怎样支持系统改进 |
| [区分递归改进和局部提分]({{< relref "/posts/self-evolving-agents-rsi" >}}) | 周星星，2026-07 | 沿相近的分类看具体研究，重点是预算对等、留出任务和递归改进的证据 |

前四篇先讲概念，再看两个案例，最后转到规范：Anthropic 的长任务实验侧重评价器和返工，OpenAI 的项目侧重让运行环境可读、可验证，何艺萍说明缺少契约时，执行环境再完善，Agent 仍可能实现错。

## 连着读能看出什么

**组件都是为了补某一种失败，模型变了就要复查。** 长任务实验在模型升级后逐个移除组件，再看结果有没有变差。Claude Code 把待办改成支持依赖的 Task，把代码搜索从向量索引改为 Grep。OpenAI 把反复出现的审查意见写成可以执行的检查，减少人重复指出同一个问题。

**权限的两种思路承担不同的风险。** Auto Mode 靠分类器判断，减少误拦的第二阶段也放过了更多危险动作。Meta Muse 把凭证和授权放到容器外，Agent 拿到的只是替身，请求获准出网时才换成真实凭证。

**提分要先问来源。** Deep Agents 固定模型，把 Terminal Bench 2.0 从 52.8 提高到 66.5，但没有把增益分到每项改动上。自我改进的研究还要排除额外的搜索预算和挑选任务带来的偏差。

读完这条路径，应该能回答三个问题：一次失败该通过补信息、补工具、补反馈还是收紧权限来处理；模型升级以后，哪些 Harness 组件应该重新检查甚至移除；一项 Harness 改动带来的提分，怎样排除预算和任务选择带来的偏差。

## 继续探索

- [harness-engineering 标签]({{< relref "/tags/harness-engineering" >}})
- [agent 标签]({{< relref "/tags/agent" >}})
- [Agent 评估阅读路径]({{< relref "/topics/agent-evals" >}})：继续看评分方法、公开基准的误差和回归检查。
