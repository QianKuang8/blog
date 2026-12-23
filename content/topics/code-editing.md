---
title: "代码编辑阅读路径"
description: "从编辑格式、快速应用到下一处编辑预测，串起 Qian's Blog 中关于 AI 代码编辑的文章。"
summary: "模型想好怎样改代码以后，修改怎样准确写回文件、怎样快速应用，下一处编辑又怎样预测。"
lastmod: "2026-12-23T11:22:23+08:00"
---

模型想清楚怎样改代码以后，还要把修改写回文件：找到要改的位置，保留不该动的内容，并在开发者愿意等待的时间内完成。这条路径的 {{< reading_path_count >}} 篇文章先看编辑格式和应用失败，再看专用模型怎样加速完整修改，最后看编辑器怎样预测下一处编辑。

## 先看结论

这条路径的结论集中在概念页 [代码编辑：输出格式与下一处预测]({{< relref "/concepts/code-edit-formats" >}})：

- 不要让模型数行号，用旧代码片段定位；应用程序要能容错，也要报告哪一块没匹配、哪一块已经生效。
- 片段小，又能用专用模型或推测解码时，整段重写更省心；文件大，或者只能调用现成的 API 时，不带行号的 diff 更实际。
- 预测下一处编辑，除了改得对，还要先找对位置。

{{% reading_path %}}

## 几篇相近的文章怎样区分

最后一段的四篇都在讲 Next Edit，也就是根据近期修改预测下一处编辑，侧重不同：

| 文章 | 原文 | 侧重 |
| --- | --- | --- |
| [Copilot Next Edit Suggestions]({{< relref "/posts/copilot-next-edit-suggestions" >}}) | GitHub Next，2023-11 | 原型阶段的交互问题：建议粒度、展示顺序和延迟怎样影响开发者逐步接受 |
| [Zed Edit Prediction]({{< relref "/posts/zed-edit-prediction" >}}) | Antonio Scandurra（Zed），2025-02 | 一个开放模型的完整做法：重写光标附近的片段，监督微调之后再用偏好训练（DPO）抑制误改，靠推测解码和就近部署压低延迟 |
| [Augment Next Edit]({{< relref "/posts/augment-next-edit" >}}) | Jiayi Wei（Augment），2025-02 | 大型代码库里的跨文件建议：意图推断、专用检索器定位、紧凑 diff 生成三段处理 |
| [Continue Instinct]({{< relref "/posts/continue-instinct" >}}) | Adarsh Iyer（Continue），2025-09 | 训练数据从哪里来：把真实编辑序列整理成样本，再用多语言转换和稀疏微调训练 7B 模型 |

四篇按发布时间排列：Copilot 是提出问题的原型，Zed 和 Continue 公开了模型，Augment 介绍的是产品内部的处理链。Continue 的评估直接拿 Zed 的 Zeta 作对照，两者都基于 Qwen2.5-Coder-7B，可以对照着读。

## 连着读能看出什么

**Cursor Instant Apply 和 Zed 用了同一种加速方法，解决的是两个问题。** 两者都让模型输出整段代码，再用推测解码加速：Zed 拿原文本作候选，Cursor 只说用确定性的算法来猜。Cursor 的修改已经由聊天模型以草图给出，Apply 模型负责合并进完整文件；Zed 要自己推测下一处修改，只重写光标附近的片段。

**猜错的风险一样，处理的位置不同。** 从近期编辑推测意图，可能猜错方向、误改无关代码，或者建议来得太慢。Copilot 调整建议的展示方式，Zed 用偏好训练抑制副作用，Augment 把定位和生成拆开，Continue 限定模型只改光标附近几行，并在评分时接受合理的替代编辑。

**速度倍数要看基线。** Cursor 报告的约 13 倍和约 9 倍，分别相对 Llama-3-70B 普通推理和此前的 GPT-4 speculative edits 部署，不能相乘。

读完这条路径，应该能回答三个问题：一种编辑格式把定位的负担放在模型还是工具上；整文件输出为什么还能快，收益取决于什么；评价一个 Next Edit 系统时，除了离线分数，还要看哪些交互成本。

## 继续探索

- [code-editing 标签]({{< relref "/tags/code-editing" >}})
- [Coding Agent 阅读路径]({{< relref "/topics/coding-agent" >}})：继续看编辑之外的执行循环、产品工作流与验收。
