---
date: '2026-06-05T21:28:00+08:00'
lastmod: '2026-12-23T11:31:30+08:00'
title: "DAIR.AI 的 Prompt Engineering Guide 简介部分：提示有四种要素，示例里多数改进靠把指令写具体"
summary: "DAIR.AI 指南把提示拆成指令、上下文、输入数据和输出指示四种要素。它的前后对照示例里，多数改进只是把指令写具体，也有靠补一条示例的，还有改了仍不稳定的；中文版有三处译文会影响理解，要对照英文。"
tags: ["prompt-engineering"]
categories: ["好文分享"]
learning_status: done
---

[Prompt Engineering Guide](https://www.promptingguide.ai/zh) 是 DAIR.AI 维护的提示工程教程，有中文版。本站 2026 年 12 月读了入门的五页：[基本概念](https://www.promptingguide.ai/zh/introduction/basics)、[模型设置](https://www.promptingguide.ai/zh/introduction/settings)、[提示词要素](https://www.promptingguide.ai/zh/introduction/elements)、[通用技巧](https://www.promptingguide.ai/zh/introduction/tips)和[示例](https://www.promptingguide.ai/zh/introduction/examples)。

它好懂的地方在于例子：先给一个提示和模型的回答，指出哪里不对，改一下，再看回答怎样变化。这些例子默认用的是较早的 gpt-3.5-turbo，本站没有重跑，换成今天的模型，结果可能不一样，但改法仍可以参考。

## 提示里有哪四样东西

- **指令**：要做什么。
- **上下文**：背景资料，或者几个例子。
- **输入数据**：要处理的内容。
- **输出指示**：想要什么类型、什么格式。

不必每次都写全，看任务需要。

比如让模型判断“I think the food was okay.”的情绪，它回答 `Neutral`，判断没错，但假设你要的是小写的 `neutral`。在前面加一个标好的例子，它就改成了小写。

![上下两栏对比同一个文本分类提示。上栏原提示包含指令、输入数据和输出指示，没有示例，模型输出 Neutral；下栏在输入之前多了一条标为 neutral 的示例，作为上下文，模型输出小写的 neutral。](classification-elements.svg)

*图 1：本文绘制，提示和输出取自指南的[文本分类示例](https://www.promptingguide.ai/zh/introduction/examples)。两次的区别只有中间那个例子。*

## 几个例子各改了哪里

| 例子 | 原来的问题 | 改法 |
| --- | --- | --- |
| 电影推荐 | 只写“不要询问兴趣，不要询问个人信息”，模型照样问用户喜欢什么类型 | 写明从全球热门电影里推荐，没有可推荐的就回复一句固定的话 |
| 解释概念 | “简短，只有几句话，不要过于描述”，到底几句、写给谁都没说 | “使用 2-3 句话向高中学生解释” |
| 对话助手 | 要求技术性、科学的语气，回答太难懂 | 改成让小学生也能听懂 |
| 奇数求和 | 直接问 7 个数里的奇数加起来是不是偶数，和算错了 | 要求分步：先找出奇数，再相加，最后判断 |

其中“解释概念”一行，指南只给了两种写法，没有给出模型的回答。

第一个例子说明了一条常用技巧：说要做什么，比说不要做什么更具体。

最后一个例子最值得细看。模型第一次回答“不是偶数，和是 119”。结论是对的，和却算错了，应该是 41。如果只核对结论，这个错误就漏掉了。改成分步以后算对了。指南也说，这道题多试几次，有时还是会错。

也有写进指令却没起作用的。把标签故意写成拼错的 `nutral`，模型仍然输出 `Neutral`。指南的解释是，模型对后者有偏好；它建议给标签加说明或多给几个例子，但没有给出试过的结果。

## 参数怎么调

- **temperature**：调低，回答更稳定，适合事实问答；调高，变化更多，适合写诗。
- **top_p**：作用类似，只从最有把握的一批词里选；值调高，这批词的范围就变大。指南建议和 temperature 只调一个。
- **max length**：限制回答长度，也控制费用。
- **stop sequences**：写到某个字符串就停。例如设成 `11`，列表就不会超过 10 项。
- **frequency penalty** 和 **presence penalty**：都用来减少重复。前者重复越多罚得越重，后者重复几次都一样。也建议只调一个。

## 中文版有三处要看英文

1. temperature 一段写成调小它会增加其他词的权重，说反了。[英文版](https://www.promptingguide.ai/introduction/settings)说的是调高。
2. 同一段的“质量保障（QA）”应为“事实问答”。
3. 提取地名的例子，格式写成了“逗号分隔的公司名称列表”。[英文版](https://www.promptingguide.ai/introduction/tips)是地名列表，照抄会让格式和任务对不上。

## 用的时候

指南建议从简单的提示开始，一点点加。我的理解是，可以留几条模型做错的真实输入，对照四种要素看缺了什么，一次只改一处，再用这几条重新试。

Anthropic 在 2025 年 11 月也写过一份，见 [Claude 提示词最佳实践]({{< relref "/posts/prompt-engineering-best-practices" >}})。
