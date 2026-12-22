---
date: '2026-04-09T23:12:00+08:00'
lastmod: '2026-12-22T14:39:42+08:00'
title: "CursorBench：用团队真实会话评测模型"
summary: "Cursor 从自己团队的真实会话里出题：题面短，要改的代码多，平均 352 行、8 个文件。离线分数再用线上实验核对，防止评分器说对、开发者却觉得更差。"
tags: ["evals", "agentic-coding"]
categories: ["好文分享"]
learning_status: done
---

Cursor 在 2026 年 3 月的 [《How we compare model quality in Cursor》](https://cursor.com/en-US/blog/cursorbench) 里，讲了自己怎样比较模型：离线用内部评测集 CursorBench，线上用受控实验核对。

## 为什么不用公开基准

原文列了三个问题：

- **题目不像真实工作。** 多数 SWE 类基准仍以修 bug 为主，Terminal-Bench 偏向解谜，例如从棋盘找出最佳一步。
- **评分太窄。** 真实请求常有多种合理做法，公开基准要么把别的正确做法判错，要么加上人为的要求来消除歧义。
- **题目泄漏。** SWE-bench Verified、Pro 和 Multilingual 都取自公开仓库，会进入训练数据。OpenAI 已经停止报告 SWE-bench Verified，见 [OpenAI 对 SWE-bench Verified 的审查]({{< relref "/posts/why-swe-bench-verified-no-longer-measures-frontier-coding-capabilities" >}})。

结果是，对开发者来说差别很大的模型，在公开基准的高分段分不开，有时 Haiku 能追平甚至超过 GPT-5。

## 题目从哪里来

Cursor Blame 能查到一段提交的代码来自哪次 Agent 请求，于是每道题天然配好了开发者的原话和最终采用的代码。许多题目来自内部代码库和受控来源，模型不容易提前见过；题库每隔几个月更新一次。

![CursorBench-3 与 SWE-bench Verified、Multilingual、Pro 的任务特征对比：左图是标准补丁平均改动行数，右图是题面描述平均长度；CursorBench-3 改动行数最多，描述最短。](task-scope-vs-public-benchmarks.png)

*图 1：原图，来源：[How we compare model quality in Cursor](https://cursor.com/en-US/blog/cursorbench)。橙色是 CursorBench-3：要改的代码最多，题面最短。*

题面故意保持简短，因为开发者平时就这样对 Agent 说话。题目也包括在多工作区的 monorepo 里干活、查生产日志、跑长时间实验。

![CursorBench 各版本任务规模：平均改动行数从 CursorBench-0 的 163 行增长到 CursorBench-3 的 352 行，平均文件数从 3 个增长到 8 个。](task-size-over-versions.png)

*图 2：原图，来源同上。每个版本上面一条是平均代码行数，下面一条是平均文件数，橙色是 CursorBench-3。从初版到第 3 版，行数从 163 增加到 352，文件从 3 个增加到 8 个。*

题面短，答案就不止一种，所以用 agentic grader 评分。我的理解是，这样不必要求和当初提交的代码一致。原文没有说明评分时怎样使用那份代码，也没有说明评分器和人工判断有多一致。怎样检查后一点，见概念页[评估器校准]({{< relref "/concepts/evaluator-calibration" >}})。

## 除了分数，还看用了多少 token

团队实际会看正确性、代码质量、效率和交互表现，这篇只公开了正确性，并把它和完成任务所用的 token 画在一起。

![CursorBench 得分与完成所用 token 中位数的散点图：横轴向右 token 越少，纵轴为得分；GPT-5.3 Codex 与 Opus 4.6 不同推理档位各连成一条线，GPT-5.4（high）得分最高。](score-vs-median-tokens.png)

*图 3：原图，来源同上。同一模型的不同推理档位连成一条线，越往右越省 token，得分随之下降。右上角最理想。*

## 用线上实验核对

有些退步离线测不出来：评分器觉得输出正确，开发者用起来却更差。Cursor 在真实流量上跟踪一组交互和输出质量信号，看它们是不是一起变好，不只盯一个指标。具体是哪些信号，原文没有公开。

![线上评测与 CursorBench 排名对照：左侧为线上评测分数（越低越好），右侧为 CursorBench 分数，连线没有交叉，两边的模型排序一致。](aligned-with-online-metrics.png)

*图 4：原图，来源同上。左侧线上分数越低越好，右侧 CursorBench 分数越高越好。连线没有交叉，图中九个模型在两边的排名完全一致。*

线上实验也用来判断一项功能值不值。改进语义搜索时，团队干脆把这个工具整个拿掉，看哪里变差，结果发现它在大型代码库里回答问题时最有用。

## 照搬之前

CursorBench 测的是 Cursor 工程团队自己的工作。我的理解是，可以借用的是方法：从真实请求和最终采用的代码出题，允许不同做法，再用线上结果核对；分数和排名换个团队未必成立。

当时的题目都能在一次会话里做完。Cursor 预计一年内大部分开发工作会转向长时间运行的 Agent，那时评分更贵，依赖外部服务的任务也更难重现，这两个问题原文都还没有答案。
