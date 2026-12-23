---
date: '2026-04-09T23:28:00+08:00'
lastmod: '2026-12-23T11:22:14+08:00'
title: "Kilo Code 重写 VS Code 扩展：与 CLI 共用执行核心"
summary: "Kilo 把 VS Code 扩展改成和 CLI 共用 OpenCode server 核心，不再让其他入口依赖 VS Code。新版支持三种并行：同时调用工具、派子 Agent、用 worktree 隔开多个会话；worktree 只隔开修改过程，合并仍要人处理。"
tags: ["agentic-coding", "harness-engineering"]
categories: ["好文分享"]
learning_status: done
---

Kilo Code 在 2026 年 3 月的[重构公告](https://blog.kilo.ai/p/we-completely-rebuilt-the-kilo-vs-code-extension)里说明，他们重写了有 80 多万开发者用过的 VS Code 扩展。公告发布时，新版还是预发布版本，部分功能没有迁移，例如模型提供商只能先在 CLI 里配置。

## 为什么要重写

原来的产品是从 VS Code 扩展长出来的。后来做命令行、JetBrains 插件和云端 Agent，每一个都带着 VS Code 的内部代码运行，不管用不用得上。最明显的是 JetBrains：等于在一个 IDE 里又跑了一份另一个 IDE 的内部代码。原文说开发者用起来感觉得到，但没有说具体表现。

Kilo 先用开源的 OpenCode server 重写了 CLI，再让新的 VS Code 扩展使用同一个核心。界面各做各的，执行只有一套。这样带来的直接好处是会话可以接着用：在服务器上用 CLI 开始，回到桌前在 VS Code 里继续。

## 三种并行，解决不同的等待

**同时调用工具。** 读文件、搜索、跑命令可以一起进行，不用一个等一个。

**同时派出子 Agent。** 主 Agent 把任务拆开，例如一个写实现，一个写测试，一个写文档，做完后各自把结果压缩成摘要交回来，由 Orchestrator 模式统一协调、合并。团队也可以自定义子 Agent，例如专做安全审查。

![Kilo 的 Orchestrator 读完计划后，同时派出三个 General Agent，分别更新英语、西班牙语和葡萄牙语页面。](parallel-subagents.png)

*图 1：原图，来源：[Kilo Code VS Code 扩展重构公告](https://blog.kilo.ai/p/we-completely-rebuilt-the-kilo-vs-code-extension)。主 Agent 读完计划，把英语、西班牙语和葡萄牙语三个页面同时交给三个子 Agent，三份工作互不依赖。*

**同时开多个会话。** 几个 Agent 改同一个代码库会互相覆盖。Agent Manager 可以给每个会话建一个 git worktree，也就是仓库的独立工作副本：一个加 API，一个重构认证模块，一个写测试。

![Agent Manager 的 worktree 列表：New API、Refactor auth、Write tests 三个任务各有独立 worktree，右侧显示当前分支、基准分支、会话数和改动行数。](agent-manager-worktrees.png)

*图 2：原图，来源同上。每个任务一个 worktree，右侧能看到分支和改动行数。*

worktree 隔开的只是修改过程。做完以后，仍要像处理同事的分支一样，选择直接应用、提交或开 PR。我的理解是，两个任务如果改了同一处逻辑，冲突只是推迟到合并时才出现，所以拆任务时先看它们是否独立。

有一种情况可以共用同一个 worktree：一个 Agent 改代码，另一个只读代码，负责审查当前改动或查资料，这样没有合并的麻烦。

## 审查和比较

Agent Manager 自带 diff 查看器，可以像审 PR 一样在某一行写意见，写完点“Send all to chat”，文件路径、行号和那段代码会一起发给 Agent。比起说一句“这里不对，重做”，Agent 能准确知道是哪一行有问题。

同一个任务也可以同时交给几个模型，再比较结果。原文建议用在复杂或没有标准答案的事情上，例如棘手的重构、页面布局、架构选择。

公告里“原本几小时的工作几分钟完成”这类说法没有给出测试数据。
