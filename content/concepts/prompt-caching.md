---
title: "Prompt Caching"
summary: "缓存复用的是从开头算起完全相同的前缀。工具定义、模式切换、压缩和换模型都会影响命中，而命中率本身不代表任务做得更好。"
date: "2026-12-22T11:32:18+08:00"
lastmod: "2026-12-22T11:32:18+08:00"
takeaway: ""
---

模型处理输入时要先做 prefill。如果新请求的开头与之前某次请求完全相同，这一段的计算可以复用，这就是 Prompt Caching；底层复用的是 KV Cache。Agent 每一轮都要重发越来越长的历史，因此它对长任务的成本和延迟影响很大：Manus 报告自己的输入与输出 token 之比约为 100:1（[Manus 的上下文工程]({{< relref "/posts/manus-context-engineering" >}})）。

## 几篇来源都同意的

- **匹配的是前缀，从开头连续比到第一处不同。** 在系统提示开头加一个时间戳，后面的内容即使一字未改也无法命中。所以“内容大部分一样”还不够（[Auto-Caching]({{< relref "/posts/prompt-auto-caching-with-claude" >}})）。前缀还要先被写入过缓存才能命中，由显式断点或自动缓存决定写到哪里。
- **越稳定、越通用的内容越靠前。** Claude Code 的顺序是系统提示与工具、项目级 `CLAUDE.md`、会话背景、消息（[Claude Code 团队谈 Prompt Caching]({{< relref "/posts/claude-code-prompt-caching-is-everything" >}})）。Cursor 把工具和系统指令放在缓存断点之前，把 Skill、子 Agent 和环境信息放到断点之后的消息里（[Cursor 的 token 效率优化]({{< relref "/posts/cursor-improved-token-efficiency" >}})）。
- **状态变了就追加消息，不改旧内容。** Codex 遇到工作目录或权限变化时，尽可能追加一条新消息说明最新状态（[Codex Agent Loop]({{< relref "/posts/unrolling-codex-agent-loop" >}})）；Claude Code 用 `EnterPlanMode` 和 `ExitPlanMode` 两个工具表示模式切换，工具定义保持不变。
- **缓存省的是重复计算。** 命中以后上下文长度不变，无用内容仍然占着窗口。

## 常见的失效原因

| 原因 | 例子 | 处理 |
| --- | --- | --- |
| 开头有变化的内容 | 系统提示里的精确时间戳 | 移到后面的消息里 |
| 顺序不固定 | Codex 早期 MCP 工具枚举顺序不固定；JSON 键顺序变化 | 固定排序，确定性序列化 |
| 中途增删工具 | 每一步换一套工具定义 | 保留定义，限制可选动作，或按需加载完整说明 |
| 中途换模型 | 缓存与模型绑定，新模型要从头处理 | 比较整次调用的费用，或交给子 Agent |
| 压缩时换了系统提示 | 另起一个摘要请求 | 沿用父会话的前缀，在末尾追加压缩指令 |
| 间隔太久 | Claude 默认有效期 5 分钟，命中会刷新；生成和等工具都在计时 | 改用 1 小时缓存，写入更贵 |

最后一行来自 [Claude Platform 成本优化]({{< relref "/posts/reducing-cost-and-improving-performance-with-claude-platform" >}})，以该文 2026 年 9 月查阅的文档为准。Uber 的用法可以对照：常有长停顿的人工会话改用 1 小时，短时子 Agent 任务保留 5 分钟（[Uber 软件工厂]({{< relref "/posts/uber-efficient-software-factory" >}})）。

## 分歧

**工具该不该动态加载。** Manus 在 2025 年 7 月的做法是保留全部定义，用状态机和 logit masking 限制此刻能选哪些，理由有两个：改动前部的定义会让后面的缓存失效；历史里调用过的工具突然没了定义，模型可能作出不一致的动作。后来 Claude Code 的 Tool Search 和 Cursor 都采用按需加载：常驻部分只留轻量名称或高频工具，需要时再取完整说明。两种做法都在保护前缀。区别在于是否接受全部定义常驻的开销，以及推理接口能不能约束可选动作。

**同一会话能不能换模型。** Claude Code 团队不建议中途切换，理由是十万 token 的历史要由新模型重新处理。周星星介绍的 Antigravity Orchestrator 则让一重一轻两个模型共用会话：按作者的估算，轻量模型接手时建一次缓存，之后十几步都命中自己的低价缓存，整轮反而更省，前提是执行过程不会“两步一卡壳”（[Antigravity CLI 编排]({{< relref "/posts/antigravity-cli-agent-orchestration" >}})）。我的理解是，要比较的是重建缓存的费用，和换过去以后能连续跑多少步。

## 怎样衡量

- 分开记录未缓存输入、缓存写入、缓存读取和输出。Claude 返回的 `input_tokens` 不含缓存写入和缓存读取，不能当作全部输入量。
- 读懂降幅的分母。Lance Martin 文中 Claude 当时的缓存读取价是普通输入的 10%，只适用于命中的那部分输入；Cursor 的 20% 指冷缓存未命中率的降幅，组合优化后用户 token 成本降了 7%。
- 命中率下降时，先逐字比较两次请求的前缀，再查两次请求的间隔。
- 同时看任务结果。为了命中率而不告诉模型文件已经改了，省下的钱可能又花在返工上。

缓存也可能出错。Z.ai 在 GLM-5 的推理服务里遇到过两种 KV Cache 竞态，表现为偶发乱码和重复。离线排查时，要保留请求时序并加压，才复现出每万次请求约 3–5 次异常（[GLM-5 推理故障]({{< relref "/posts/scaling-pain-coding-agent-serving" >}})）。这是自托管推理要额外考虑的部分。

## 还没有答案

上面的降幅都来自各公司自己的负载，来源没有给出同一任务在不同布局下的公开对照。压缩与缓存怎样配合最省，也要在自己的会话节奏上测。相关取舍见[上下文压缩]({{< relref "/concepts/context-compaction" >}})。
