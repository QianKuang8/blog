---
date: '2026-06-05T21:34:00+08:00'
lastmod: '2026-12-23T11:27:42+08:00'
title: "周星星谈上下文工程：轮到哪个 Agent，就只给它这一步需要的信息"
summary: "周星星的例子说明上下文太多太少都不行：邮件助手只看到来信，回不出合适的话；编程助手被旧报错带偏，连写个数组反转都会跑题。他借 Lance Martin 的 Write、Select、Compress、Isolate 四个动作讲怎么管上下文，例如评估的 Agent 只看当前回答和评分标准。"
tags: ["context-engineering", "agent", "prompt-engineering"]
categories: ["好文分享"]
learning_status: done
---

周星星在 2025 年 9 月的 [《为什么我们需要 Context Engineering？》](https://zhuanlan.zhihu.com/p/1953085369328337945) 里，用一张图提出问题：很多 Agent 在协作，轮到其中一个干活时，该让它看到什么？

![多个子 Agent 组成的网络：绿色方框是各自执行任务的子 Agent，红色方框标出当前需要开始工作的子 Agent。](subagent-context-question.jpg)

*图 1：原图，来源：[为什么我们需要 Context Engineering？](https://zhuanlan.zhihu.com/p/1953085369328337945)。每个绿框是一个子 Agent，红框是现在要干活的那个。别人查到的信息，哪些该给它？*

## 太多不行，太少也不行

**太多。** 作者平时用 Cursor 写代码，对话里攒了很多报错以后，他只问一句“写个数组反转函数”，模型还在想之前的报错，回答跑题。他的习惯是，连续报错三次以上就新开一个对话。

他在 2024 年还让 Kimi 归纳网民评论：不超过 32K 时效果很好，超过以后只顾前面的观点，超过 100K 甚至出现乱码。这是当时那个模型的表现，不能当作今天的标准。

**太少。** 有人来信问“明天有空快速聊一下吗”。只看到这句话的助手会回“明天可以，请问几点？”。能看到日历、往来邮件和通讯录的助手，知道你明天排满了、对方是重要伙伴、平时说话很随意，就会回“我明天满了，周四早上有空，已经发了邀请”。

## 四个动作

作者借用 Lance Martin 的分类来讲做法，[那篇文章]({{< relref "/posts/context-engineering-for-agents" >}})本站也有解读。他说选它只是因为提出得早、简洁，不必纠结用哪种分类。

**Write：存到窗口外。** 例如 Manus 把计划写进 `todo.md`，边做边改。跨会话的信息存成长期记忆。在 LangGraph 里，也可以把 `todo` 做成状态里的一个字段，和对话消息分开：

```python
class OverallState(MessagesState):
    messages: Annotated[list, operator.add]
    todo: str
    answer: str
    step_index: int = Field(default=0)
```

**Select：需要时取回来。** 用户说“推荐个菜单”，就该想起他吃素。工具也要挑：两个工具都有 `date` 参数，一个要“2025年9月19日”，一个要“20250919”，放在一起模型就容易填错。可以先检索出最相关的 10 个工具，也可以像 [Manus]({{< relref "/posts/manus-context-engineering" >}}) 那样给工具名加统一前缀。

**Compress：太长就缩短。** 可以让模型写摘要，Claude Code 当时在用到窗口的 95% 时自动做这件事。也可以直接裁掉旧消息，或者删掉检索结果里和任务无关的句子。

**Isolate：分开放。** 原本要来回很多次的工具调用，可以写成一段代码在沙箱里一次跑完，中间过程不进对话。多个 Agent 也各看各的，下面就是一个例子。

## 例子：评估的 Agent 要看什么

作者设计过一个每天搜集新闻的 Agent，有三个角色加一个调度者：

![新闻检索 Agent 的流程图：从 start 进入 supervisor；supervisor 用条件边把任务交给 search 或 answer，search 完成后回到 supervisor；answer 之后进入 judge，judge 按评估结果回到 supervisor 或结束流程。](supervisor-flow.svg)

*图 2：重绘，来源同上，依据原文的 LangGraph 流程图整理，节点与连线不变，去掉了原图水印。search 负责搜索，answer 写回答，judge 打分，不合格就退回 supervisor。*

轮到 judge 时，作者认为不必给它前面所有的搜索结果，那只会干扰判断。给它当前的回答和评分标准就够了。

我的理解是，这取决于 judge 检查什么。如果只看表达和完整度，这样够了；如果要查事实对不对，就得把来源一起给它。

judge 打完分，意见怎样交回 supervisor？作者列了三种：写进系统提示，追加到消息里，或者存成文件按需读取。选哪种，看测试集上哪种效果好，也看成本：写进系统提示的话，开头每次都变，后面的内容就用不上缓存；作者认为，像 Manus 这样围绕 KV Cache 设计的团队肯定不会选它。

## 一个 Agent 还是多个

原文最后对比了两种看法。Anthropic 的研究系统用 Claude Opus 4 带多个 Sonnet 4 子 Agent，在自家内部的研究评测上比单个 Opus 4 高 90.2%，尤其擅长需要同时查很多方向的问题。Cognition 则反对把一件事拆给几个 Agent 同时写：做一个 Flappy Bird，一个画背景，一个做小鸟，拼起来风格完全不搭。

作者说技术还在变，没有唯一最优解；他的预测是以一个很强的主 Agent 为主，再带少量子 Agent，专门负责需要同时查很多方向的任务。更多来源的比较见[子 Agent]({{< relref "/concepts/subagents" >}})。
