---
title: "上下文压缩"
summary: "上下文快满时怎样腾出空间又能接着做：摘要、外置和换窗再查三种做法，分别把“哪些细节以后还用得到”这个判断放在什么时候。"
date: "2026-12-22T11:32:18+08:00"
lastmod: "2026-12-31T16:06:05+08:00"
takeaway: ""
---

Agent 每调用一次工具，历史就长一截，窗口迟早会满。上下文压缩指的是用更短的材料替换旧历史，让任务在剩下的空间里继续。各家做法的差别，主要在于什么时候决定保留哪些细节，以及漏掉的细节还能不能找回来。

## 几篇来源都同意的

- **摘要必须取舍，难点是预测后面要用什么。** Claude Code 团队的例子是：长时间调试后触发自动压缩，用户接着要修之前在 `bar.ts` 看到的另一个 warning，而摘要集中写了调试主线，可能已经漏掉它（[会话管理]({{< relref "/posts/claude-code-session-management-1m-context" >}})）。
- **原始材料要留一个找回的入口。** Manus 从上下文里移除网页和文档的正文，保留 URL 和文件路径（[Manus 的上下文工程]({{< relref "/posts/manus-context-engineering" >}})）；Cursor 把长工具输出写进文件，让 Agent 先看末尾、需要时再读，对话摘要也附上完整历史文件的引用（[动态上下文发现]({{< relref "/posts/dynamic-context-discovery" >}})）；Harrison Chase 也提到，压缩后仍保存原始消息，方便回查（[长程 Agent 访谈]({{< relref "/posts/context-engineering-long-horizon-agents-langchain-harrison-chase" >}})）。
- **失败记录有用。** Manus 把失败的动作和报错留在上下文里，让模型知道哪条路走不通。Claude Code 团队建议回退掉失败的过程，再把教训写进新提示。两种做法保留的篇幅不同，都没有让失败原因消失。

## 三种做法

| 做法 | 什么时候挑选细节 | 漏掉的细节怎样找回 | 主要代价 |
| --- | --- | --- | --- |
| 摘要：把历史压成一份交接材料 | 压缩的那一刻 | 摘要里没有就要另找日志、文件，或重新验证 | 一次摘要调用；写错状态会误导后续工作 |
| 外置：大块内容写进文件，窗口留路径 | 写入时留线索，用到时再读 | 沿路径读取 | 要维护命名和路径，读取本身也花步骤 |
| 换窗：平时记笔记，满了就开新窗口 | 笔记先记进度，下一步再决定读什么 | 按笔记里的引用查询历史，或直接搜索 | 依赖笔记质量；Codex 的做法还依赖历史查询服务 |

前两种可以叠加：Lance Martin 描述的顺序是先外置大块结果，必要时再总结，摘要漏了条件还能回到文件核对（[长程 Agent 设计模式]({{< relref "/posts/effective-agent-design" >}})）。第三种是 Codex 在 2026 年 9 月加入的实验入口，切窗时跳过摘要生成；所查版本里它与原有压缩路径并存（[Codex 上下文压缩的新实验]({{< relref "/posts/from-compaction-to-context-recovery" >}})）。Lance Martin 介绍的 Ralph Loop 思路相近：每一轮由新的 Agent 读取任务文件、进度文件和 Git 历史，再选下一项任务。

Codex 的传统压缩自己也换过形态：早期由 `/compact` 请求模型写摘要，后来引入 `/responses/compact` 端点，返回的内容里包含不透明的压缩项（[Codex Agent Loop]({{< relref "/posts/unrolling-codex-agent-loop" >}})）；2026 年 9 月的源码里，文字摘要和远端压缩两条路径都在。远端的压缩状态无法直接阅读，也就很难靠人工检查漏了什么。

## 分歧

**什么时候压缩。** Uber 把交互工具的自动压缩阈值设为 400K token（[Uber 软件工厂]({{< relref "/posts/uber-efficient-software-factory" >}})）。Claude Code 团队更强调由人主动压缩并给出方向，例如 `/compact focus on the auth refactor, drop the test debugging`。我的理解是，前者管成本，后者管下一步的方向，两者可以同时用。

**要不要清空重来。** Anthropic 的长任务实验里，Sonnet 4.5 接近上限时容易过早收尾，团队用清空窗口加结构化交接来缓解；到 Opus 4.5 这种行为明显减轻，于是改为连续会话配合自动压缩（[长任务实验]({{< relref "/posts/harness-design-long-running-apps" >}})）。Codex 的换窗实验走的是相反方向：从压缩历史转向开新窗口，再靠笔记恢复。我的理解是，合适的做法会随模型改变，换模型后值得重新比较。

## 怎样选

- 同一任务、旧过程很多：带方向地压缩，写明目标、约束、已确认的结果和待验证项。
- 单条输出特别大：先写进文件，窗口里留路径和几行要点。
- 筛选条件已经明确时，可以在结果进入窗口前就做取舍。比如查 20 个部门的报销，由脚本读明细，模型只看超预算的记录（[gaocegege 谈 Code Mode]({{< relref "/posts/tool-calling-code-mode" >}})）。
- 转向无关的新任务：清空，自己写一份简短说明。
- 接下来要翻很多材料、只要一个结论：交给[子 Agent]({{< relref "/concepts/subagents" >}})，从源头减少主窗口的增长。

压缩用较短的材料替换旧消息，请求从替换处开始就变了，后面的缓存要重新建立，见 [Prompt Caching]({{< relref "/concepts/prompt-caching" >}})。

检查压缩做得好不好，看它之后的几步：有没有重试已经失败的方案，有没有违反早先的约束，有没有把“单元测试通过”当成“问题已解决”。

## 还没有答案

这些来源都没有给出摘要、外置和换窗在同一组任务上的质量与成本对照。Codex 换窗方案是否更快、更省，那篇文章也没有测量。
