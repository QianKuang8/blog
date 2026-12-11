---
date: '2026-09-18T09:36:25+08:00'
lastmod: '2026-12-11T16:40:54+08:00'
title: 'OpenAI 谈 GPT-6 Astra 的指令整理：重新检查为旧模型写的提醒，把完成标准写进请求'
summary: "换用 GPT-6 Astra 时，OpenAI 建议重新检查积累下来的 Skill、AGENTS.md 和任务提示：Skill 描述写清在什么情况下使用，文档按任务指向，删掉新模型已经会做的测试提醒；Astra 可能更早停下，要在请求里写明做到哪一步才算完成。"
description: "解读 OpenAI 关于 GPT-6 Astra 的指令整理建议：Skill 描述与渐进披露、AGENTS.md 的按需读取与授权、限制性措辞的调整，以及用完成标准避免过早停下。"
tags: ["skills", "prompt-engineering", "context-engineering", "openai"]
categories: ["好文分享"]
author: "Qian"
isCJKLanguage: true
showToc: true
learning_status: done
---

过去一年用 Codex 这类 Coding Agent 做项目，为了把模型引向好的结果，项目里往往积累了不少指令。Eric Provencher 在 OpenAI 开发者博客的[《Rethinking skills and prompts for GPT-6 Astra》](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)里说，每次模型发布都值得回头检查这些指令背后的假设，换到 GPT-6 Astra 时更是如此：模型更强了，以前要手把手交代的事，现在很多已经不用交代。

原文说的指令有三处：Skill、AGENTS.md 和每次任务的提示。文章不长，给了两组前后对照和一段授权示例，下面按原文的顺序整理。

## Skill：描述写清什么时候用，正文按需读取

Skill 本质上是存成 Markdown 文件的提示，可以附带资源和脚本，最适合指导某个具体的工作流，或者某个应用的用法。每个 Skill 的名称和描述都会加载进模型的上下文，模型据此判断什么时候用它。问题在于，现在大家习惯往项目里装很多 Skill，很多描述又太长；Skill 一多，Codex 会为了放得下而缩短各个描述，模型看到的信息变少，就更难选对。更糟的是，描述之间可能互相矛盾，或者过分强调使用时机，让模型加载一些对当前任务没有帮助的指令。

创建 Skill 常用 `$skill-creator` 这个 Skill，OpenAI 最近更新了它的指导，用来缓解实践中见到的许多失败情形。第一条是描述要尽量短，同时说清模型什么时候该用。原文给的对照是一个创建和校验 Postgres schema 迁移的 Skill：

| | 原文的描述 |
| --- | --- |
| 反例 | Create and validate Postgres schema migrations. Use when working with databases, queries, models, or persistence. |
| 正例 | Create and validate Postgres schema migrations. Use when adding or changing a migration, or reviewing its rollout. |

两条描述的前半句一样，差别在使用时机。反例写的是数据库、查询、模型、持久化这一整片领域，模型碰到任何和数据库沾边的事都可能把它加载进来；正例只写了三个动作：新增迁移、修改迁移、审查迁移的上线。

第二条是渐进披露（progressive disclosure）。读一个 Skill 要占上下文，让对话离压缩更近，还可能带进当前任务用不上的指导。包含多个工作流的 Skill，根文档应该只做一个最小的路由，指向辅助文档和脚本，给模型足够的线索去找，而不强迫它读当下用不到的内容。

第三条针对写法。很多 Skill 写成了详细的行程表或菜谱。模型理解细微差别和模糊表述的能力强了很多，过于具体的指导以前有帮助，现在反而可能拖累结果。仓库里的 Skill 还会指导其他贡献者的 Agent，这些 Agent 可能用的是别的模型：对 Sol 或 Luna 有用的指导，可能把 GPT-6 Astra 约束过度，所以要想想留下的指令会被哪些模型使用。

## AGENTS.md：文档按任务指向，重看测试提醒，给安全流程授权

AGENTS.md 在模型每次处理仓库时都生效，作者建议经常逐条检查，问一问这条还需不需要。改一个错别字之前，先读一叠文档或整张仓库地图，就太过了；GPT-6 Astra 能自己判断要读什么，用不着每次改动前都被推着把整个项目看一遍。原文的对照是：

| | 原文的写法 |
| --- | --- |
| 反例 | Before every edit, read architecture.md, database.md, and deployment.md. |
| 正例 | Use architecture.md for service boundaries, database.md for schema changes, and deployment.md when preparing a deployment. |

反例要求每次编辑前读三份文档，作者说这是消耗上下文、拖慢工作的好办法。指向文档本身仍然有用，前提是跟任务挂钩：正例里，涉及服务划分看 architecture.md，改 schema 看 database.md，准备部署时才看 deployment.md。作者也提醒，这些文档本身要保持更新。

测试提醒也要重新看。原文说，以前的模型需要鼓励才会运行测试、检查自己的工作，GPT-6 Astra 会自己做，同样的指令就可能导致多余的测试。

反过来，有些事要写得更明确。作者说 GPT-6 Astra 做事很彻底，但对一项任务要推进到多远会更犹豫，有时需要推一把。可以在 AGENTS.md 里为一个已知安全的工作流给出授权，原文的例子是本地测试：

> The local tests use disposable fixtures and have no production access. Run them, fix failures caused by the requested change, and rerun affected tests without asking for approval at each step.

这段授权写了三件事：为什么安全（测试用的是一次性 fixture，碰不到生产环境），可以做什么（运行测试，修复这次改动引起的失败，重跑受影响的测试），以及不必每一步都请求批准。

## 为旧模型收紧的措辞，可能让 Astra 停在半路

如果以前的模型曾在未经许可的情况下替你做事，你可能加过强硬的措辞，要求它先问再做。作者说这类措辞可以有用，但他认为 GPT-6 Astra 判断力好得多，不确定安全就不会去做；原文称它是 OpenAI 对齐得最好的模型，建议把它当作这样的模型来对待。原文没有给出支撑这一说法的评估数据。

如果这些限制当初是为了防止别的模型走得太远，换到 GPT-6 Astra 时可以考虑重新措辞：Astra 可能把它们看得太重，在你其实乐于让它继续的地方停下来。

## 把完成标准写进请求

作者说，如果你习惯了 GPT-5.6 Sol 接到请求后长时间持续工作，会觉得 GPT-6 Astra 在该不该停下上更拿不准：它可能做出第一版实现，就回来请你审查，而事情还没做完。

作者的办法是开工前定义完成。可能需要推 Astra 一直做到完全完成；如果任务包括让实现跑起来、检查结果、修复失败的部分，就把这些写进请求。要求第一版实现后停下来等审查，会把模型拉向更早的停止点，所以先想清楚，第一版之后是不是确实有需要你拍板的决定。如果希望它在第一轮之后继续探索，就说明要探索什么，在哪里停。

## 整理本身也可以交给 Astra

文章最后建议，换新模型是整理指令的好时机，但不必全部手工检查：可以让 GPT-6 Astra 按文中讨论的这些点，对你已有的 Skill 和指令做一次审计。

我的理解是，原文的建议有两类来由。一类和模型换代有关：以前的模型要提醒才跑测试，曾擅自替用户做事，写成详细菜谱的 Skill 对它们也有帮助；这些指令留到 GPT-6 Astra 上，会带来多余的测试、过早停下或约束过度。清理这一类时，可以逐条问这条指令当初针对什么问题，这个问题在新模型上还在不在。另一类主要出在上下文开销上，不换模型也值得改：Skill 太多、描述太长会被截短，每次编辑前读一叠文档既占上下文又拖慢工作，所以描述要短，根文档只做路由。原文几个正例的写法相同，都和具体任务挂钩：新增或修改迁移时用这个 Skill，准备部署时才读 deployment.md，修复这次改动引起的失败；反例要么是笼统的一整片领域，要么是每次编辑前这类无条件要求。

## 原文

- [Rethinking skills and prompts for GPT-6 Astra — Eric Provencher / OpenAI，2026-09-11](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)
