---
date: '2026-04-06T10:30:00+08:00'
lastmod: '2026-12-22T15:00:19+08:00'
title: "拆解 Codex Agent Loop：从工具结果到下一轮推理"
summary: "Codex 的一轮对话里，可能要调用几百次工具。每次再请求模型，都要把完整历史重发一遍，靠稳定的前缀命中缓存，采样开销才不会随历史长度成平方增长；窗口快满时自动压缩，换成更短的输入继续。"
tags: ["agent", "agentic-coding"]
categories: ["好文分享"]
learning_status: done
---

OpenAI 的 Michael Bolin 在 2026 年 1 月的[《深入解析 Codex 智能体循环》](https://openai.com/zh-Hans-CN/index/unrolling-the-codex-agent-loop/)里，沿着一次次 API 请求讲了 Codex CLI 怎样工作。下面的字段、端点和配置项都是当时的实现。

## 一轮对话，多次调用

用户说“给 README.md 加一张架构图”，Codex 要先准备好发给 Responses API 的请求。请求有三个主要字段：`instructions` 是模型指令，`tools` 是工具定义，`input` 是一串消息。用户这句话排在 `input` 的最后，前面已经有几条由 Codex 放进去的内容：

1. 权限说明：沙盒允许写哪些目录、能不能联网、什么时候要问用户。
2. `config.toml` 里的开发者指令（可选）。
3. 项目指令（可选）：先读 `$CODEX_HOME` 里的全局 `AGENTS.md`，再从 Git 根目录到当前目录逐级收集，后一部分默认上限 32 KiB；配置了 Skill 时，再加上它们的元数据。
4. 环境：当前目录和所用的 shell。

模型读完，返回一个工具调用，例如用 shell 执行 `cat README.md`。Codex 执行命令，把模型的推理项、这次调用和命令输出一起追加到 `input` 末尾，再发一次请求。调用和输出用同一个 `call_id` 对应：

```text
reasoning              模型的推理项
function_call          call_id: call_8675309，cat README.md
function_call_output   call_id: call_8675309，文件内容
```

这样反复，直到模型不再调用工具，回一条给用户看的消息，例如“我加了一张图来说明……”。这一轮结束，控制权交还用户。原文提醒，Agent 的主要产出往往是磁盘上改过的代码，这条消息只表示它认为自己做完了。

## 每次都重发完整历史

Responses API 有一个 `previous_response_id` 参数，可以让服务端记住上一次的内容，客户端少传一些。Codex 当时没有用它，原因有两个：请求不依赖服务端状态，其他厂商更容易实现同样的接口；选择零数据保留的客户不允许服务端存对话，用了这个参数就得存。

模型的推理内容也随请求带着走。它以 `encrypted_content` 的形式返回，客户端看不懂，下次原样发回，由服务端解密。OpenAI 为零数据保留的客户保存解密密钥，但不保存数据。

代价是重复传输。每次请求都重发全部历史，整段对话累计发送的 JSON 按平方增长。作者认为网络流量是小头，模型采样才贵，所以重点放在缓存上：命中缓存时，采样开销从平方降为线性。

## 哪些改动会让缓存失效

缓存只认从头开始完全相同的前缀，所以 Codex 让旧请求始终是新请求的前缀，新内容只加在后面。

![Codex 请求的增长过程：第一次调用包含 instructions、tools、权限说明、项目指令、环境和用户消息；第二次调用原样保留这些项，再追加 reasoning、function_call 和 function_call_output；工作目录变化时追加新的环境消息；超过阈值后，input 被压缩返回的项目列表替换。](request-prefix-growth.svg)

*图 1：重绘，依据 [深入解析 Codex 智能体循环](https://openai.com/zh-Hans-CN/index/unrolling-the-codex-agent-loop/) 对请求构造、追加更新与压缩的说明整理，不是原文配图。绿色是和上一次请求相同的前缀，黄色是新追加的内容，蓝色是压缩后换上的内容；色块高度不代表 token 数。[查看完整图](request-prefix-growth.svg)。*

原文列了三类会打破前缀的操作：对话中途改工具，换模型（模型专属的指令也跟着变），改沙盒配置、审批模式或工作目录。

最后一类有办法绕开。权限变了，就追加一条新的权限消息；目录变了，就追加一条新的环境消息。旧消息不动，前缀还在。我的理解是，模型靠后面这条新消息得知最新状态。

MCP 工具尤其棘手。Codex 刚支持 MCP 时有个 bug，每次列出工具的顺序不固定，内容一样也命中不了。MCP 服务器还可以在中途通知“工具列表变了”，长对话里响应这个通知，可能带来一次代价很高的缓存未命中。其他产品怎样处理这类问题，见概念页 [Prompt Caching]({{< relref "/concepts/prompt-caching" >}})。

## 窗口快满时压缩

缓存省的是重复计算，历史占的窗口一点没少。token 数超过阈值后，Codex 用一份更短的列表替换整个 `input`。

早期要用户手动输入 `/compact`，由模型写一份摘要，当作后续对话的开头。后来 Responses API 提供了专门的 `/responses/compact` 端点，返回的列表里有一个 `compaction` 项，里面是加密内容，保存模型对原对话的理解。到原文发表时，超过阈值会自动调用这个端点。我的理解是，压缩换掉了整个 `input`，这部分缓存要重新建立，等于用一次缓存失效换回窗口空间。

## 沙盒只管 shell

原文顺带说明了一点：权限消息里描述的沙盒，只约束 Codex 自己的 `shell` 工具。MCP 服务器提供的工具不在里面，要自己做防护。模型看到的是同一张工具列表，每个工具受到的保护却不一样，接入第三方 MCP 时要单独检查。
