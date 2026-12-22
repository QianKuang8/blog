---
date: '2026-06-05T21:30:00+08:00'
lastmod: '2026-12-22T14:40:13+08:00'
title: "Claude Code 团队谈 Skills：任务分类、触发描述与分发"
summary: "Anthropic 内部有几百个 Skill 在用。Thariq Shihipar 的经验：一份 Skill 只归一类工作，description 写何时触发，重点积累 Claude 犯过的错；验证类 Skill 值得一名工程师花一周打磨。"
tags: ["skills", "agentic-coding"]
categories: ["好文分享"]
learning_status: done
---

Claude Code 团队的 Thariq Shihipar 在 2026 年 3 月写了 [How We Use Skills](https://x.com/trq212/status/2033949937936085378)，总结 Anthropic 内部的使用经验。当时有几百个 Skill 在用，多数起步时只有几行说明和一条 gotcha（容易踩的坑），后来有人不断往里补，才变得好用。

作者把这篇叫作“一袋有用的技巧”，没有给出效果数据。怎样综合其他来源的看法，见概念页 [Skill：怎样写，怎样触发]({{< relref "/concepts/skill-design" >}})。

## 九类 Skill，验证类值得专门花时间

团队把全部 Skill 列出来以后，发现它们集中在九类。好用的 Skill 能清楚归入其中一类，让人困惑的往往横跨几类。

![九类 Skill：库与 API 参考、产品验证、数据与分析、业务自动化、脚手架与模板、代码质量与审查、CI/CD 与部署、故障运行手册、基础设施运维，每类附示例名称。](skill-categories.jpg)

*图 1：原图，来源：[How We Use Skills](https://x.com/trq212/status/2033949937936085378)。每格下方的等宽小字是该类 Skill 的示例名称，可以拿来对照自己的团队缺哪一类。*

几个例子能看出一份 Skill 该写到多具体：

| Skill | 做什么 |
| --- | --- |
| `checkout-verifier` | 用 Stripe 测试卡走完支付界面，再确认发票进入了正确状态 |
| `funnel-query` | 写明查“注册→激活→付费”要连接哪些事件，以及哪张表里的 `user_id` 才是准的 |
| `standup-post` | 汇总工单、GitHub 动态和之前的 Slack 消息，只写相对上次的变化 |
| `babysit-pr` | 盯住一个 PR：重试不稳定的 CI，解决合并冲突，打开自动合并 |
| `<resource>-orphans` | 找出无主的 pod 和存储卷，发到 Slack，等一段时间，用户确认后才清理 |

作者特别看重产品验证类，说它对保证 Claude 的输出正确非常有用，有时值得让一名工程师花一周专门做好。具体办法有两种：让 Claude 录下操作视频，人能看到它到底测了什么；或者在每一步用脚本断言状态。`checkout-verifier` 查的是发票状态，按钮点成功了还不算通过。

## 写 Claude 不知道的，记下它犯过的错

Claude 本来就懂很多编程知识，也有自己的默认偏好。知识类 Skill 应该写能让它偏离默认做法的内容。`frontend-design` 就是这样来的：一名工程师和客户反复试，专门避开 Inter 字体、紫色渐变这类 Claude 常用的套路。

作者说，任何 Skill 里信息量最高的都是 gotchas 一节，内容来自 Claude 使用这份 Skill 时反复出现的错误。例如一份账单库 Skill，第 1 天只有简介，三个月后攒下四条：按比例计费的金额向下取整，不按四舍五入；测试模式会跳过 `invoice.finalized` hook；幂等键 24 小时过期，没有 7 天那么长；退款要用 charge ID，不能用 invoice ID。

![Gotchas 逐步积累：同一个 Billing Lib Skill 第 1 天只有简介，第 2 周加入第一条 gotcha，第 3 个月积累了四条具体陷阱。](gotchas-growth.jpg)

*图 2：原图，来源同上。原图注是“每次 Claude 犯错就加一行”，每条都是具体的业务细节。*

另一条建议是不要把步骤写死。Claude 会尽量照着指令做，而 Skill 会反复用在不同情形里，写得太具体，遇到没预料到的情况就调整不过来。给足信息，留出变通的余地。

## description 写给模型看

会话开始时，Claude Code 会列出所有可用 Skill 的名称和描述，Claude 扫一遍这份清单，判断有没有适合当前请求的。所以 description 要写什么时候触发，不要写成功能摘要。

触发以后，`SKILL.md` 再告诉 Claude 文件夹里还有哪些文件：详细的函数签名放 `references/api.md`，输出模板放 `assets/`，需要时才读。

![渐进披露示例：queue-debugging 目录中的 SKILL.md 作为入口，用症状表指向 stuck-jobs.md 等文件，具体排查步骤放在这些文件里。](progressive-disclosure.jpg)

*图 3：原图，来源同上。`SKILL.md` 只有约 30 行，按症状分派；命中某个症状时，才读取旁边的详细步骤。*

重复的代码也放进文件夹。比如给数据分析 Skill 配一组取数函数，用户问“周二发生了什么”，Claude 只要写脚本把这些函数组合起来，不必每次重写取数代码。

## 配置、历史和临时限制

- **配置**：发日报要知道发到哪个 Slack 频道。把它存进 `config.json`，文件里没有就先问用户。
- **历史**：`standup-post` 把每次发的内容写进 `standups.log`，下次运行先读一遍，才知道和昨天相比变了什么。升级 Skill 时目录可能被清空，这类数据要放到稳定的位置；当时 Claude Code 为插件提供了 `${CLAUDE_PLUGIN_DATA}` 目录。
- **临时限制**：Skill 可以附带 hook，只在被调用后的这次会话里生效。`/careful` 拦下 `rm -rf`、`DROP TABLE`、强制推送和 `kubectl delete`，只在要动生产环境时打开，一直开着会让人受不了。`/freeze` 禁止修改指定目录以外的文件，适合调试时只想加日志、又怕 Claude 顺手改别处的情况。

## 分发：先试用，再进市场

小团队、仓库不多时，把 Skill 提交到 `.claude/skills` 就够了。但每提交一个，模型的上下文就多一点。规模大了以后改用内部插件市场，由各团队自己决定装哪些。

Anthropic 没有专门的团队负责筛选。写 Skill 的人先把它放进 GitHub 的沙盒目录，在 Slack 里请人试用；有人用起来以后，再提 PR 移进市场。原文提醒，质量差或重复的 Skill 很容易冒出来，发布前要有一道筛选。

Skill 之间可以按名字互相引用，但当时没有依赖管理，对方没装就调用不到。团队还用一个 PreToolUse hook 记录每次调用，找出受欢迎的 Skill，以及触发次数低于预期的 Skill。我的理解是，这份记录只反映有没有被用到；用了以后结果有没有变好，要另外比较，做法见[拆解 skill-creator]({{< relref "/posts/anthropic-skill-creator-breakdown" >}})。
