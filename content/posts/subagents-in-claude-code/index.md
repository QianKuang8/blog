---
date: '2026-06-05T21:20:00+08:00'
lastmod: '2026-12-22T14:39:42+08:00'
title: "Claude Code Subagents：怎样拆分任务与交接结果"
summary: "要读十个以上文件，或有三件以上互不依赖的事，就该考虑派子 Agent。前后依赖、改同一个文件或很小的任务，留在主会话更简单。委派时写清范围、是否并行和要交回什么。"
tags: ["agentic-coding", "agent", "context-engineering"]
categories: ["好文分享"]
learning_status: done
---

Claude 官方博客在 2026 年 4 月的 [《How and when to use subagents in Claude Code》](https://claude.com/blog/subagents-in-claude-code) 里，说明了什么时候该派 subagent，以及怎样派。subagent 有自己的上下文窗口，接到任务后独立完成，只把结果交回来。原文把它比作浏览器的标签页：临时去查一件事，主线不受影响。

例如在一个大型 TypeScript monorepo 里做新功能，途中总要查些别的：现有服务怎样做认证，日期格式化有没有公用函数，设计系统里有没有相近的组件。这些都不需要完整的项目背景，放在主会话里查，只会越积越多。

## 什么时候派

原文给了一条可以直接用的标准：要探索十个以上文件，或者有三件以上互不依赖的事，就该让 Claude 派 subagent。

| 适合派 | 信号 | 得到什么 |
| --- | --- | --- |
| 先调查再动手 | 要读几十个文件才能弄清背景 | 主会话只收到总结 |
| 几件独立的事 | 子任务之间没有依赖 | 同时做，更快完成 |
| 需要没有成见的审查 | 不希望之前的讨论影响判断 | 审查者不知道实现时的取舍和假设 |
| 提交前复核 | 想再要一个意见 | 查出只为通过测试而写的代码、漏掉的边缘情况 |
| 分阶段的工作 | 设计、实现、测试，交接清楚 | 每个阶段只看自己需要的材料 |

不适合派的情况同样具体：

- **前后依赖。** 第二步要用第一步的全部输出，第三步两样都要，一个会话做完更清楚。
- **改同一个文件。** 两个 subagent 同时改，很容易冲突。
- **任务很小。** 派出去的开销比活本身还大。
- **需要互相商量。** subagent 只能向主会话汇报，彼此不能通信。这种情况要用 agent teams，更重也更贵。

## 委派时写清三件事

原文的示例提示是：

> Use subagents to explore this codebase in parallel: 1. Find all API endpoints and summarize their purposes 2. Identify the database schema and relationships 3. Map out the authentication flow. Return a summary of each, not the full file contents.

它写明了三件独立的任务、要求并行，以及交回总结、不要整份文件。范围越具体越好，“查支付是怎么做的”好过“什么都看看”。

并行修改也一样。原文让三个 subagent 分别改 `users.ts`、`orders.ts`、`products.ts` 的错误处理，都照着 `auth.ts` 的写法，耗时大致相当于一个 subagent 做一份。

有先后顺序的工作用文件交接：第一个 subagent 设计 API，写进 `docs/api-spec.md`；第二个照着实现后端；第三个写集成测试。

![左栏为并行：主会话分派三个 subagent 分别修改 users.ts、orders.ts、products.ts，再由主会话整合；右栏为顺序交接：先设计 API 契约并写入 docs/api-spec.md，下一阶段读取后实现后端端点，再为实现编写集成测试。底部列出同一文件并行修改和每步依赖大量隐含细节两种不宜直接拆分的情况。](parallel-vs-pipeline-handoff.svg)

*图 1：重绘，依据 [How and when to use subagents in Claude Code](https://claude.com/blog/subagents-in-claude-code) 对并行修改、pipeline 和不宜使用 subagent 情形的说明整理，原文没有对应示意图。文件名取自原文的示例提示，图中的注意事项含本站归纳。*

审查要明确说“不要看我们之前的讨论”，并且只给读取权限。原文的 `security-reviewer` 示例要求每条发现带文件和行号、按优先级排列，没发现问题就直说，不要编。我的理解是，还要把需求一起交给它，否则它只能看代码写得好不好，看不出做错了目标。交回主会话的内容也应该能复查：结论、证据在哪里、还有什么没确认。

## 反复用到，再固定下来

原文建议先在对话里直接说，发现某类请求总在重复，再选一种方式固定：

| 方式 | 适合什么 |
| --- | --- |
| 自定义 subagent（`.claude/agents/`） | 固定一个专家：自己的提示、工具权限，可以指定模型 |
| `CLAUDE.md` | 每次都生效的规定，例如“代码审查一律用只读 subagent” |
| Skill | 按需运行的多步流程，例如 `/deep-review` 并行跑安全、性能、风格三项审查 |
| Hook | 到某个时刻自动执行，例如结束前先跑测试 |

自定义 subagent 的描述决定 Claude 什么时候派它，要写触发条件：“提交前审查代码的安全问题”好过“安全专家”。也不要建太多，选项一多，自动委派就不准，多数团队最后只留几个。

原文的 Stop hook 示例会在测试失败时拦住 Claude，让它继续修。但为了避免死循环，脚本只拦一次，第二次就放行，所以它保证不了结束时测试一定通过。

什么时候该把子 Agent 并回主循环，见 [Anthropic 谈子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop" >}})；几家来源的共识和分歧，见概念页[子 Agent：拆还是合]({{< relref "/concepts/subagents" >}})。
