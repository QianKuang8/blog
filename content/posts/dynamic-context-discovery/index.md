---
date: '2026-04-09T22:13:00+08:00'
lastmod: '2026-12-22T14:39:42+08:00'
title: "Cursor 动态上下文发现：把完整资料留在可检索文件里"
summary: "Cursor 把长工具输出、对话历史、Skill、MCP 工具说明和终端记录都存成文件，窗口里只放名称或摘要，需要时再读。其中 MCP 工具说明改为按需读取后，会调用 MCP 工具的运行里总 token 减少 46.9%。"
tags: ["agentic-coding", "context-engineering"]
categories: ["好文分享"]
learning_status: done
---

Cursor 的 Jediah Katz 在 2026 年 1 月的 [Dynamic context discovery](https://cursor.com/cn/blog/dynamic-context-discovery) 里总结了一条经验：模型越强，预先塞给它的细节越少，它反而越容易自己找到相关内容。Cursor 因此把五类资料存成文件，让 Agent 用到时再读。

| 资料 | 窗口里先放什么 | 需要时怎么取 |
| --- | --- | --- |
| 很长的工具输出 | 不放全文，输出写入文件 | 用 `tail` 看结尾，不够再读其他部分 |
| 对话历史 | 一份摘要，加上历史文件的位置 | 搜索历史文件 |
| Skill | 名称和描述 | 用 `grep` 或语义搜索找到，再读正文 |
| MCP 工具 | 包括工具名称在内的一小段说明 | 到对应服务器的文件夹里查 |
| 终端记录 | 自动同步成本地文件 | 用 `grep` 找相关输出 |

## 截断会丢信息，存成文件不会

Cursor 自己的工具可以把返回格式做得很精简，shell 命令和 MCP 这类第三方工具管不了，常常返回一大段 JSON。很多编码 Agent 的做法是直接截断，可能正好截掉要用的部分。Cursor 把输出写进文件，Agent 先看末尾，不够再读。这样也能少触发几次不必要的摘要。

摘要本身同样会丢东西。窗口用满后，Cursor 生成一份摘要，换到新窗口继续，Agent 可能就此忘掉任务的关键细节。所以摘要旁边会附上历史文件的位置，发现缺了什么，可以回去搜。

![对话历史以文件形式保留：上下文超限后对话被摘要，之后用户要求更新实验元数据，Agent 回查此前的对话记录，找到所需信息。](chat-history-as-file.png)

*图 1：原图，来源：[Cursor 动态上下文发现](https://cursor.com/cn/blog/dynamic-context-discovery)。用户要求更新实验元数据，摘要里没写结果存在 S3 的哪个位置，Agent 从历史文件里找了回来。*

我的理解是，这要求 Agent 意识到自己少了东西。它把不完整的摘要当成全部事实时，文件放在那里也没用。各家怎样处理这个问题，见概念页[上下文压缩]({{< relref "/concepts/context-compaction" >}})。

## MCP 工具：只留名称，省下 46.9%

有些 MCP 服务器带很多工具，每个说明都很长，而大部分用不上；同时装几个服务器，浪费更多。Cursor 认为不能指望每个服务器自己优化，编码 Agent 应该负责，于是把工具说明同步到文件夹，窗口里只留名称这类简短信息。

A/B 测试显示，在会调用 MCP 工具的运行里，Agent 的总 token 减少了 46.9%。原文说结果统计上显著，但会随安装的 MCP 数量大幅波动。这里没有报告任务成功率有没有变化。

![按需加载 MCP 工具前后的 token 构成对比：图例为系统指令、工具和 MCP 文件读取，MCP 文件读取只在改后出现；标注总 token 减少 46.9%。](mcp-dynamic-discovery-tokens.png)

*图 2：原图，来源同上。缩短的是浅灰色的工具（Tools）一段，改后多出一小段蓝色的 MCP 文件读取。条的长度是示意，和 46.9% 不成比例。*

团队也考虑过做一个工具搜索，最后选了文件夹。搜索会把所有工具打散在一个扁平的索引里；每个服务器一个文件夹，列一下目录，就能看到同一服务器的全部工具。Agent 还能用 `rg` 和 `jq` 过滤说明。Claude Code 选的是另一条路：工具名称留在请求里，用 ToolSearch 加载完整定义，见 [Claude Code 团队谈 Prompt Caching]({{< relref "/posts/claude-code-prompt-caching-is-everything" >}})。

文件还能记录状态。以前某个 MCP 服务器需要重新登录时，它的工具会直接从 Agent 眼前消失，用户也不知道怎么回事；现在 Agent 知道工具还在，只是要登录，可以主动提醒用户。

## 终端记录：直接问“为什么我的命令失败了”

过去要把终端输出复制给 Agent，现在集成终端的内容会自动同步成文件。用户直接问，Agent 知道指的是哪条命令。服务器这类长时间运行的进程日志很长，用 `grep` 找相关几行就够了。

## 为什么是文件

原文没有断言文件会是最终的接口，只说它简单又强大，比新造一层将来可能不适用的抽象更稳妥。LangChain 从另一个角度解释了文件系统为什么适合 Agent，见[用文件系统做 Agent 的上下文工程]({{< relref "/posts/filesystems-for-context-engineering" >}})。
