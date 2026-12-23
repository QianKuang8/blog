---
title: "Skill：怎样写，怎样触发"
summary: "描述写清做什么、什么时候用，正文按需读取，重点写模型自己不知道的事实和坑。触发和效果分开测，再决定一段内容留不留。"
date: "2026-12-22T14:13:58+08:00"
lastmod: '2026-12-23T11:27:42+08:00'
takeaway: ""
---

Skill 是给 Agent 的一份工作说明：一个文件夹，里面有 `SKILL.md`，可以附带参考资料、模板和脚本。会话开始时，模型只看到每个 Skill 的名称和描述，判断和当前任务有关才读正文。所以一份 Skill 要过两关：该用的时候被选中，选中以后让结果更好。

## 几篇来源都同意的

- **描述要写什么时候用。** 名称和描述常驻上下文，是模型判断要不要读正文的依据。Anthropic 内部的经验也是说明使用时机，不能只摘要实现或罗列能力（[Anthropic 内部怎样用 Skill]({{< relref "/posts/claude-code-how-we-use-skills" >}})）。OpenAI 开发者博客给过一组对照：同一个 Postgres 迁移 Skill，写成“处理数据库、查询、数据模型或持久化时使用”，碰到任何数据库任务都可能被加载；写成“新增或修改迁移，或审查迁移上线时使用”，范围就清楚了。Skill 装得多、描述又长时，Codex 会缩短描述，模型更难选对（[GPT-6 Astra 的 Skill 与提示]({{< relref "/posts/rethinking-skills-and-prompts-for-gpt-6-astra" >}})）。
- **正文按需读取。** `SKILL.md` 放主要流程，接口细节放进引用文件，模板放进资源目录，重复操作写成脚本，这是 Anthropic 内部的做法。OpenAI 的建议相近：含多个工作流的 Skill，根文档只做路由，指向辅助文档和脚本。
- **写模型不知道的东西。** Thariq Shihipar 尤其强调 gotchas，也就是反复出现的具体错误，例如“幂等键 24 小时过期，不是 7 天”（[同一篇]({{< relref "/posts/claude-code-how-we-use-skills" >}})）。`claude-api` Skill 的例子也一样：补上 8 个缺少说明的功能后，评估分数从 66% 升到 74%（[自动化评估与 hillclimb]({{< relref "/posts/automating-eval-design-and-hillclimbing" >}})）。
- **触发和效果是两件事，要分开测。** skill-creator 用一组该触发和不该触发的请求测描述，用“有 Skill”和“没有 Skill”两组产物的对比测正文。Lance Martin 也把触发率单独当作指标，因为它直接由描述决定。我的理解是，没被选中就改描述，选中了却做得不好就改正文（两类测试的做法见 [skill-creator 拆解]({{< relref "/posts/anthropic-skill-creator-breakdown" >}})）。
- **硬性限制不能只写在说明里。** Anthropic 的 Applied AI 团队建议，流程和判断写进 Skill，校验、审批和按用户的权限由工具检查，不满足时返回模型读得懂的拒绝理由（[子 Agent 合并]({{< relref "/posts/folding-subagents-into-main-agent-loop" >}})）。Skill 也可以附带 hook，在会话期间限制能修改的目录。

## 分歧：步骤写多细，谁来改

| 来源 | 倾向 | 依据 |
| --- | --- | --- |
| Eric Provencher（OpenAI 开发者博客），2026-09 | 少写行程表式的步骤 | 模型理解模糊表述的能力变强，过细的指导可能拖累结果；没有给出评估数据 |
| Matt Pocock，2026-03 | 流程写严格，每次照着走 | 作者说代码质量大幅提高，没有量化对照 |
| Thariq Shihipar（Anthropic），2026-03 | 给足信息，不把步骤写死 | Skill 会反复用在不同情形，写得太具体会限制模型调整；来自内部使用经验 |
| Lance Martin（Anthropic），2026-09 | 缺什么补什么，用评估决定去留 | `claude-api` Skill 补上 8 个功能的说明后，从 66% 升到 74% |
| Warp，2026-08 | 让另一个 Skill 定期提出修改，由人审核合并 | 漏打标签的案例；没有给出改进前后的对照数据 |

我的理解是，要分开看步骤、事实和流程的先后。Provencher 和 Thariq 反对的是把每一步写死，模型本来就会做的步骤尤其不必写。Lance Martin 补的是模型不知道或记错的事实：那份 Skill 停在 77% 时，原因之一是 Claude 仍按训练时记住的旧 API 写代码，在开头加一张新旧写法对照表、并把两处警告前移后，才升到 80%。Pocock 要固定的是开发者自己的工作顺序，例如先把需求问清楚再拆任务，这属于个人或团队的约定，模型无从猜到。不过他的 `/tdd` 也规定了先测试后实现的步骤，这一点和前两人确实不同。所以判断一段内容该不该留，先问它写的是哪一种，再问现在的模型会不会自己做对。

同一份 Skill 可能被不同模型读取。Provencher 提醒，对 Sol 或 Luna 有用的指导，可能把 GPT-6 Astra 约束过度。仓库里共用的 Skill 要按实际使用的模型来定详细程度。

谁来改有三种做法：

- 人遇到反复出现的错误，就往 Skill 里补一条，Anthropic 内部主要这样积累 gotchas。
- 改进 Skill 定时收集 Issue 和 PR 里的意见，提出修改 PR，人合并后才生效（[Warp 的自改进 Agent]({{< relref "/posts/how-warp-builds-self-improving-agents-on-claude" >}})）。
- Agent 自己提出修改，按评估分数保留或回滚，也就是 hillclimb 的做法。它要先有一份可信的评估。

## 怎样写一份

1. 从一件重复做的事开始，先写清产物和怎样算完成。Matt Pocock 常用的五个 Skill 就按产物衔接，从需求追问、PRD、任务拆分一路到 TDD 和架构改进（[五个日常 Skills]({{< relref "/posts/five-agent-skills-i-use-every-day" >}})）。说不清步骤时，可以先演示一遍，让 Agent 根据录制起草，再检查有没有把这一次的数字和位置写成固定规则（[从演示到 Skill]({{< relref "/posts/from-demonstration-to-skill" >}})）。
2. 描述写两部分：做什么，哪些具体动作发生时用。范围过宽会干扰别的任务。
3. 正文写已知的坑、验收方法和参考资料的位置。每次都要重写的取数或校验逻辑，收进脚本。
4. 配几条该触发和不该触发的请求，再拿几个真实任务，对比有没有这份 Skill 的结果。没有差别，这份 Skill 可能只是增加成本。
5. 需要长期保存的数据放在 Skill 目录之外，升级时目录可能被清理（[Anthropic 内部怎样用 Skill]({{< relref "/posts/claude-code-how-we-use-skills" >}})）。

## 还没有答案

这些来源都没有公开“同一份 Skill，写详细和写简短各得多少分”的对照，步骤该写多细仍要自己测。也没有材料说明装到多少个 Skill 时触发会明显变差。

现有的分数也不能直接当作效果。我的理解是，[skill-creator]({{< relref "/posts/anthropic-skill-creator-breakdown" >}}) 和 [hillclimb]({{< relref "/posts/automating-eval-design-and-hillclimbing" >}}) 都用留出的样例挑选版本，这部分分数会偏乐观；`claude-api` Skill 最后升到 87.9%，其中一部分来自修正题目和评分器。要对外报告效果，得另留一组从未参与选择的任务，做法见[评估器校准]({{< relref "/concepts/evaluator-calibration" >}})。
