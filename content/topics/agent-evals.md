---
title: "Agent 评估阅读路径"
description: "从评分方法、公开基准到开发流程中的回归检查，串起 Qian's Blog 中关于 Agent 评估的文章。"
summary: "分数来自什么任务、依据什么证据判分、能支持什么结论，以及评估怎样进入日常修改。"
lastmod: "2026-12-22T14:35:47+08:00"
---

改了一条提示，Agent 的任务成功率提高了，这个改动能不能上线？要回答这个问题，需要知道分数来自哪些任务、评分器检查了什么证据、重复运行时结果是否稳定。这条路径的 {{< reading_path_count >}} 篇文章先看评估方法，再看公开基准和产品自建评测各能测出什么，最后看评估怎样进入开发流程。

## 先看结论

这条路径的结论集中在概念页 [评估器校准]({{< relref "/concepts/evaluator-calibration" >}})：

- 先读一批已评分的记录，确认评分可信，再相信分数的涨跌。
- 能用程序判的先用程序；要用模型评的，一个维度一个评估器，并与人工标注对齐。
- 某道题重复多少次都失败时，先怀疑题目和评分器；训练题上涨、留出题持平时，先怀疑过拟合。

{{% reading_path %}}

## 几篇相近的文章怎样区分

五篇文章都在讲怎样做评估，评估的对象各不相同：

| 文章 | 原文 | 评估什么 |
| --- | --- | --- |
| [Anthropic 的 Agent 评估指南]({{< relref "/posts/demystifying-evals-for-ai-agents" >}}) | Mikaela Grace 等（Anthropic），2026-01 | 会调用工具、改变环境的 Agent：检查最终状态还是执行记录，评分器怎样选，重复运行的结果怎样解读 |
| [Eugene Yan 谈产品评估三步法]({{< relref "/posts/product-evals" >}}) | Eugene Yan，2025-11 | LLM 产品的输出质量：人工标注样本，校准 LLM 评估器，再让每次配置变更都经过评估 |
| [Google：行为评估断言中间动作]({{< relref "/posts/harness-engineering-behavioral-evaluations" >}}) | Taylor Mullen、Christian Gunderman（Google），2026-09 | Harness 改动以后，Agent 是否还执行关键的中间动作，例如完成前运行验证 |
| [Lance Martin：先校准评估，再用留出集约束自动改进]({{< relref "/posts/automating-eval-design-and-hillclimbing" >}}) | Lance Martin，2026-09 | 评估驱动的优化流程：评分器是否可信、单轮改动能否归因、留出样例怎样参与候选筛选 |
| [拆解 skill-creator]({{< relref "/posts/anthropic-skill-creator-breakdown" >}}) | riba2534，2026-02 | 一份 Skill：该触发时是否触发、不该触发时是否保持不动，用上以后产物是否好于基线 |

Anthropic 一篇的概念最完整，放在最前面；Eugene Yan 一篇把评估器校准展开成具体步骤。后三篇分别检查中间动作、自动优化循环与 Skill 质量，放在最后一段。

## 连着读能看出什么

**公开基准和内部评测各有代价。** 公开基准便于复现和比较，但固定题集在高分段的区分度会下降，题目相关材料也可能进入训练数据。CursorBench 这类内部评测取材于自己的会话，暴露风险较低，代价是构建和维护成本更高，外部也难以复现。

**该不该检查中间步骤，两边的条件其实接近。** Anthropic 提醒固定的工具调用顺序会误伤有效解法；Google 的两位作者专门断言中间动作，因为端到端总分说不清哪里坏了。只有一种最优解的简单任务可以严格检查动作，路径不固定时看结果。

**参与过挑选的留出集，不能再当最终测试。** Lance Martin 的自动改进流程和 skill-creator 的描述优化都用留出样例挑选候选版本，它承担的是验证集的作用，最终效果要另外验证。

读完这条路径，应该能回答三个问题：一个分数来自什么任务和评分器，能支持多强的结论；评估器自己出错时怎样发现；一次线上失败怎样变成下次修改之前要跑的检查。

## 继续探索

- [evals 标签]({{< relref "/tags/evals" >}})
- [Harness Engineering 阅读路径]({{< relref "/topics/harness-engineering" >}})：继续看评估结果怎样用来调整工具、反馈与执行流程。
