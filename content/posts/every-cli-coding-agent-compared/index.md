---
date: '2026-04-09T23:16:00+08:00'
lastmod: '2026-12-22T15:00:19+08:00'
title: "CLI Coding Agent 盘点：36 个工具与四个比较维度"
summary: "Michael Livshits 列出 36 个终端 Coding Agent，认为多数人只需看四个：OpenCode 开源，Claude Code 功能最全，Gemini CLI 免费，Codex CLI 性能好。功能表要逐格看：同在“沙箱”一栏，有的是操作系统自带的隔离，有的靠 Docker，Cline 填的却是检查点。"
tags: ["agentic-coding", "行业动向"]
categories: ["好文分享"]
learning_status: done
---

Michael Livshits 在 2026 年 2 月的 [Every CLI coding agent, compared](https://michaellivs.com/blog/cli-coding-agents-compared) 里，把当时能找到的 36 个终端 Coding Agent 列成表：10 个来自大厂和模型公司，26 个来自社区和独立团队，另有 4 个只负责同时管理多个 Agent 的工具。Star、免费额度和功能变化很快，下面的数字都是当时的记录，本站没有逐个安装测试。

作者认为，对多数人来说只有四个值得先看：

| Agent | Star | 许可证 | 能否用本地模型 | 免费额度 |
| --- | --- | --- | --- | --- |
| OpenCode | 9.75 万 | MIT | 能，75 家以上模型服务 | 工具免费，模型自付 |
| Gemini CLI | 9.36 万 | Apache-2.0 | 不能 | 每天 1,000 次请求 |
| Claude Code | 6.4 万 | 专有 | 不能 | 无 |
| Codex CLI | 5.9 万 | Apache-2.0 | 能，Ollama、LM Studio | 无 |

他的一句话理由是：OpenCode 开源，Claude Code 功能最全，Gemini CLI 免费，Codex CLI 性能好（2025 年年中从 TypeScript 改写成了 Rust）。

其余的多半解决某个具体问题。想自己做 Agent，可以从只有 4 个工具的 Pi 改起；想像 Git 分支那样试几种计划，看 Plandex；用 JetBrains，看 Junie CLI。

表格的列很多，我按四个问题整理。

## 能接哪些模型

Claude Code 只能用 Claude。想用本地模型，作者推荐 OpenCode、Aider 或 Kilo Code，三个都支持 Ollama，Kilo Code 号称能接 500 多个模型。这一条最先筛，不满足就不用往下看了。

## 怎样记住项目约定

多数工具启动时会读一份项目说明，名字各不相同：Codex 和 OpenCode 用 `AGENTS.md`，Claude Code 用 `CLAUDE.md`，Gemini CLI 用 `GEMINI.md`。Warp 除了自己的 `WARP.md`，也读其他几家的文件，换工具时不用重写。表里 Aider 和 OpenHands 这一栏是“无”。

我的理解是，同一份说明能被读到，不代表各家照做的程度一样，换工具以后要试一下关键约定还管不管用。

## “沙箱”一栏写的不是同一件事

| Agent | Linux | macOS | 网络 |
| --- | --- | --- | --- |
| Claude Code | bubblewrap | Seatbelt | 经过代理，按白名单放行 |
| Codex CLI | Landlock + seccomp | Seatbelt | 默认关闭 |
| Gemini CLI | Docker/Podman | Seatbelt | 经过代理 |
| OpenHands | Docker | Docker | 隔离 |

作者看重 Claude Code 和 Codex CLI 用的是操作系统自带的隔离，不用装 Docker，因为很少有人愿意为了一个命令行工具去装它。

另一张功能总表里，Aider、Continue CLI 和 Warp 的沙箱一栏是“无”，Cline CLI 填的是“检查点”。我的理解是，检查点能把文件恢复到之前的状态，但拦不住 Agent 当时去读别的目录或访问网络。Claude Code 的权限审批又是另一回事，它管的是动作做之前要不要问人。所以隔离、审批、回退要分开问，三者的区别见概念页 [Agent 的权限与隔离]({{< relref "/concepts/agent-permissions" >}})。

## 怎样同时做几件事

表中主要工具大多支持子 Agent，Aider 和 Warp 不支持。

Claude Squad、Toad、Superset 和 Emdash 是另一类，它们自己不写代码，只负责并行运行和切换多个 CLI Agent，例如 Claude Squad 用 tmux 和 Git worktree 给每个 Agent 一个独立的工作目录。我的理解是，单个 Agent 已经做得不错、只是几件事排不开时，这类工具才有用；如果它本身总是误解需求，多开几个只会多出几份错误。

## 从名单到选择

原文是一份名单，没有让这些工具做同一组任务。用它选出两三个候选以后，还要拿自己的仓库试，例如做一次跨文件修改、一次测试失败后的修复，比较改对没有、中途要人帮几次、花了多少时间和钱。
