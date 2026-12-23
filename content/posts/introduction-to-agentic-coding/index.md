---
date: '2026-04-06T10:40:00+08:00'
lastmod: '2026-12-23T11:22:14+08:00'
title: "Anthropic 介绍 Agentic Coding：Agent 跑循环，开发者定约束"
summary: "和聊天助手相比，agentic coding 由 Agent 自己找代码、跨文件修改、跑测试再调整，开发者负责定目标和审查改动。Rakuten 的案例连续工作约七小时，期间只有少量人工指导；原文建议先从补测试、写文档、常规重构和需求清楚的功能开始。"
tags: ["agentic-coding"]
categories: ["好文分享"]
learning_status: done
---

Anthropic 在 2025 年 10 月的 [《Introduction to agentic coding》](https://claude.com/blog/introduction-to-agentic-coding) 里，面向刚接触的人解释 agentic coding 是什么：给一个目标，Agent 自己拆步骤、读文件、改代码、跑测试，再根据结果调整，直到完成。文章也是 Claude Code 的产品介绍，早期的设计想法可以看[团队访谈]({{< relref "/posts/claude-code-anthropic-agent-terminal" >}})。

## 三代工具，差别在谁做中间的步骤

| 工具 | 能看到什么 | 开发者还要做什么 |
| --- | --- | --- |
| 自动补全 | 当前文件和附近几个文件 | 自己写，逐段接受建议 |
| 聊天助手 | 粘贴进去的代码和报错 | 搬文件、把建议抄回去、保证各处一致 |
| Agentic coding | 整个项目，还能运行命令 | 说清目标，审查计划和改动 |

原文举例，要重构一个被 30 个文件引用的模块，用聊天助手就得把文件一个个贴进去，自己记住哪些改过。给出的建议可能都对，搬运仍是人工的。

## 以“给 API 加认证”为例

Agent 先看现有的路由怎样定义，哪些接口需要保护，项目里是不是已经有认证中间件，会话该在哪里管理，然后列出计划。计划会随着新发现调整。

接着动手。加认证往往要同时改路由、中间件、数据库结构、客户端代码、文档和测试。这些改动放在一个任务里做，再用测试检查有没有漏掉的地方。

开发者的工作从“写代码、跑测试、看报错、再改”变成“定目标、看改动、批准”。Claude Code 默认在修改文件前请求批准，并显示具体改动。

![Claude Code 终端会话：读取两个 GraphQL resolver 文件，定位 N+1 查询所在行，再运行脚本测得 10 个用户共 51 次查询。](claude-code-terminal-session.png)

*图 1：原图，来源：[Introduction to agentic coding](https://claude.com/blog/introduction-to-agentic-coding)。任务是找出 N+1 查询并改成批量加载。Agent 读完两个文件，标出四处问题的行号，再运行脚本，测得 10 个用户、每人 5 篇文章要查 51 次。截图到测量为止，没有显示修复过程。*

## Rakuten 的七小时

Rakuten 的工程师让 Claude Code 在 vLLM 里实现一种激活向量提取方法。vLLM 有 1,250 万行代码，混用 Python、C++ 和 CUDA。Claude Code 连续工作了七小时，工程师说自己没写代码，只偶尔给些指导。最终结果和参考方法相比，数值准确度达到 99.9%。

文章还引用了 Rakuten 的其他数据，例如新功能交付从 24 天缩短到 5 天。这些都是客户案例里的数字，原文没有说明怎样统计。

我的理解是，有参考方法可以对照，是这个任务适合长时间自主运行的重要条件：Agent 有办法判断离目标还差多少。如果目标只是“改善架构”，Agent 就没法判断什么时候算做完，要先由人写出验收标准。

原文建议从容易见效的活开始：给没有覆盖的代码补测试，给旧系统写文档，做常规重构，实现需求已经清楚的功能。
