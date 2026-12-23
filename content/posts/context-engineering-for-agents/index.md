---
date: '2026-04-09T22:11:00+08:00'
lastmod: '2026-12-23T11:22:14+08:00'
title: "Lance Martin：Agent 上下文工程的四类方法"
summary: "Lance Martin 把管理上下文的做法归成四类：Write 存到窗口外，Select 取回相关内容，Compress 缩减，Isolate 分到别处处理。各有难点：记忆多了难挑准，摘要可能漏掉关键决定，多 Agent 的 token 用量最多可达普通聊天的 15 倍。"
tags: ["agent", "context-engineering"]
categories: ["好文分享"]
learning_status: done
---

Lance Martin 在 2025 年 6 月的 [《Context Engineering for Agents》](https://rlancemartin.github.io/2025/06/23/context_engineering/) 里，把当时各家 Agent 管理上下文的办法归成四类。他借用 Karpathy 的比喻：模型像 CPU，上下文窗口像内存，容量有限，上下文工程就是决定每一步往内存里放什么。周星星也用这组分类写过中文梳理，本站的[解读]({{< relref "/posts/why-context-engineering-needed" >}})侧重每个动作的得失。

Agent 跑得久，工具结果越积越多，可能超出窗口、变贵变慢，也可能让表现变差。原文引用 Drew Breunig 总结的四种出错方式：幻觉混进上下文，内容多到盖过训练所学，多余信息影响回答，前后内容互相矛盾。

![上下文工程的四类做法：Write 把信息写到窗口之外，Select 把相关内容取回，Compress 通过摘要或裁剪保留相关 token，Isolate 把上下文分到状态、环境或多个 Agent 中。](context-engineering-overview.png)

*图 1：原图，来源：[Context Engineering for Agents](https://rlancemartin.github.io/2025/06/23/context_engineering/)。四列依次是写出去、取回来、压缩、隔离，列内是具体手段。*

## Write：先存到窗口外

**草稿本**用在一次任务里。Anthropic 的多 Agent 研究系统一开始就把计划存起来，因为窗口超过 20 万 token 会被截断，计划不能丢。草稿本可以是一个文件，也可以是程序状态里的一个字段。

**记忆**跨会话使用。ChatGPT、Cursor 和 Windsurf 都会从对话里自动生成长期记忆。

## Select：需要时取回来

存了不等于会用，取什么同样关键。原文按保存的内容把记忆分成三种：

| 记忆类型 | 保存什么 | Agent 的例子 |
| --- | --- | --- |
| 语义记忆 | 事实 | 关于用户的事实 |
| 经历记忆 | 做过的事 | 过往的 Agent 动作 |
| 流程记忆 | 怎样做 | 系统提示 |

少量固定的规则可以每次都加载，例如 `CLAUDE.md` 和 Cursor 的规则文件。记忆一多，挑选就难了。Simon Willison 遇到过一次：他让 ChatGPT 画图，它却从记忆里翻出他的位置，画进了图里。

工具说明也要挑。工具太多、职责重叠，模型会不知道用哪个。原文引用的研究里，先按任务检索工具说明，选对工具的比例提高到约 3 倍。

代码检索则很难只靠一种办法。Windsurf 的 Varun 说，代码库越大，向量检索越不可靠，他们要同时用 grep、文件搜索、知识图谱，最后再按相关度重新排序。

## Compress：只留下还用得到的

**摘要**由模型来写。Claude Code 当时在用掉窗口的 95% 后自动压缩整段对话。摘要也可以用在局部，例如处理一次很长的搜索结果，或者在两个 Agent 交接时缩短内容。难点是不能漏掉关键的事件和决定，Cognition 为此专门微调了一个模型。

**裁剪**通常按规则直接删，例如去掉较早的消息。也有专门训练来做裁剪的模型，例如用于问答的 Provence。

更多做法和取舍见[上下文压缩]({{< relref "/concepts/context-compaction" >}})。

## Isolate：分到别处去处理

**分给子 Agent。** 每个子 Agent 用自己的窗口处理一个较窄的问题。Anthropic 报告，这样比单个 Agent 效果好，但 token 用量最多可达普通聊天的 15 倍，还要仔细写任务说明并协调结果。什么时候值得拆，见[子 Agent]({{< relref "/concepts/subagents" >}})。

**留在运行环境里。** Hugging Face 的 CodeAgent 让模型写代码来调用工具，代码在沙箱里运行。图片、音频这类大对象存成变量，以后再用，只把选出的结果交回模型。

**放在状态的其他字段里。** 程序状态可以分成几个字段，只有 `messages` 每轮都给模型看，其他字段需要时再取。

四类可以一起用。我的理解是，检查一套设计时可以沿着一条信息问三个问题：它还在吗，需要时取得到吗，交给下一个 Agent 之后够它做决定吗。
