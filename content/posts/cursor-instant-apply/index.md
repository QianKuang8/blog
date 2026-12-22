---
date: '2026-04-05T14:00:00+08:00'
lastmod: '2026-12-22T15:00:19+08:00'
title: "Cursor Instant Apply：用原文件加速完整重写"
summary: "Cursor 让前沿模型只写修改草图，再由专门训练的 70B 模型输出整个文件。大部分输出和原文件相同，可以不用小模型就猜出后续 token，速度约 1,000 tokens/s，是普通推理的约 13 倍；评估只覆盖 400 行以内的文件。"
tags: ["code-editing", "apply", "speculative-edit"]
categories: ["好文分享"]
learning_status: done
---

Cursor 的 Aman Sanger 在 2024 年 5 月的 [Near-Instant Full-File Edits](https://web.archive.org/web/20240823050616/https://www.cursor.com/blog/instant-apply) 里，介绍了一个只做一件事的模型：把聊天里给出的修改写进文件。模型名称和速度都是当时的情况。

![Cursor 聊天中的修改草图：回答用 “// ... existing code ...” 省略未改动的部分，只写出与 UUID 相关的新代码，还需要应用到完整文件中。](apply-sketch-example.png)

*图 1：原图，来源：[Near-Instant Full-File Edits](https://web.archive.org/web/20240823050616/https://www.cursor.com/blog/instant-apply)。没改的部分用注释代替，直接复制会丢代码，所以需要单独的 apply 步骤。*

Cursor 把改代码拆成两步。前沿模型在聊天里想清楚怎么改，写出草图；apply 模型读当前文件、对话和这段草图，输出改好的完整文件。第二步听起来简单，当时的 GPT-4 却做不好：它会用 `...` 省略代码，还会顺手删掉被注释掉的代码和多余的空行，“清理”无关的地方。

## 为什么重写整个文件，不用 diff

改三行要输出几百行，看起来很浪费。原文说模型写 diff 更容易出错，并猜了三个原因：

- diff 太短，模型用来想清楚的 token 更少。
- 训练数据里，完整的代码文件比 diff 多得多。
- 行号可能是一个单独的 token，模型还没写出代码就得先定下行号，而它本来就不擅长数行。

团队也试过 [Aider 的思路]({{< relref "/posts/aider-unified-diffs" >}})，把行号去掉，改成搜索替换的形式。多数模型还是写不准，只有 Claude 3 Opus 例外，它用 diff 时比 gpt-4-turbo 加速版又快又准。但这个速度仍然不够，而 Anthropic 的模型又没法加上 Cursor 自己的加速方法，于是团队决定自己训练。

## 训练数据：真实的少，合成的多

真实的 apply 样本很少，Cmd-K（选中一段代码，用一句话要求修改）的数据很多。团队先让 GPT-4 根据 Cmd-K 的指令写出聊天式的回答，再让语言模型把修改应用到文件，得到合成样本；另外用少量真实输入扩展出一批质量更高的数据。两者按 80/20 混合。

合成数据有一个缺陷：转换时丢掉了用户选中的范围。原文举的例子里，不知道选了哪里，就没法准确修改。

训练前还减少了三类样本：不到 100 行的小文件、同一个文件名下过多的样本，以及改完和没改一样的样本。团队在 DeepSeek Coder 和 Llama 3 两个系列上微调，最好的是 Llama-3-70B。它的评分接近 Claude 3 Opus 的 diff 方案，高于 GPT-4 Turbo 和 GPT-4o。另两个微调模型评分也超过了 GPT-4 Turbo，用起来却常常不如 GPT-4，团队最后结合了实际体验来选。

## 原文件就是现成的草稿

速度主要来自推测解码。通常的做法是让一个小模型先猜后面几个 token，大模型一次验证多个，猜对的直接收下。改代码时不需要小模型：原文说，这时对接下来的 token 有很强的预期，可以用确定性的算法直接猜。我的理解是，大部分内容和原文件一样，拿原文件的后续内容当猜测就行。Cursor 把它叫作 speculative edits，输出的仍是完整文件。推测解码的一般原理见 [Assisted Generation]({{< relref "/posts/huggingface-assisted-generation" >}})。

部署由 Fireworks 配合，在推理引擎里支持这套逻辑。结果约 1,000 tokens/s（约 3,500 字符/秒），是 Llama-3-70B 普通推理的约 13 倍，是此前 GPT-4 加速版的约 9 倍。

由此可以推断，改动越少，猜中的越多，收益越大；如果大半个文件都要重写，就没有这么快。原文没有按改动比例给出速度。

## 评分怎么看

测试集约 450 次修改，文件都在 400 行以内，由 Claude 3 Opus 打分。作者承认它可能偏向 Claude 系列的输出，但说打分和自己的判断大体一致。

![各模型评分与速度散点图：横轴为速度（字符/秒），纵轴为评分；llama-3-70b-ft-spec 约 3,500 字符/秒，评分与 llama-3-70b-ft 相同，claude-3-opus 评分最高但速度最慢。](score-vs-speed-spec.png)

*图 2：原图，来源同上。横轴是速度，已计入等待首个 token 的时间；纵轴从 4.2 开始，各模型的评分差距看起来会比实际大。加速前后（llama-3-70b-ft 与 -spec）评分相同，只有速度变了。*

更长的文件还没解决。文末说正在训练能处理 2,500 行文件的版本，并打算把能力蒸馏到更小的模型。整个文件重写和 diff 各适合什么情况，见概念页[代码编辑]({{< relref "/concepts/code-edit-formats" >}})。
