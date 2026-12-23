---
title: "行业观察阅读路径"
description: "从 Agent 产品与架构、团队分工到模型路线与开源生态，串起 Qian's Blog 中的行业观察文章。"
summary: "模型能力怎样变成产品、团队与生态的变化；读的时候分清哪些是已经运行的机制，哪些是作者的趋势判断。"
lastmod: "2026-12-23T11:32:20+08:00"
---

模型每出现一项新能力，就会有人判断产品形态、团队分工和行业格局将随之改变。这些判断有的来自团队复盘和公开的系统设计，有的来自访谈、年度综述和开源项目的热度统计，可信程度各不相同。这条路径的 {{< reading_path_count >}} 篇文章先看 Agent 产品与架构，再看团队和工作方式，最后看模型路线与开源生态。

## 先看结论

- 执行变便宜以后，瓶颈移到提出好需求、判断和验收。Manus 的产品经理来不及提供足够多的高质量需求，设计师要从更多候选里挑（[Manus 的组织改造]({{< relref "/posts/manus-ai-native-organization" >}})、[Paper 创始人谈设计]({{< relref "/posts/agent-era-design" >}})）。
- 能长时间执行的 Agent，要先写清怎样算合格，并把进度存成能恢复的状态（[2025 年 Agent 产品与架构]({{< relref "/posts/2025-ai-product-architecture-evolution" >}})）。
- 进入开源图谱说明项目有代表性，移出不等于被淘汰，先看筛选方法有没有变（[大模型生态全景图 2.0]({{< relref "/posts/llm-open-source-development" >}})）。

{{% reading_path %}}

## 几篇相近的文章怎样区分

路径里有两篇 2025 年的年度复盘，另有三篇都出自蚂蚁开源团队的生态图谱：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [2025 年 Agent 产品与架构]({{< relref "/posts/2025-ai-product-architecture-evolution" >}}) | Zippland，2025-11 | 产品从交互辅助转向持续执行以后，检查、恢复、状态和计费怎样跟着变 |
| [周星星的 2025 Agent 复盘]({{< relref "/posts/agent-year-review-claude-code-to-deep-agent" >}}) | 周星星，2025-12 | Deep Agent 怎样兼顾专业判断与长时间执行，Skills、子任务隔离、文件系统和工具分层各起什么作用 |
| [蚂蚁开源 Agentic AI Landscape]({{< relref "/posts/llm-oss-landscape" >}}) | 蚂蚁开源、InclusionAI，GitHub README（2026-06 保存） | 三层地图各回答什么问题，怎样从图谱找到项目资料 |
| [蚂蚁开源 2025 大模型生态快照]({{< relref "/posts/llm-open-source-2-landscape" >}}) | 机器之心，2025-05 | 135 个项目与热度趋势反映了哪些需求，怎样把生态图当作调查入口 |
| [蚂蚁开源大模型生态全景图 2.0]({{< relref "/posts/llm-open-source-development" >}}) | 机器之心，2025-09 | 新版有 114 个项目、39 个新增和 60 个移出，为什么不能全部读成项目被淘汰 |

两篇复盘的角度不同：Zippland 关注产品形态和架构，周星星讨论 Agent 怎样做到足够专业、长任务怎样分配上下文。三篇蚂蚁开源的材料里，GitHub 上的分层图谱附有持续维护的项目数据，适合先读；两篇机器之心报道是两个时间点的快照，筛选起点和热度门槛都不同，不能直接拿名单的增减判断技术方向的兴衰。

## 连着读能看出什么

**同样的组成部分，有人看好，也有人指出麻烦。** 周星星把 Skill 和子 Agent 当作 Deep Agent 的组成部分；[Tibo 的访谈]({{< relref "/posts/understanding-next-ai-wave" >}})对当前体验的批评正落在这里：Skill 需要维护，记忆不会可靠地记住一切，用子 Agent 又要人照料任务拆分和衔接。

**Manus 和 OpenAI 的团队可以对照。** 两家都先把 Agent 需要的知识和约束放到它能读到的地方。Manus 用 Mono 仓库给 Agent 统一入口，让产品经理直接改代码，由有发布权限的研发审核上线；OpenAI 的团队从空仓库开始坚持由 Codex 写代码，五个月合并约 1,500 个 PR，工程师从三名增加到七名。

**运行中的系统和趋势判断，要分开读。** ChatGPT 广告技术栈和 Manus 的流程是已经在用的做法；唐杰对领域模型的看法是没有实验对照的长期预期；GitHub Next 的 Continuous AI 是在给一类做法命名，也提醒生成变快会增加维护者的负担。

读完这条路径，应该能回答三个问题：一个行业判断来自运行中的系统、团队复盘，还是访谈和趋势统计；Agent 接手更多执行以后，团队里的人把时间花在哪里；一份生态图谱或热度榜能缩小调查范围，用于选型之前还要补哪些证据。

## 继续探索

- [Coding Agent 阅读路径]({{< relref "/topics/coding-agent" >}})：继续看 Coding Agent 的产品设计与团队工作流。
- [基础设施与扩展阅读路径]({{< relref "/topics/infrastructure" >}})：继续看新负载怎样改变推理服务、存储与代码仓库。
- [Stanford MS&E 435 课程笔记目录]({{< relref "/topics/stanford-mse435" >}})：继续看算力成本、企业落地与行业应用。
