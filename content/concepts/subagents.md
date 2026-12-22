---
title: "子 Agent：拆还是合"
summary: "拆分换来独立上下文、并行和独立检查，代价是交接丢信息和额外开销。按信息依赖决定拆还是合，再用端到端评估验证。"
date: "2026-12-22T11:32:18+08:00"
lastmod: "2026-12-22T11:32:18+08:00"
takeaway: ""
---

子 Agent 是有自己上下文窗口的执行者：接收一份任务说明，独立工作，把结果交回主 Agent。它通常看不到主会话的历史，主会话也看不到它的过程。这种隔离既是收益的来源，也是损耗的来源。

## 几篇来源都同意的

- **拆分的单位是上下文，不是角色名称。** Anthropic 的 Applied AI 团队建议给每个子 Agent 一份几乎不依赖系统其余部分的工作，让它交回紧凑的结果；按问题类型拆，每交接一次信息就失真一点（[子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop" >}})）。
- **适合拆的有三类。** 要翻很多材料、只需要结论的探索；互不阻塞、不改同一文件的并行工作；不受实现过程影响的审查（[Claude Code Subagents]({{< relref "/posts/subagents-in-claude-code" >}})）。
- **交接内容要够下一步用。** 任务说明写清目标、约束和怎样算完成；返回结果带上证据位置和没确认的部分，只说一句“没有问题”无法复查。Harrison Chase 讲过一个失败例子：子 Agent 做了很多工作，最后只回复“见上文”，而主 Agent 只收到这句话（[长程 Agent 访谈]({{< relref "/posts/context-engineering-long-horizon-agents-langchain-harrison-chase" >}})）。
- **多花的开销要算总账。** 规划、委派、审查和返工都是成本，只看执行阶段变便宜会高估收益（[Devin Fusion]({{< relref "/posts/cognition-local-fusion" >}})）。

## 分歧：多拆还是少拆

| 来源 | 倾向 | 依据 |
| --- | --- | --- |
| Anthropic Applied AI，2026-10 | 默认单循环加 Skill 和工具，合并后得分更低才保留子 Agent | 几家企业部署的对比；一个客户自测，单循环比多 Agent 快约一倍 |
| Cursor，2026-09 | 去掉强烈鼓励委派的指令，让模型自己权衡 | 模型训练已逐渐覆盖委派；子 Agent 可能重复父 Agent 做过的探索 |
| DeepSeek Harness 团队，2026-10 | 由架构把对话和执行分开 | 合成消息实验里完成时间更短，读缓存 token 更多 |
| 周星星，2026-12（编辑日期） | 按任务形状选编排，能单线快改就不拉群 | 作者的使用经验和官方文档 |

我的理解是，这些结论大多不直接冲突，因为它们优化的目标不同。Anthropic 讨论的是对客产品里按团队拆出来的专职 Agent，主要问题是质量、延迟和维护；DeepSeek 团队讨论的是同时处理多路消息的常驻系统，主要问题是长任务阻塞响应，以及人要来回管理多个会话。

提示要不要鼓励委派，两边的经验不同。DeepSeek 团队的实验里，中性提示下主会话五次运行一次都没有委派；改为提示优先委派后，五次里有四次委派，完成时间中位数从 20.4 分钟降到 13.8 分钟，接近分离架构的 12.4 分钟，但 p95 仍有 29.0 分钟，分离架构是 15.7 分钟（[DeepSeek Super-agent]({{< relref "/posts/deepseek-super-agent" >}})）。Cursor 则认为模型训练已逐渐覆盖委派，去掉了这类强提示（[token 效率优化]({{< relref "/posts/cursor-improved-token-efficiency" >}})）。

## 怎样判断

先问三个问题：

1. 两份工作要不要看同样的材料？总是先调 A 再调 B，就是合并的信号。
2. 主 Agent 之后还需要过程，还是只要结论？只要结论才适合隔离。
3. 检查者应不应该知道实现时的想法？独立验证要换一个新窗口，/boost 就让下一轮子 Agent 在空白窗口里，只拿着原始需求和上一轮报告去证伪（[Antigravity CLI 编排]({{< relref "/posts/antigravity-cli-agent-orchestration" >}})）。

要合并时，一次并入一个，并逐题看哪些任务翻转。Anthropic 的客服示例里，合并后延迟下降，但主 Agent 开始自己回答送达日期，跳过了物流专员；这个问题两次运行只出现一次。步骤和判断写进 Skill，硬性限制放进工具内部检查。

要保持拆分时，先定下谁对共享决定负责。Cursor 遇到过两个 planner 对同一概念作出不同设计，后来要求委派出去的子树不重复决定同一个问题（[Agent Swarm]({{< relref "/posts/from-agent-team-to-agent-swarm" >}})）。并行能省多少时间，看最慢的那条分支。

## 还没有答案

Anthropic 的文章没有公开企业部署对比的任务集和测量条件，DeepSeek 团队的实验用只消耗时间的工具代替了编码工作，两者都回答不了“同一个真实代码任务，拆开做和单独做谁的质量更高”。

最接近的是 Cognition 公布的评测：在 DeepSWE 1.1 上，Astra 单独做得 67.6 分、7.88 美元，配上 SWE-2 执行得 67.3 分、4.69 美元；在 Terminal-Bench 4 上，成本从 10.08 美元降到 6.06 美元，分数也从 55.6 降到 50.0。两组结果不一致，而且拆分的同时换了执行模型，分不清各自的作用。放到自己的项目上，仍要用自己的任务跑端到端评估，做法见[评估器校准]({{< relref "/concepts/evaluator-calibration" >}})。
