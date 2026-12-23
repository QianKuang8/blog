---
date: '2026-06-05T21:28:00+08:00'
lastmod: '2026-12-23T11:27:42+08:00'
title: "Harrison Chase 谈长程 Agent：适合产出可审查的初稿"
summary: "LangChain 的 Harrison Chase 认为，长程 Agent 最适合先交一份可审查的初稿。跑到第十四步时模型读到了什么，看代码答不出来，要查 trace；子 Agent 最后只回一句“看我上面做的”，主 Agent 就等于什么也没收到。"
tags: ["agent", "context-engineering", "harness-engineering"]
categories: ["好文分享"]
learning_status: done
---

2026 年 1 月，LangChain 联合创始人 Harrison Chase 在 Training Data 的[访谈](https://www.youtube.com/watch?v=vtugjs2chdA)里谈长程 Agent，也就是能自己连续工作很久的 Agent。他认为它们终于开始好用了：模型变强，外围程序（Harness）也摸索出了一套做法。以下按带时间戳的转录整理，都是他的口头看法。转录有误识别，例如把 LangSmith 写成 Langmith，这里按上下文理解。

## 适合做初稿

他说，Agent 的可靠性还到不了 99%，但能连续干很多活。所以最适合的是先出一份初稿、再由人来看的工作（[3:25](https://www.youtube.com/watch?v=vtugjs2chdA&t=205s)）：

- 写代码，先提 PR，不直接上线。
- 查线上故障，翻完日志把结论交给人复核。
- 写研究报告，改过再发出去。
- 客服转人工前，先在后台整理好来龙去脉。

## 外围程序主要在管上下文

模型只管收发消息。框架提供通用的零件，怎样用由你决定。Harness 则替你做好了很多选择，例如自带计划工具、自动压缩、读写文件（[5:14](https://www.youtube.com/watch?v=vtugjs2chdA&t=314s)）。

其中他最看重文件系统，认为长程 Agent 一定要有（[17:09](https://www.youtube.com/watch?v=vtugjs2chdA&t=1029s)）。两个用法：压缩对话时，把原始消息存进文件，摘要漏了还能回去查；工具返回一大段结果时，先存文件，让模型自己去读需要的部分。

他还提醒，不同模型训练时用的工具不一样，Harness 也要跟着调（[9:09](https://www.youtube.com/watch?v=vtugjs2chdA&t=549s)）。

## 子 Agent 干了活，主 Agent 没收到

LangChain 遇到过这样的失败：子 Agent 做了很多工作，最后回一句“看我上面做的”。可是主 Agent 只能收到最后这句话，看不到上面（[11:13](https://www.youtube.com/watch?v=vtugjs2chdA&t=673s)）。

所以派活时要讲清楚两件事：把该知道的信息给它，告诉它最后的答复必须能单独看懂。更多经验见[子 Agent]({{< relref "/concepts/subagents" >}})。

## 出了问题，去看 trace

普通软件的逻辑都在代码里，读代码就知道它会做什么。Agent 有一大块逻辑在模型里，跑起来才知道。到第十四步时，前面十三步可能带进了任何内容，你说不出它当时看到了什么。trace 记录了每一步实际发生了什么，所以大家从开发一开始就在看（[20:19](https://www.youtube.com/watch?v=vtugjs2chdA&t=1219s)）。有人反馈他们的开源 Agent 跑偏了，团队的第一句话是“把 trace 发过来”。

trace 还有两个用处：

- **做测试**：从真实运行里挑案例。打分往往需要人判断，也可以让模型代劳，但要先用人标注过的记录校准，否则分数不可信（[27:43](https://www.youtube.com/watch?v=vtugjs2chdA&t=1663s)）。做法见[评估器校准]({{< relref "/concepts/evaluator-calibration" >}})。
- **让 Agent 自己找原因**：让编码 Agent 拉取 trace，诊断问题，再去改代码或提示，改完由人审查（[31:06](https://www.youtube.com/watch?v=vtugjs2chdA&t=1866s)）。

## 记忆有用，但要看场景

LangChain 的产品里，你对 Agent 说“应该做 Y，不是 X”，它会改自己的指令文件，下次就记住了（[32:16](https://www.youtube.com/watch?v=vtugjs2chdA&t=1936s)）。每晚自动回看当天记录再更新，在访谈时还只是想加的功能。

他自己用了两年的邮件助手，换到新平台后没有了以前的记忆，提示和工具都一样，却明显变难用，至今没有完全换过去（[33:37](https://www.youtube.com/watch?v=vtugjs2chdA&t=2017s)）。而 ChatGPT 的记忆他几乎用不上，因为每次问的事都不一样。

## 界面要能来回切换

任务要跑一天，人不会守着，所以需要像看板一样管理多个任务。结果回来以后，又要能马上聊几句、让它修改，还要能看到它改了哪些文件（[34:37](https://www.youtube.com/watch?v=vtugjs2chdA&t=2077s)）。他们早期的产品只有异步通知，回一句就要再等一次，后来加上聊天，好用了很多。
