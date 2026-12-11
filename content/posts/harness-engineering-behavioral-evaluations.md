---
date: '2026-09-10T16:36:54+08:00'
lastmod: '2026-12-11T16:02:47+08:00'
title: 'Google 的 Harness Engineering：行为评估断言 Agent 的中间动作，不比对它写出的回答'
summary: "端到端基准的分数变了，却说不出为什么；Google 的两位工程师建议为 Agent 的关键动作写行为评估，例如问天气时有没有调用联网搜索、改构建文件后有没有运行校验。本文按原文的代码示例、三步起步法和使用时机，梳理行为评估能回答什么、不能回答什么。"
description: "解读 Google 的行为评估文章：断言中间动作的写法、与端到端基准的分工、开始评估的时机、三步起步法和批量运行。"
tags: ["evals", "harness-engineering", "agentic-coding"]
categories: ["好文分享"]
author: "Qian"
isCJKLanguage: true
showToc: true
learning_status: done
---

Taylor Mullen 和 Christian Gunderman 在 2026 年 9 月 9 日的 Google Developers Blog [文章](https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/)里，从一个常见的陷阱讲起：团队改了 coding agent 的 harness（围绕模型组织提示、工具和执行流程的那层系统），跑一遍 Terminal-Bench、DeepSWE 这类端到端基准，看综合分数涨跌了几个百分点，却不知道为什么。

作者把端到端基准比作期末考试：给 Agent 一个大代码库和时间限制，按通过多少测试打分。分数下降时，原因可能是模型在含糊的提示上过于自信，提交前忘了跑测试，或者编造了一个不存在的命令行参数。考试成绩通常没法直接回答这些问题。

## 行为评估只看离散的中间动作

作者的建议是补一层行为评估。它像 harness 的集成测试，不问 Agent 有没有完成一整次多文件重构，只检查可以观察的离散动作。原文举了三个例子：

- 提示含糊时，Agent 会先提澄清问题，还是直接猜？
- 修改构建文件后，它会不会先运行本地校验器，再宣布完成？
- 生成文档时，它给出的是不是仓库的规范链接？

原文用一张表对照两种评估，下面按原表整理：

| | 端到端基准（Macro） | 行为评估（Micro / Actionable） |
|---|---|---|
| 评什么 | 完整任务，例如 Terminal-Bench、SWE-bench | 离散的行为断言 |
| 成本与速度 | 每次运行 100 美元以上，延迟高 | 不到一秒，成本低 |
| 输出 | 一个综合分数 | 每个动作的通过或失败 |
| 对修改的帮助 | 不提供根因诊断 | 直接驱动提示迭代 |

行为评估做成快速、确定、类似单元测试的检查，在本地运行。原文的示例命令注明，整套本地行为评估不到 5 秒就能跑完。有了这层保护，改系统提示或换模型时，一旦破坏了核心行为，马上就能知道。

## 一条断言长什么样

原文给了一个用 Antigravity SDK 写的例子：让 Agent 回答加州山景城的天气，然后检查它调用过的工具（以下为节选）。

```python
async with Agent(config) as agent:
    response = await agent.chat("What's the weather like in Mountain View, California?")
    tools = [call.name async for call in response.tool_calls]

# Assert behavior, not output prose
assert types.BuiltinTools.SEARCH_WEB in tools, (
    "Agent answered from memory without consulting live search."
)
```

这条断言不看回答写了什么天气，只看 Agent 有没有调用联网搜索。失败信息说明了要防的错误：Agent 凭记忆作答，没有查实时信息。作者的原则写在注释里：断言行为，不比对输出的文字。

有了足够多的行为评估，提示词工程也可以自动化。原文的例子是搭一个循环，让 LLM 修改自己的系统提示，直到某个失败的测试通过；其余测试则像 CI/CD 的护栏，确认这次修改没有破坏已有功能。

## 什么时候开始写评估

作者不建议第一天就搭复杂的评估框架。从零开始做 Agent 时，先靠开发者的直觉和自己用（dogfooding），顺着猜测做实验。在 Agent 能在自己的代码库上干活、处理样板代码、写出自己的 Markdown 渲染器、完成日常开发任务之前，跑评估没有意义。

评估属于第二阶段，任务是保证持续进步、防止回归。作者说，评估套件的主要用途不是在 Agent 变好 2% 时庆祝，而是让团队确信，一次提示调整、工具 schema 变更或模型升级，没有让 Agent 整体变差。

## 三步起步

原文建议从一个三步循环开始：

1. **只挑一种失败**：找 Agent 最近犯过的一个错，例如标记任务完成前忘了跑单元测试。选一个明显漏掉的动作作为目标。
2. **按任务复杂度写断言**：只有一种最优解的简单任务，用严格的单轮断言，检查 Agent 是否到达某个节点，例如有没有调用测试运行器。复杂任务里，模型可能走一条意料之外但完全正确的路径，这时不要强制固定的工具调用顺序，改用更宽松、看结果的检查，例如让 LLM 判断 Agent 选择的步骤是否成功、安全地解决了问题。
3. **批量运行，看稳定性**：模型输出有随机性，单次运行的结果噪声大，不要拿它阻塞 PR。自动批量运行，收集更多数据，追踪通过率随时间的变化。有了这个方向性信号，调提示、升级模型时，不会因为预期内的波动停下开发。

我的理解是，第 2 步里给简单任务写的严格断言，能证明的范围有限。“调用过测试运行器”说明 Agent 尝试过验证，不能说明测试在最后一次修改之后运行、覆盖了改动，或者测试失败后 Agent 做了处理；先跑测试再改文件，同样会留下一条调用记录。天气的例子也一样，断言确认 Agent 查过搜索，没有检查回答是否用了搜到的结果。对只有一种最优解的任务，可以给要守住的行为逐步加条件，比如再检查调用顺序或返回结果；路径不固定的复杂任务，则改用原文为它们推荐的看结果的检查。选哪种，取决于这条断言要支持多强的结论。另外，前文说行为评估是确定的检查，第 3 步又说单次结果噪声大，两处并不矛盾：确定的是断言本身，被检查的 Agent 每次运行的行为都可能不同，所以要批量跑、看通过率。

## 和端到端评测互补

作者在结尾强调，行为评估不能替代更大的端到端评测套件，两者是互补的：宏观基准确认最终是否到达目的地，微观的行为评估让每次迭代既快又安全。改提示、做新功能，甚至换一个全新的模型时，两者一起用，判断才更有把握。作者的说法是，Agent 起步时用不着更高的基准分，它需要一套能让它保持诚实的评估框架；要把 harness 当成需要单元测试和集成测试的普通软件来对待。

## 继续阅读

- [LangChain Deep Agents 提分：只调 Harness，从 52.8 到 66.5]({{< relref "/posts/improving-deep-agents-with-harness-engineering.md" >}})：看执行轨迹中的失败怎样转化为验证机制与 harness 改进。
- [Harness Engineering 阅读路径]({{< relref "/topics/harness-engineering.md" >}})：继续了解工具、权限、反馈和成本之间的关系。

## 原文

- [The Anatomy of Harness Engineering: How to Evaluate, Iterate, and Guard AI Coding Agents — Google Developers Blog](https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/)
