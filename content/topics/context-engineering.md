---
title: "Context Engineering 阅读路径"
description: "从历史线索、上下文选择和隔离，到文件系统、缓存与任务成本，串起 Qian's Blog 中关于 Context Engineering 的文章。"
summary: "从找回工作线索到减少无效搜索，理解上下文工程怎样影响 Agent 的任务质量与成本。"
lastmod: "2026-12-23T11:27:42+08:00"
---

Agent 每一步做得对不对，很大程度上取决于这一步的输入里有什么：任务目标、相关文件、工具说明、之前的执行结果。上下文工程决定哪些信息进入模型的窗口、以什么形式进入、什么时候移出。这条路径的 {{< reading_path_count >}} 篇文章先给出概念框架，再看具体机制，最后落到长任务的成本。

## 先看结论

三个概念页综合了这条路径里最常要做的选择：

- [上下文压缩]({{< relref "/concepts/context-compaction" >}})：摘要、外置和换窗再查，区别在于什么时候判断“哪些细节以后还用得到”；不管用哪种，都要给原始材料留一个找回的入口。
- [Prompt Caching]({{< relref "/concepts/prompt-caching" >}})：缓存复用的是从开头算起完全相同的前缀，稳定的内容放前面，状态变了就在后面追加。
- [子 Agent：拆还是合]({{< relref "/concepts/subagents" >}})：独立上下文能挡住搜索噪声，代价是交接时可能丢信息。

{{% reading_path %}}

## 几篇相近的文章怎样区分

五篇文章都以上下文工程为主题，回答的问题各不相同：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [轮到哪个 Agent，就只给它这一步需要的信息]({{< relref "/posts/why-context-engineering-needed" >}}) | 周星星，2025-09 | 用邮件助手和新闻 Agent 的例子说明上下文太多、太少都会出错，再讲写入、选择、压缩、隔离四个动作怎么做，以及评估的 Agent 该看到什么 |
| [Agent 上下文工程的四类方法]({{< relref "/posts/context-engineering-for-agents" >}}) | Lance Martin，2025-06 | 四类方法的原始分类，以及每类方法对应的工程做法 |
| [上下文工程的定义与失败排查]({{< relref "/posts/the-rise-of-context-engineering" >}}) | LangChain，2025-06 | 上下文工程的定义，以及怎样沿输入构造过程排查失败 |
| [状态存进文件系统，能力按需出现]({{< relref "/posts/effective-agent-design" >}}) | Lance Martin，2026-01 | 半年后的实践汇总：用计算环境保存状态、按需发现能力、缓存和交接 |
| [保住 KV Cache 命中率，把失败留在上下文里]({{< relref "/posts/manus-context-engineering" >}}) | Manus，2025-07 | 一个产品团队怎样处理缓存前缀、动作空间和失败记录 |

只读一篇，选周星星那篇：它用邮件助手、编程助手和新闻 Agent 的例子讲 Lance Martin 的四类方法，更容易代入具体任务。写提示词本身的做法，见路径里的第一篇；想看一份更基础的入门材料，有 [DAIR.AI 的提示工程指南]({{< relref "/posts/prompt-engineering-guide" >}})。

## 连着读能看出什么

**把资料存进文件，只解决了一半。** Manus、Cursor 和 LangChain 都把完整内容留在文件里，窗口中只放摘要和读取入口。Cursor 给出了效果：在调用了 MCP 工具的运行里，按需加载使总 token 减少 46.9%。LangChain 那篇补上另一半：信息存下来以后，还要靠检索找到、读回来才能用上。

**压缩和换窗，差别在什么时候做取舍。** Codex 原有的做法在压缩时就要决定以后用到哪些信息；新实验先记下进度、换一个窗口，再按需查询历史。

**省 token 的数字不能直接比较。** 后五篇的降幅各有分母：缓存读取的单价、冷缓存未命中率、用户 token 成本和单个任务的成本是不同的东西。Uber 那篇把成本拆到模型选择、工具调用和上下文路径，再用任务质量检验每项优化。

读完这条路径，应该能回答三个问题：一条信息该常驻窗口、按需读取，还是交给子任务处理；压缩历史时，丢掉哪些内容会让下一步出错；为了缓存命中调整上下文布局时，怎样同时检查任务质量。

## 继续探索

- [context-engineering 标签]({{< relref "/tags/context-engineering" >}})
- [agent 标签]({{< relref "/tags/agent" >}})
