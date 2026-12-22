---
date: '2026-06-05T21:30:00+08:00'
lastmod: '2026-12-22T14:41:56+08:00'
title: "Matt Pocock 的五个日常 Skills：从需求追问到架构改进"
summary: "Matt Pocock 把 Agent 看作一群没有记忆的工程师，用 Skill 固定流程：先追问到想法清楚，写成 PRD，拆成能单独领取的薄切片，用 TDD 实现，每周整理一次架构。他最喜欢的追问 Skill 只有三句话。"
tags: ["skills", "agentic-coding"]
categories: ["好文分享"]
learning_status: done
---

Matt Pocock 在 2026 年 3 月的 [5 Agent Skills I Use Every Day](https://www.aihero.dev/5-agent-skills-i-use-every-day) 里，介绍了自己每天使用的五个 Skill。他把 Agent 比作随时可派的一群工程师，水平中等偏上，但完全没有记忆，所以流程必须严格、明确，每次都照同一条路走。他说代码质量因此大幅提高，文章没有给出对照数据，本站也没有实测。

![示意图从左到右排列五个 Skill：尚未定型的想法进入 /grill-me 得到已澄清的决策，/to-prd 整理成产品规格，/to-issues 拆成带依赖的任务，/tdd 产出经过验证的实现，/improve-codebase-architecture 提出待评估的架构改进，并用虚线双向箭头与 /tdd 相连。每个阶段下方的黄色框列出交接时可检查的问题。](skill-handoff-chain.svg)

*图 1：重绘，依据 [5 Agent Skills I Use Every Day](https://www.aihero.dev/5-agent-skills-i-use-every-day) 对五个 Skill 的说明整理，原文没有对应示意图。副标题、底部的检查问题和虚线箭头的说明是本站归纳，不是原文内容。*

## /grill-me：只有三句话的追问

这是作者最喜欢的一个，全文只有三句：

> Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one by one. And finally, if a question can be answered by exploring the code base, explore the code base instead.

意思是：不断追问这个计划的每个方面，直到双方理解一致；沿着设计树逐条往下走，把互相依赖的决定一个个定下来；能从代码里找到答案的，就去看代码，不要问我。

“设计树”出自 Frederick P. Brooks 的《The Design of Design》。例如做搜索页，先要决定用一个简单的输入框，还是做高级搜索；选了高级搜索，才需要讨论有哪些过滤条件、怎样排序。

作者写它，是因为 Claude Code 在计划模式里常常太早给出方案，双方还没说清楚，文档已经写好了。给课程视频编辑器加一个功能时，Claude 问了他 16 个问题，这还算少的。复杂功能会问 30 到 50 个，聊将近半小时。他的结论是，Skill 不必长，用词准就行。

## /to-prd 和 /to-issues：先写目的地，再拆路线

谈清楚以后，`/to-prd` 把讨论写成产品需求文档：核对仓库里的事实，列出主要模块，按模板提交成 GitHub issue；前面追问过的部分可以跳过。作者认为最重要的是用户故事，也就是用普通语言写系统该有什么行为。

PRD 写的是目的地，`/to-issues` 再拆出路线。它要求每个 issue 都是一条竖切的薄片，从头到尾穿过所有层，不按层横着切。这样能尽早碰到没想到的问题。每个 issue 还写明被谁挡住，没有被挡住的，可以同时交给几个 Agent。

## /tdd：最稳定见效的一步

作者说，认真做 TDD 是提高 Agent 产出最稳定的办法。流程是先确认接口要改什么、测哪些行为，然后一次只写一个测试，看它失败，写代码让它通过，再看有没有可以重构的地方，如此循环。

一次一个测试，我的理解是好处在于出错时容易定位：刚才只改了一处，问题多半就在那里。

## /improve-codebase-architecture：每周整理一次

TDD 对代码结构要求很高，模块之间界线不清，就不知道该在哪里测。这个 Skill 会通读代码库，专找让人困惑的地方：

- 弄懂一个概念，要不要在很多小文件之间来回跳？
- 有没有为了好测试拆出来的纯函数，而错误其实出在调用方式上？
- 有没有绑得太紧的模块，一接起来就容易出问题？

然后提出候选方案，把浅模块改成深模块，也就是用很薄的接口包住更多的实现，Agent 看代码时更容易找到路。作者建议每周做一次，或者在集中开发一段时间之后做。他说得很直接：代码库是垃圾，AI 在里面写出来的也是垃圾。

## 要不要写得这么严格

Anthropic 的 Thariq Shihipar 看法不同：Skill 会用在各种情形里，步骤写得太死，遇到例外就转不过弯，见 [Anthropic 内部的使用经验]({{< relref "/posts/claude-code-how-we-use-skills" >}})。两种说法怎样取舍，见概念页 [Skill：怎样写，怎样触发]({{< relref "/concepts/skill-design" >}})。

我的理解是，这五步也不必每次走全。改一个小错误，直接写测试再修就够了，不需要先写 PRD。
