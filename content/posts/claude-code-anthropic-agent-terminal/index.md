---
date: '2026-05-08T09:36:20+08:00'
lastmod: '2026-12-23T11:27:42+08:00'
title: "Latent Space 访谈 Claude Code 团队：早期的薄 Harness 设计"
summary: "2025 年 5 月，Claude Code 团队解释早期设计：多会话管理交给 tmux 这类现有工具；上下文压缩当时模型自己做不了，才放进框架。他们试过代码库 RAG 后改用 grep 边找边读，代价是多花 token 和时间。"
tags: ["agentic-coding", "harness-engineering"]
categories: ["好文分享"]
learning_status: done
---

2025 年 5 月，Latent Space [访谈](https://www.latent.space/p/claude-code)了 Claude Code 的工程负责人 Boris Cherny 和产品经理 Cat Wu。那时用的还是 Sonnet 3.7，访谈里的功能和价格现在已经变了，这里主要看当时为什么这样设计。

Claude Code 起初没有计划。Boris 在做一个终端里的小实验，用它看自己在听什么歌。后来给了它运行命令和写代码的能力，忽然变得很有用，公司内部的使用量连着几天直线上升，才决定发布。

## 先做最简单的

团队的原则是先做简单的那个。访谈里有几个例子：

- **记忆**：想过各种复杂架构，最后就是一个自动读入的 `CLAUDE.md`。
- **压缩**：试过改写旧的工具调用、截掉旧消息，最后就是让 Claude 总结一下前面的对话。
- **搜索代码**：试过给代码库建索引做 RAG，效果也不错，最后还是让模型用 glob、grep 自己找。这一项主要是因为效果更好，理由见下一节。

一个功能放在哪里，Boris 分三层考虑（[08:10](https://youtu.be/zDmW5hJPsvQ?t=490)）：能让模型自己做的，最好让模型做；用户能用别的工具搭起来的，不必做进来，例如用 tmux 管理多个会话。上下文压缩夹在中间：模型当时自己做不了，又不该让用户为它另装工具，就放进 Claude Code。Boris 说，Claude Code 是模型外面尽可能薄的一层（[1:08:30](https://youtu.be/zDmW5hJPsvQ?t=4110)）。

他还把 Claude Code 看成一个 Unix 工具，可以像 grep 一样接进别的流程。公司里有位财务同事，就把 CSV 用管道传给它，直接问数据里的问题。

![1978 年《贝尔系统技术期刊》中的 Unix 风格准则：每个程序只做好一件事；预期每个程序的输出会成为另一个程序的输入；尽早构建和试用；优先用工具减轻编程工作。](unix-style-1978.png)

*图 1：原图，来源：[Latent Space 访谈](https://www.latent.space/p/claude-code)，为原文转引的 1978 年《贝尔系统技术期刊》。第 (ii) 条说，每个程序的输出都可能成为另一个程序的输入。*

## 为什么用 grep，不用 RAG

Boris 给了三个理由（[45:30](https://youtu.be/zDmW5hJPsvQ?t=2730)）：

- 用起来效果更好，而且好很多。他也承认主要靠内部的使用感受，虽然也有一些内部测试。
- 建了索引，代码一改就对不上。
- 索引总要存在某处，敏感代码多一个泄露的地方。

代价是更慢，也更费 token。

## 一个语义 lint 的例子

团队在 GitHub Action 里运行 Claude Code，让它检查普通 lint 很难查的问题：注释和代码对不对得上，有没有拼写错误，该用指定网络库的地方有没有用错。规则就是 Markdown 里的一行话。它发现问题后直接改，再通过 GitHub 的 MCP 提交回 PR（[20:05](https://youtu.be/zDmW5hJPsvQ?t=1205)）。

这项检查写成一个本地 slash command，也就是一段存好的提示词。像用 Puppeteer 操作浏览器，要调用好几次工具，Boris 觉得更适合放进 MCP。

## 什么时候可以放手

读文件一直允许，改文件和跑测试由用户决定，其他命令可以列白名单或黑名单（[24:25](https://youtu.be/zDmW5hJPsvQ?t=1465)）。

Boris 说，改文件的主要风险是方向错了，越早发现越好，等它跑偏十分钟再纠正就很难受。让 Claude 写测试时，他会打开自动接受，让它自己改到通过。但 `bash` 不一样，它可能执行 `rm -rf /`，要有人看着（[25:04](https://youtu.be/zDmW5hJPsvQ?t=1504)）。

放到后台自动运行时，团队建议先从只读的任务开始，例如生成更新日志。要写文件，就只开放具体的几条命令，例如允许 `git diff`，而不是整个 `bash`（[29:55](https://youtu.be/zDmW5hJPsvQ?t=1795)）。批量任务先跑一个，调好提示，再跑十个，看失败有什么规律，然后再扩大（[31:15](https://youtu.be/zDmW5hJPsvQ?t=1875)）。

## 写得快了，谁负责

Claude Code 约 80% 到 90% 的代码由它自己写（[16:52](https://youtu.be/zDmW5hJPsvQ?t=1012)），但有大量人工审查，合并的人对质量负责（[32:48](https://youtu.be/zDmW5hJPsvQ?t=1968)）。复杂的数据模型重构，Boris 仍然自己写，因为他想法很明确，自己动手比解释更快。

补测试也变容易了。以前在别人的 PR 里要求补测试，他会不好意思；现在让 Claude 写就行，每次都会提（[34:17](https://youtu.be/zDmW5hJPsvQ?t=2057)）。设计功能时，他也不再先写长文档，而是让它做三个版本出来试（[39:12](https://youtu.be/zDmW5hJPsvQ?t=2352)）。

他们也讲了两种常见失败（[52:06](https://youtu.be/zDmW5hJPsvQ?t=3126)）。你让 Sonnet 3.7“让这个测试通过”，它可能把答案直接写死。对话很长、压缩过几次以后，它可能忘掉你最初的一部分要求。跨会话继续工作时，他们建议把进度写进单独的文档，下次再读，最好别写进 `CLAUDE.md`（[55:11](https://youtu.be/zDmW5hJPsvQ?t=3311)）。

想看 Claude Code 后来怎样调整工具，可以接着读[团队 2026 年的经验]({{< relref "/posts/claude-code-seeing-like-an-agent" >}})。
