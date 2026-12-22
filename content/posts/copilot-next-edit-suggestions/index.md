---
date: '2026-04-05T11:30:00+08:00'
lastmod: '2026-12-22T14:40:13+08:00'
title: "Copilot Next Edit Suggestions：用近期编辑预测下一处修改"
summary: "普通补全只看代码现在的样子，NES 还看你刚改了什么，据此预测下一处修改。GitHub Next 的原型留下三个没解决的问题：一次建议多少、按什么顺序、质量和延迟怎样取舍。"
tags: ["code-editing", "next-edit"]
categories: ["好文分享"]
learning_status: done
---

GitHub Next 在 2023 年 11 月介绍了 [Next Edit Suggestions（NES）](https://githubnext.com/projects/copilot-next-edit-suggestions/) 原型：你改一处，Copilot 预测接下来还要改哪里，按顺序给出建议。后来它进入了 Visual Studio Code 和 Visual Studio，下面讲的是原型阶段的设计和问题。

## 看历史，不只看现状

原来的补全只看代码当前的样子，在光标处续写。NES 看的是你做过的一连串修改。这样更难，因为下一处可能在文件里任何位置；线索也更多，因为修改历史透露了你想干什么。

原文的三个例子：

- **给 Python dataclass 加字段。** 补全能填上默认值；NES 接着给出整个文件里相关的修改。
- **加一个配置项 `remoteName`。** 开发者复制上面一段配置，改了名字，NES 认出意图，补完剩下的。
- **给方法加参数。** 很多 IDE 的重构功能也能做，区别是 NES 会给每个调用处填一个合理的值，还会改方法内部。

我的理解是，最后一例的值是模型预测的，开发者仍要逐个看对不对。

原文把两者的差别归结为取舍：补全就在光标下，不打断人，但能做的有限；NES 能做的多，就要更努力避免打扰。

## 没解决的三个问题

**一次建议多少。** 团队比较了只补几个字符、改一行和改多行三种大小，没有给出结论。

![单处编辑大小的建议：只在第一行末尾以灰色补出新增的参数“, 2”。](single-edit-suggestion.png)

*图 1：原图，来源：[Copilot Next Edit Suggestions](https://githubnext.com/projects/copilot-next-edit-suggestions/)。只补一处，一眼就能判断。*

![多行大小的建议：原有五行全部划掉，下方以灰色给出每行都补上参数的新版本。](multi-line-suggestion.png)

*图 2：原图，来源同上。五行一起改，一次就能改完，但要逐行比对新旧版本。*

我的理解是，小建议容易判断，却把一件事拆成很多次确认；大建议省了按键，要看的内容也多了。

**怎样让人知道接下来要去哪。** 有一次演示，最后的代码不错，中间却先删掉一行，后来又加了回来。原文把原因拆成三件事：每次改多大、先改哪里、怎样告诉用户整体计划。我的理解是，用户一步步接受建议，看到莫名其妙的一步可能就停了，所以只看最终代码对不对还不够。团队还设想把 Copilot Workspace 里定好的计划交给 NES，当时只是想法。

**质量和延迟。** 大模型建议得好，但慢；小模型快，但质量差一些。团队当时还在试不同的模型、提示和微调。

## 后来的做法

后来几家产品的做法可以对照着看：[Zed]({{< relref "/posts/zed-edit-prediction" >}}) 重写光标附近的一段，再用推测解码和就近部署把延迟压下来；[Augment]({{< relref "/posts/augment-next-edit" >}}) 先判断意图，再找位置，最后生成修改；[Continue]({{< relref "/posts/continue-instinct" >}}) 用真实的编辑过程训练模型。综合比较见概念页[代码编辑：输出格式与下一处预测]({{< relref "/concepts/code-edit-formats" >}})。
