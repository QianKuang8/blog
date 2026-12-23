---
date: '2026-05-07T21:12:00+08:00'
lastmod: '2026-12-23T11:22:14+08:00'
title: "LangChain Deep Agents 提分：只调 Harness，从 52.8 到 66.5"
summary: "模型固定为 gpt-5.2-codex，LangChain 只改 Harness，Terminal Bench 2.0 从 52.8 升到 66.5。三处改动是：退出前提醒验证，提供环境信息并检测循环，只在规划和验证时用最高推理档，因为全程最高档反而会超时。"
tags: ["harness-engineering", "agent"]
categories: ["好文分享"]
learning_status: done
---

LangChain 在 2026 年 2 月的 [Improving Deep Agents with harness engineering](https://blog.langchain.com/improving-deep-agents-with-harness-engineering/) 里记录了一次逐轮改进：编码 Agent 用的模型不变，一直是 gpt-5.2-codex，只改系统提示、工具和中间件（在模型和工具调用前后插入的程序）。Terminal Bench 2.0 有 89 个任务，得分从 52.8 升到 66.5，排名从前 30 左右进到前 5。

## 先从失败记录里找原因

每次运行的动作、耗时和 token 都记录在 LangSmith。团队把分析过程做成一个 Skill：拉取运行记录，派多个 Agent 并行找错误，主 Agent 汇总并提出修改。人不是必须参与，但很有用，因为只对某一道题有效的修改，可能让其他题退步。

![Trace Analyzer Skill：从 LangSmith 拉取实验 trace，分批交给并行的子 Agent 分析错误，主 Agent 汇总发现，再由人审核，决定下一轮实验的修改。](trace-analyzer-skill.png)

*图 1：原图，来源：[Improving Deep Agents with harness engineering](https://blog.langchain.com/improving-deep-agents-with-harness-engineering/)。获取记录、并行分析、人工审核三步，得到下一轮要试的修改。*

## 改动一：结束前必须验证

最常见的失败是这样的：Agent 写完代码，自己重读一遍，觉得没问题，就停了，没有跑测试。

团队在提示里写明四步：规划、实现、验证、修复。验证时要跑测试、看完整输出，并且对照题目要求，不能只对照自己写的代码。

除了提示，他们还加了一段程序 `PreCompletionChecklistMiddleware`：Agent 准备退出时拦住它，提醒它按题目再检查一遍。

![Agent 单次运行内的自我验证：构建方案，对照任务规范运行测试，根据错误修正，循环直到正确。](self-verification-loop.png)

*图 2：原图，来源同上。写完之后要对照任务要求跑测试，有错就改，再跑一遍。*

## 改动二：告诉它环境，拉它出死循环

**环境信息。** 任务一开始，程序就把目录结构和可用工具（例如 Python 装在哪里）直接交给 Agent，省得它自己摸索出错。提示里还写明，代码会被自动测试检查，题目给的文件路径要一字不差。

**时间提醒。** 模型不擅长估计时间，而题目有严格时限，所以程序会提醒它时间不多了，该收尾验证了。

**循环检测。** 有些运行里，Agent 在同一个错误思路上小修小补十次以上。程序统计每个文件被改了多少次，超过设定次数就插入一句“考虑换个思路”。它只是提醒，模型仍可能坚持原来的做法。

作者认为，循环检测这类护栏是在绕开当前模型的弱点，模型变强以后多半就不需要了。

## 改动三：思考力气用在头尾

gpt-5.2-codex 有四档推理强度。全程用最高档 xhigh，得分只有 53.9%，因为推理越多越花时间，任务会超时；全程用 high 是 63.6%。

团队最后选了“推理三明治”：规划用 xhigh，中间写代码用 high，最后验证再用 xhigh。

![推理三明治：按时间预算，前 25% 用 xhigh 推理做规划与理解，中间 50% 用 high 推理构建和迭代，最后 25% 用 xhigh 推理做最终验证。](reasoning-sandwich.png)

*图 3：原图，来源同上。前后各四分之一的时间用最高档，中间一半用 high。*

原文说，不同分配方式的试跑结果差别不大，于是沿用了这个方案，最终得到 66.5%。我的理解是，这个分数不宜全部归功于三明治：原文没有给出每项改动单独贡献多少。

## 换个模型要重新调

团队用较早的 Harness 版本试过 Claude Opus 4.6，得到 59.6%。它比 Codex 低，因为没有为 Claude 做过同样的几轮改进。准备好环境信息、强调验证，这些思路换模型也适用，具体提示则要重新试。

要在自己的项目里照做，可以先学它的流程：收集失败记录，汇总反复出现的错误，再做针对性的修改。我的理解是，每次只改一处再跑全部任务，更容易看出哪项改动有效、有没有让别的任务退步。OpenAI 团队用类似思路[搭建 Codex 的工作环境]({{< relref "/posts/harness-engineering-leveraging-codex-in-an-agent-first-world" >}})，规模更大，可以对照着读。
