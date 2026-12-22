---
date: '2026-04-09T22:12:00+08:00'
lastmod: '2026-12-22T14:39:42+08:00'
title: "LangChain：用文件系统做 Agent 的上下文工程"
summary: "网页搜索一次返回 1 万 token，留在消息历史里每一轮都要付费。LangChain 的做法是把结果写进文件，再用 grep 找到需要的几行；计划、子 Agent 的发现和 Skill 说明也这样存。"
tags: ["agent", "context-engineering"]
categories: ["好文分享"]
learning_status: done
---

LangChain 在 2025 年 11 月的 [How agents can use filesystems for context engineering](https://blog.langchain.com/how-agents-can-use-filesystems-for-context-engineering/) 里，说明了 Deep Agents 为什么自带一组读、写、改、列目录和搜索文件的工具：文件系统给 Agent 一个统一的接口，可以随时存取、更新任意多的上下文。

## 先看上下文会在哪里出错

原文把上下文分成三个集合：Agent 能拿到的全部内容、回答问题需要的内容、实际取回的内容。目标是取回的内容盖住需要的内容，多余的越少越好。

![三个信息集合：蓝色是 Agent 可获取的全部上下文，绿色是回答问题 X 所需的信息，红色是 Agent 实际取回到上下文窗口的信息，绿色完全落在红色里面。](context-sets.png)

*图 1：原图，来源：[How agents can use filesystems for context engineering](https://blog.langchain.com/how-agents-can-use-filesystems-for-context-engineering/)。绿色是需要的，红色是取回的。红色超出绿色，是带进了无关内容；绿色落在红色之外，是漏了必要信息。*

以客服 Agent 查文档为例，有三种失败：

| 失败 | 例子 | 该修哪里 |
| --- | --- | --- |
| 需要的内容不在全部内容里 | 那一页文档没有建索引 | 接入数据 |
| 有，但没取回来 | 那一页已经建了索引，Agent 没搜到 | 检索方式 |
| 取回太多 | 只要一页，却读了 100 页 | 读取范围 |

最后一列是我按原文例子补的。

## 四种情况，文件各帮什么忙

**工具结果太长。** 一次网页搜索可能返回 1 万 token，大部分用不上，留在消息历史里却会跟着整段对话反复计费。把结果写进文件，Agent 再用 `grep` 搜关键词，只读相关的几行。几次搜索就能攒到几万 token，在窗口用满、请求报 400 错误之前，费用和效果早就变差了。

我的理解是，省下来的是没有读回来的部分。存进文件以后又把全文读一遍，等于没省。

**需要的内容超过窗口。** 有三样东西可以先放在外面：

- 计划：长任务先把计划写进文件，之后读回来，提醒自己本来要做什么。Manus 把这种做法叫作“通过复述来引导注意力”，见 [Manus 的上下文工程]({{< relref "/posts/manus-context-engineering" >}})。
- 子 Agent 的发现：直接写进文件，不必全靠口头汇报给主 Agent，减少传话时丢掉的信息。
- 操作说明：不全塞进系统提示，存成文件按需读取，Anthropic 的 Skill 就是这样。

**信息藏得很深。** 代码和 API 参考里能体现语义的文字很少，语义搜索容易找不准。Claude Code 主要靠 `glob` 和 `grep`。原文认为它好用有四个原因：模型专门训练过怎样浏览文件系统，目录本身就有逻辑结构，`grep` 能定位到具体的行，`read_file` 能指定读哪几行。语义搜索仍然有用，Cursor 的文章就讲了两者一起用的好处。用户只记得概念、说不出名字时，我的理解是更需要它。

**下次还会遇到。** 用户在对话里常会给出 Agent 缺的那条说明。Agent 可以当场写进自己的文件，下次就能用。原文认为这很适合姓名、邮箱、偏好这类零散事实，同时说明让 Agent 更新自己的指令还没有完全解决，仍是正在形成的做法。

## 产品里的效果

这篇只讲道理，没有给出对比数据。Cursor 在产品里做了相近的事：长输出、会话历史和 MCP 工具说明都放进文件，其中 MCP 工具改为按需加载后，会调用 MCP 工具的运行里总 token 减少了 46.9%，见 [Cursor 的动态上下文发现]({{< relref "/posts/dynamic-context-discovery" >}})。压缩历史时怎样取舍，见概念页[上下文压缩]({{< relref "/concepts/context-compaction" >}})。
