---
date: '2026-08-31T15:45:00+08:00'
lastmod: '2026-12-22T14:40:13+08:00'
title: "Claude Code 团队谈会话管理：继续、回退、压缩与委派"
summary: "每轮结束后有五个选择：继续、回退、清空、压缩、派子 Agent。走错了路，回退重来通常比继续纠正好；压缩要趁早，并告诉它接下来做什么；只要结论的活交给子 Agent。"
tags: ["agentic-coding", "context-engineering"]
categories: ["好文分享"]
learning_status: done
---

Claude Code 团队的 Thariq Shihipar 在 2026 年 4 月的 [《Session management and 1M context》](https://claude.com/blog/using-claude-code-session-management-and-1m-context) 里讨论了一个问题：窗口有 100 万 token 以后，会话该怎样管理。窗口大了，长任务更可靠，但内容越多，模型的注意力越分散，旧的无关内容会干扰当前任务，原文称为 context rot，并说影响不大。

Claude 每做完一步，你都有五个选择：

![五种会话操作按保留多少已有上下文排列：新会话只带用户写的简报，compact 留下有损摘要，子 Agent 保留主会话已有的全部内容，只多一条返回的结果，rewind 保留前缀、截掉末尾，continue 全部保留。](context-carry-forward-options.png)

*图 1：原图，来源：[Using Claude Code: session management and 1M context](https://claude.com/blog/using-claude-code-session-management-and-1m-context)。从左到右，带进下一步的内容越来越多。*

| 情况 | 选择 | 原因 |
| --- | --- | --- |
| 同一件事，内容都还用得上 | 继续 | 不必花钱重新读一遍 |
| 走错了路 | 回退（双击 Esc） | 留下读过的文件，丢掉失败的尝试 |
| 做到一半，积了很多旧的调试过程 | `/compact` 加提示 | 省事，由 Claude 判断什么重要 |
| 换一件新的事 | `/clear` | 带什么过去由你决定 |
| 下一步会产生大量输出，只要结论 | 子 Agent | 过程留在子 Agent 那边 |

## 走错了，回退通常好过纠正

Claude 读了五个文件，试了一种做法，不行。你可能会接着说“不行，换 X 试试”。原文说，更好的做法往往是回退到刚读完文件的地方，把学到的写进新提示：“别用 A，foo 模块没有提供那个接口，直接用 B。”

![纠正与回退的对比：连续纠正时，上下文包含文件读取、两次失败尝试、两次纠正和最终修复；回退后只剩文件读取、一条说明和修复。](correcting-vs-rewinding.png)

*图 2：原图，来源同上。连续纠正会把两次失败都留在上下文里；回退以后只剩读过的文件、一条说明和修复。*

也可以用“summarize from here”，让 Claude 先把教训写成一段交接，再回去。原文说得很形象：像是未来的它试过失败以后，给过去的自己留了张纸条。

原文只说回退会把之后的消息移出上下文。改过的文件、跑过的命令有没有恢复，要自己确认。

## 压缩失败，常因为它不知道你接下来要做什么

一次长时间调试触发了自动压缩，摘要写的都是这次调试。你接着说“再修一下刚才在 `bar.ts` 看到的那个警告”，它却可能已经不记得了，因为那个警告和当时的主线无关，被摘要丢掉了。

还有一个不利因素：自动压缩发生在上下文最长的时候，受 context rot 影响，模型那时恰好最不聪明。窗口有 100 万 token，就有余地趁早自己压缩，顺便告诉它方向，例如 `/compact focus on the auth refactor, drop the test debugging`。

`/clear` 是另一头：什么重要由你自己写。“我们在重构认证中间件，约束是 X，相关文件是 A 和 B，已经排除了做法 Y”，然后从头开始。更费事，但留下的都是你认为有用的。

压缩时怎样取舍，有没有办法少丢一点，见概念页[上下文压缩]({{< relref "/concepts/context-compaction" >}})。

## 新任务开新会话，也有例外

原文的经验是换任务就换会话。例外是两件事紧密相关，例如刚写完功能，接着写它的文档：新会话要把刚才的文件重读一遍，更慢也更贵。

## 只要结论，就派子 Agent

Anthropic 内部用一个问题来判断：这些工具输出以后还要用，还是只要结论？只要结论就派出去，例如照着 Spec 验证结果，读另一个代码库弄清它怎样做认证，根据 git 改动写文档。

![父会话与子 Agent 上下文：父会话派出探索任务，子 Agent 读取 20 个文件、执行 12 次搜索、遇到 3 次死路，只把最终报告返回父会话。](subagent-context.png)

*图 3：原图，来源同上。子 Agent 读了 20 个文件、搜了 12 次、走了 3 次死路，主会话只收到一份报告。*

我的理解是，验证类任务只交回“通过”不够，还要写清查了什么、证据在哪里，不然主会话没法复查。更多委派的写法见 [Claude Code Subagents]({{< relref "/posts/subagents-in-claude-code" >}})。
