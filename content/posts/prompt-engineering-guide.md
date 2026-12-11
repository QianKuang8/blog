---
date: '2026-06-05T21:28:00+08:00'
lastmod: '2026-12-11T11:58:18+08:00'
title: "DAIR.AI 的 Prompt Engineering Guide 简介部分：提示有四种要素，示例里多数改进靠把指令写具体"
summary: "指南简介部分把提示拆成指令、上下文、输入数据和输出指示，并用前后对照的示例演示怎样改提示：多数改进是把指令写具体，分类一例靠补一条示例，也有改了仍不稳定的例子。本文整理这些示例和模型参数建议，并列出中文版三处会影响理解的译文。"
description: "解读 Prompt Engineering Guide 中文版简介部分：提示词要素、前后对照示例、通用技巧、模型设置和译文问题。"
tags: ["prompt-engineering"]
categories: ["好文分享"]
author: "Qian"
isCJKLanguage: true
showToc: true
learning_status: done
---

[Prompt Engineering Guide](https://www.promptingguide.ai/zh) 是 DAIR.AI 维护的提示工程学习站点，首页说它收录了论文、学习指南、模型、讲座、参考资料和相关工具。本文只读它中文版简介部分的五个页面：[基本概念](https://www.promptingguide.ai/zh/introduction/basics)、[模型设置](https://www.promptingguide.ai/zh/introduction/settings)、[提示词要素](https://www.promptingguide.ai/zh/introduction/elements)、[设计提示的通用技巧](https://www.promptingguide.ai/zh/introduction/tips)和[提示词示例](https://www.promptingguide.ai/zh/introduction/examples)，并对照了模型设置和通用技巧两页的英文原文。基本概念、通用技巧和示例三页的不少例子是这样写的：先给一个提示和模型输出，指出哪里不对，再改提示，看输出怎样变化。把这些前后对照放在一起，可以当作一张排查清单：输出不对时，看提示缺了哪种要素，或者哪种要素写得不够具体。

按基本概念一节的说明，指南的示例默认只用 user 消息，发给 gpt-3.5-turbo；模型设置一节也提醒，结果会随模型版本不同而变化。下文引用的输出都是指南页面上的记录，本文没有在当前模型上重跑。

## 提示的四种要素

提示词要素一节把提示拆成四部分：

- **指令**：要模型执行的任务；
- **上下文**：外部信息或额外的背景，引导模型更好地回应；
- **输入数据**：用户输入的内容或问题；
- **输出指示**：输出的类型或格式。

它用一个情感分类提示演示：“将文本分为中性、否定或肯定”是指令，“我觉得食物还可以”是输入数据，“情绪：”是输出指示，这个例子没有上下文。指南说明，提示需要哪些要素取决于任务，四种不必都有；上下文也可以是几条示例，帮助模型理解任务，给出预期类型的输出。

示例一节用同一个分类任务的英文版演示了上下文的作用。原提示的输出是 Neutral，分类正确，但调用方想要小写的 neutral；在输入之前补一条已标注的示例，输出就变成了 neutral。

![上下两栏对比同一个文本分类提示。上栏原提示包含指令、输入数据和输出指示，没有示例，模型输出 Neutral；下栏在输入之前多了一条标为 neutral 的示例，作为上下文，模型输出小写的 neutral。](/images/prompt-engineering-guide/classification-elements.svg)

*图 1：本文绘制，提示和输出取自[提示词示例](https://www.promptingguide.ai/zh/introduction/examples)一节的文本分类例子，要素划分依据[提示词要素](https://www.promptingguide.ai/zh/introduction/elements)一节。上下两版的指令、输入和输出指示完全相同，差别只在中间那条示例。*

同一节紧接着给了一个没有解决的例子：把指令里的标签故意写成拼错的 nutral，模型仍然输出 Neutral，完全忽略了这个虚构标签。指南的解释是模型对 Neutral 这个标签有偏好，并提出可以给标签加描述，或者多给几条示例，但没有给出试验结果。单靠指令，不一定能让模型放弃它习惯的写法。

## 前后对照的示例各改了什么

通用技巧和示例两节还有几组前后对照，改动都落在指令上：

| 例子 | 原提示的问题 | 改法 |
| --- | --- | --- |
| 电影推荐 | 只写“不要询问兴趣。不要询问个人信息。”，模型仍然反问用户喜欢哪类电影 | 写明要做什么：从全球热门电影中推荐，避免询问偏好和个人信息；没有推荐时回复“抱歉，今天找不到电影推荐。” |
| 解释概念 | “保持解释简短，只有几句话，不要过于描述”，没说几句、什么风格 | “使用 2-3 句话向高中学生解释提示工程的概念” |
| 对话助手 | 语气设定为 technical and scientific，回答太专业 | 改成回答要让小学生也能听懂 |
| 奇数求和 | 让模型判断 15、32、5、13、82、7、1 中奇数之和是不是偶数，回答算出的和是 119 | 要求分步：先找出奇数，再求和，最后说明结果是奇数还是偶数 |

电影推荐一例，指南把技巧概括为说要做什么，比说不要做什么更具体。我的理解是，原指令只排除了两种做法，没有给出替代动作，模型就回到了推荐场景里最常见的做法：先问偏好。改写后的指令给了推荐来源，还规定了没有结果时的固定回复，模型知道该从哪里推荐、找不到时说什么。

奇数求和一例值得多看一眼。第一版回答是“No, the odd numbers in this group add up to an odd number: 119.”，结论 No（这组奇数之和不是偶数）是对的，但 119 这个和是错的：五个奇数 15、5、13、7、1 的和是 41。只核对结论，会把这次回答当成正确。改成分步后，模型列出了这五个奇数，算出 41，判断为奇数。指南也说明，这个任务试了几次，模型有时仍会失败，建议再配合更好的指令和示例。

另外两个例子展示了其余要素的写法。地名提取一例在指令后写出“所需格式”，给出输出的样子，这是输出指示。问答一例在问题前放一段背景材料作为上下文，指令要求回答简短，不确定时回复 “Unsure about answer”，最后用 “Answer:” 作输出指示，模型据此答出 “Mice.”。

## 通用技巧：从简单开始，写具体

通用技巧一节的建议可以归成三条。第一，提示设计是迭代过程：先用简单提示，效果不够再逐步加要素和上下文；任务包含很多子任务时，先拆成简单的子任务，随着结果改善再逐步组合。第二，指令可以直接用“写入”“分类”“总结”“翻译”“排序”这类命令；有人建议把指令放在提示开头，也有人建议用“###”这样的分隔符把指令和上下文分开。第三，提示越具体、描述越详细，结果越好；没有哪个特定的词能保证效果，格式清楚、描述充分更重要，想要特定格式时给示例很有效。同时提示长度有上限，细节要和任务相关，不必要的细节不一定有帮助。

## 模型设置：同类参数只调其中一个

模型设置一节介绍了调用 API 时常见的六个参数：

- **temperature**：值越低，结果越确定；调高会更随机，输出更多样。基于事实的问答宜用低值，写诗等创作任务可以调高。
- **top_p**：只从累计概率达到 top_p 的那些 token 里选，值低时只选最有把握的结果，值高时会考虑更多可能的词。指南建议 temperature 和 top_p 只调其中一个。
- **max length**：限制生成的 token 数，防止回答冗长或跑题，也控制成本。
- **stop sequences**：生成到指定字符串时停止。指南的例子是用 “11” 作停止序列，把列表限制在 10 项以内。
- **frequency penalty**：按 token 在提示和回答里已出现的次数成比例惩罚，出现越多，再出现的可能越小。
- **presence penalty**：对所有重复过的 token 惩罚相同，出现 2 次和 10 次一样。想要更多样的文本可以调高，想让模型保持专注可以调低。指南建议它和 frequency penalty 也只调一个。

## 中文版有三处要对照英文

模型设置和通用技巧两页的中文版里，有三处译文会影响理解，其中一处方向相反；另有几处删减和笔误，不改变意思：

1. **temperature 的方向**：中文写“（调小 temperature）实质上，你是在增加其他可能的 token 的权重”。[英文原文](https://www.promptingguide.ai/introduction/settings)这句紧跟在调高 temperature 会更随机的那句之后，说的是调高 temperature 相当于提高其他候选 token 的权重。括号里的“调小”与原文相反，也和同一段前文矛盾。
2. **QA 的含义**：同一段把 “fact-based QA” 译成“质量保障（QA）”，原文指基于事实的问答。
3. **地名提取的格式**：中文提示写“地点：<逗号分隔的公司名称列表>”，[英文原文](https://www.promptingguide.ai/introduction/tips)是 `<comma_separated_list_of_places>`，即地名列表。照抄中文提示，格式说明就和要提取的内容不一致。

读到参数说明或要照抄的提示时，最好打开对应的英文页核对一遍。

## 怎样用这份指南

以下是本文建议的用法。遇到模型反复误解任务时，先保留几条代表性的失败输入，写清预期行为；对照四种要素，判断是缺了指令、上下文、输入或输出指示中的某一种，还是某种要素写得不够具体；再到指南里找同类示例，一次只改一处，比较原先失败的输入有没有改善。指南的示例都很短，用的模型也较旧，适合用来认识每种要素和每个参数的作用；某个改法在当前模型和自己的任务上是否有效，要用自己的样本验证。

## 延伸阅读

- [Prompt Engineering Guide 提示工程指南（首页）](https://www.promptingguide.ai/zh)
- [基本概念](https://www.promptingguide.ai/zh/introduction/basics)
- [模型设置](https://www.promptingguide.ai/zh/introduction/settings)，[英文原文：LLM Settings](https://www.promptingguide.ai/introduction/settings)
- [提示词要素](https://www.promptingguide.ai/zh/introduction/elements)
- [设计提示的通用技巧](https://www.promptingguide.ai/zh/introduction/tips)，[英文原文：General Tips for Designing Prompts](https://www.promptingguide.ai/introduction/tips)
- [提示词示例](https://www.promptingguide.ai/zh/introduction/examples)
