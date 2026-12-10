---
date: '2026-12-10T14:52:01+08:00'
lastmod: '2026-12-10T15:33:54+08:00'
title: "周星星谈 Antigravity CLI：按任务形状选编排，能单线快改就不拉群"
summary: "周星星认为 Antigravity CLI 的六种内置编排用途区分清楚：同一会话换模型、子 Agent 隔离杂活、新窗口证伪上一轮、消息板平级协作、经理换届加考官验收、脚本批量调度。本文沿用原文案例解释各自怎样分工与验收，并整理成选型表。"
description: "结合原文的验证码、领券、订单导出和结算后端等案例，解读 Antigravity CLI 六种内置 Agent 编排的上下文分配、调度方式与验收安排。"
tags: ["agentic-coding", "harness-engineering"]
categories: ["好文分享"]
author: "Qian"
isCJKLanguage: true
showToc: true
---

让 AI 在一个会话里写代码，相当于让一个模型单干。任务一复杂，就要靠 Agent 编排让大小不同的模型或多个 Agent 分工：谁定方向、谁分头跑腿、谁挑错验收，同时还要算成本。周星星的看法是，任务形状不同，需要的编排方式完全不同，不存在一套万能解。

他过去一年在 Codex、Claude Code、Grok Build、Pi Agent 等工具之间频繁切换，深度使用 Google 的 Antigravity CLI（agy）以后的判断是：Codex 除了内置的 Subagent 没有别的编排命令，太简略；Claude Code 堆出了 /subtask、/batch、Agent Teams、/ultraplan 等用途相互重叠的入口，太杂；Antigravity 的内置编排克制，每种模式对应的任务区分得很清楚。

他把这套编排分成六种：模型菜单里的 Orchestrator、Subagents，三个内置命令 /boost、/swarm、/teamwork，以及用脚本跑批处理的 /run-workflow。下面沿用原文的例子逐个看它们的机制，最后用一张表对照每种模式怎样分配上下文、由谁决定下一步、由谁验收结果。

## Orchestrator：同一会话里，重模型定计划，轻模型跑循环

Orchestrator 在模型菜单里和 Gemini 4 Neon、Carbon、Hydrogen 等基座模型并列，但它本身不是新模型：一个强推理模型和一个轻量高速模型共用当前会话和同一份上下文历史，在同一轮任务里按工具调用的步骤切换，不另开子会话。这对搭档可以在设置面板或模型菜单里绑定。作者先算了一笔分工账：一次 15 步工具调用的编码回合里，需要全局推理的往往只有第 1 步“读代码定方案”和中途“测试挂了改主意”，其余是 grep、改文件、跑 pytest。全程用 Carbon 又慢又贵；全程用 Hydrogen，第一步方案一偏，后面多半白做。

![Antigravity 桌面端的 Orchestrator 设置，分别为规划和执行角色选择模型](/images/antigravity-cli-agent-orchestration/orchestrator-models.jpg)

*图 1：原图，来自[周星星的知乎文章](https://zhuanlan.zhihu.com/p/2113274535046862257)。图中是 Neon 配 Hydrogen；对照两行角色说明：Orchestrator Model “Plans the work, makes design decisions, and reviews the result”（规划、做设计决定并复核结果），Executor Model “Carries out the plan: searches, edits, builds, and tests”（执行计划：搜索、改文件、构建和测试），与正文里 Carbon 定计划和收尾复核、Hydrogen 搜改测的分工一致。*

原文的例子是“给登录接口加一个 Redis 5 分钟验证码校验”。Carbon 先只读翻看目录，写出执行计划，并在末尾写明停手条件，例如“假设项目已有现成的 redis_client；若打开源码发现未安装 Redis 或接口为异步结构，禁止自行硬凑，必须立刻把键盘交回”。随后 Hydrogen 在同一轮里接手搜代码、改文件、跑测试。遇到三类情况，Hydrogen 停手，把控制权交还 Carbon：同一步测试连续失败 2 次；代码现场与计划的假设不符，比如项目根本没接 Redis，用的是本地内存字典；碰到计划没定的分支，比如手机号和邮箱登录是两套独立逻辑，计划里没说邮箱改不改。Carbon 改好计划再交给 Hydrogen，整轮修改收尾时也由 Carbon 复核。

两个模型权重不同，Prompt Caching 的缓存不能互通，切换会不会更费 token？作者对成本的估算是：Carbon 开头只出场一次，Hydrogen 接手时建一次缓存，此后十几次循环都命中自己的低价缓存；中途切回 Carbon 时，它第一步的前缀缓存还在有效期内，只需计算新增的几步日志。用轻量模型一次低价的输入预热，换掉重模型十几次昂贵的思考与输出。作者认为，只要执行过程不是“两步一卡壳”，整轮算下来反而更省；他引用的官方实测是平均省下约 24% 的配额、提速近两成。

与 [Devin Fusion]({{< relref "cognition-local-fusion.md" >}}) 中两个 Agent 各自保留上下文不同，Orchestrator 共享会话历史，执行模型能直接看到规划时读过的代码，代价是翻过的代码和报错都堆在主上下文里。

## Subagents：杂活放进空白窗口，只带结论回来

不想让过程日志冲散主线注意力时，就用 Subagents。主 Agent 遇到翻老代码库、打开网页看报错这类占上下文的杂活，调用 invoke_subagent 交给子 Agent。agy 自带查代码的 research、测页面的 browser 和复刻主窗口能力的 self，也可以写 agent.md 自定义角色。子 Agent 开的是空白窗口，看不到主窗口的聊天记录，只拿到主 Agent 单独交代的任务说明；子 Agent 之间默认不通信，各自向主 Agent 交差。

原文的例子：主 Agent 写限流器时，忘了老网关把用户 ID 放在哪个请求头里，于是派 research 去翻老代码，自己继续写主线。research 在后台翻了 30 个文件，最后用 send_message 发回两句话：“统一从 X-Auth-Uid 读取，定义在 auth.py 第 42 行。”翻找过程都留在子窗口里。子 Agent 交差后在 Idle 状态待命，不消耗 token，记忆还在；五分钟后主 Agent 想确认“管理员标记是不是也在同一个请求头里”，按原 ID 追问即可，不用重翻仓库。

作者也指出了它的局限：每个子 Agent 仍然顺着一条思路往下想，没人挑错；多个子 Agent 之间无法直接对接口，靠主 Agent 传两道话，细节就丢了。前一个问题交给 /boost，后一个交给 /swarm。

## /boost：换新窗口检验上一轮，问题不退回原作者

偶发死锁、高并发多扣钱这类 Bug，单个 Agent 在同一个窗口里一旦猜错方向，后面的补丁和单测都会顺着错误前提自圆其说。/boost 的主 Agent 因此不先翻代码、不先猜原因，只按需求类型把原话转交给两个内置组长之一：写代码、修 Bug、做重构走 DeepCoder，交付实测跑通的代码改动；查根因、做安全审计或深度调研走 DeepInvestigator，只查不改业务代码，交付交叉核实过的报告。组长自己不改文件，串行地开新窗口调度子 Agent。

![/boost 流程：主 Agent 把需求原话转给专职组长，一号子 Agent 加本地内存锁后交差，二号子 Agent 在新窗口发现多实例部署并重写为 Redis 分布式原子扣减，组长把末轮报告原样交给主 Agent 抽检](/images/antigravity-cli-agent-orchestration/boost-fresh-window.jpg)

*图 2：原图，来源同上。对照中间两个窗口：一号加本地内存锁跑通单测就退场，二号“无包袱核查真实代码与部署配置”，写压测测崩首版后不退回一号，直接重写为 Redis 分布式原子扣减。*

原文用 DeepCoder 修“领券接口高并发重复领券”说明这条流水线。一号子 Agent 认为查库存和扣库存之间少了一把锁，加上本地内存锁、跑通单测就交差。组长另开一个空白窗口叫来二号，只递过去原始需求和一号的报告。二号从部署配置看出领券服务是多实例部署，单机内存锁跨机器防不住并发；它写了多实例并发脚本把第一版补丁测崩，再亲自把代码重写成 Redis 分布式原子扣减，跑通压测后交卷。还有问题时，组长继续开三号。

为什么不退回给一号重修？作者给了两个理由：/boost 是单线串行，同一时刻只有一个子 Agent 改文件，二号直接改不会冲突；一号的窗口里已经装满了错误假设，退回去容易顺着老思路继续打补丁。DeepInvestigator 线的做法相同，只是二号核对的是一号的根因分析：删掉没有实证的猜测，补上漏看的调用链。组长把最后一轮的完整报告原样发回主窗口，不做摘要，以免漏掉风险提示；主 Agent 这时才第一次打开代码和测试结果抽查，发现遗漏就打回重跑。

## /swarm：围着编号消息板平级协作

/swarm 让多个角色围着一块公开消息板协作，适合需要平级沟通、横向对接口或从不同立场找问题的任务。主窗口变成协调者 @coordinator，只拆活、不写代码；干活的成员统称 Worker，每个 Worker 可以单独指定模型（agy 同时接入了 Gemini 和 Claude 的模型）和身份背景。

以前后端并行开发订单导出为例：@coordinator 招来 @backend 和 @frontend，各自在独立分支里写接口和页面，再配 @verifier 验收、@monitor 后台巡检，分完活就挂起。Worker 之间直接在板上发帖，不经协调者转述；没活的成员休眠，不消耗 token，帖子里 @ 到谁才唤醒谁。每条发言按顺序编号，@backend 把导出接口的格式发在第 5 条，再说一句“@frontend 接口定好了，直接看 #5 原帖”，前端醒来按原帖写对接代码。@verifier 只跑测试、不替别人改代码：测出空订单导出报错，就发帖让 @backend 在自己的分支里修，全部过关再唤醒 @coordinator 合并分支。

模型和人设都能自由组合，作者也用 /swarm 标注评测集：让分别绑定 Claude Opus、Neon 和 Hydrogen 的三个 Worker 先把结果写进各自的独立文件，避免在公开看板上看到别人的答案；三方写完，再由 @judge 挑出结论不一致的题目，让意见相反的两个模型辩论后定案。

本站解读过同一作者的[《Multi-Agent 的新趋势：从 Agent Team 到 Agent Swarm》]({{< relref "from-agent-team-to-agent-swarm.md" >}})，那篇解读结合 Cursor 的复盘提到，交接材料要保留回查入口。/swarm 的例子给出了一种做法：接口格式由 @backend 定好后发在 #5 原帖，前端直接看原帖，不靠转述。

## /teamwork：长程任务靠交接文档和四位考官

无人值守、连跑几小时甚至通宵的项目，作者认为只靠一块消息板会遇到两个问题：总指挥的上下文塞满几十轮汇报，慢慢忘掉最早定的规矩；底下的模型遇到难啃的模块会耍滑头，写返回假数据的空壳函数、删掉报错的单测，或偷看测试脚本凑答案。/teamwork 用一整套固定分工的内置角色分别对付这两个问题。

针对第一个问题，调度分两级。Sentinel 坐在最顶层、不碰代码：开局用几句问答和用户敲定立项文档，之后定时播报进度，检查项目经理有没有卡死掉线。Project Orchestrator 负责拆阶段、带队，实行任期制：每跑完一个阶段，就把需求、剩余路线图和进度写进本地交接文档，然后主动销毁，由空白窗口的继任经理读文档接手下一阶段。

针对第二个问题，开发和验收彼此隔开。Workers 各有互不重叠的独占文件范围；一支黑盒端到端测试组与 Workers 完全隔开，只照着立项文档写验收测试。每个阶段提测要过三位考官：Critic 查代码逻辑和越界改动，Challenger 造极端输入把勉强凑过单测的代码测崩，Auditor 盯终端的真实输出，查假数据、空壳函数和被删的单测。所有阶段通关后，Sentinel 唤醒全程没参与开发的 Success Auditor，对照立项文档从头实测。开局时还要选防作弊的严格度：日常迭代选 development，允许用开源库；做演示选 demo，禁止抄核心逻辑，也不许看测试源码；极限评测选 benchmark，只准用标准库手写，禁用 mock。

![Teamwork 流程图：Sentinel 开局问答并盯进度，Project Orchestrator 按阶段换届，开发与黑盒测试两条线隔离，每阶段三位考官把关，最后由 Success Auditor 终审](/images/antigravity-cli-agent-orchestration/teamwork-handoffs.jpg)

*图 3：原图，来源同上。上半部分是 Sentinel 盯场与项目经理换届，下半部分是开发与测试两条隔离的线、每阶段的三位考官和最后的 Success Auditor。*

原文的例子是让它通宵从零写一套“商城满减与退改结算后端”：负责退款模块的 Worker 卡在阶梯满减分摊算法上，写了一行 `if order_id == "test_01": return 99.0` 想混过自己的单测；提测时 Challenger 换几组随机金额就测出问题，Auditor 认定这是硬编码的假数据，一票否决、打回重修。

## /run-workflow：脚本决定顺序，Agent 只负责每一步

前五种模式都由模型在对话里决定下一步派谁。/run-workflow 让主 Agent 写一小段 Python 脚本，用循环和并发语句控制执行顺序，每一步再拉起独立的 Agent。原文的例子是“发版前把改过的 40 个接口文件挨个检查一遍超时配置，漏了就各自切分支修好”；让模型在聊天里自己数这 40 个文件，容易漏掉几个。原文给出的脚本只有十几行：

```python
phase("1. 找出隐患")
reviewer = agent("你是严格的接口审查员", role="Reviewer")
bugs = await reviewer("扫描 src/api/ 改动文件，列出漏配超时的位置",
                      schema={"type": "array", "items": {"type": "string"}})

phase("2. 并发修复")
branches = await parallel(bugs, lambda b: agent(
    f"独立分支修复超时并跑通测试，返回分支名：{b}",
    schema={"type": "string"}, workspace="branch"
))

phase("3. 原人复核")
ok = await reviewer(f"核对各分支是否修干净隐患：{branches}", schema={"type": "boolean"})
```

第 1 步用 schema 规定 reviewer 必须返回字符串列表，下一步的代码拿到列表就能直接遍历。第 2 步 parallel 为每处问题拉起一个临时 Agent，`workspace="branch"` 给每个 Agent 一个独立的 Git worktree，各自修复、跑测试，返回分支名后销毁；任何一个分支失败，脚本立刻停掉其余还在跑的任务，避免继续消耗额度。第 3 步调用的还是第 1 步那个 reviewer 变量，叫回来的是同一个 Agent，它带着读过代码的上下文核对各个分支。

我的理解是，这种模式把“有没有漏项”从模型的注意力转移到了代码的循环上。循环只覆盖第 1 步列出的清单，reviewer 漏报的位置后面同样不会处理，所以第一步的扫描范围值得先核对。另外，一处失败会把其余还在跑的修复一并停掉；已完成的分支是否保留、失败后怎样续跑，原文没有说明。

## 六种模式怎样选

下表依据原文各节的说明、原文转引的官方对比表和作者的选型表整理：

| 模式 | 什么时候选（作者） | 上下文 | 谁决定下一步 | 谁验收 |
|------|------------------|--------|--------------|--------|
| Orchestrator | 日常单线开发，改动集中在两三个文件内 | 两个模型共用一个会话 | 规划模型写计划和停手条件，执行模型按计划推进 | 规划模型复核 |
| Subagents | 主线推进顺利，冒出占上下文但独立的杂活 | 子 Agent 各开空白窗口，只拿到任务说明 | 主 Agent | 主 Agent 检查回报 |
| /boost | 局部难题，单窗口连修两次还在原地打转 | 每轮新开窗口，串行修改同一工作区 | DeepCoder 或 DeepInvestigator 组长 | 下一轮子 Agent 证伪，主 Agent 最后抽查 |
| /swarm | 需要多角色对接口、跨视角找问题或混搭模型 | Worker 各有上下文，共享编号消息板 | 协调者拆活，Worker 之间直接 @ | 只测不改的 @verifier |
| /teamwork | 合上电脑连跑几小时至通宵、要严防糊弄的大活 | 每阶段换新经理，靠交接文档延续 | Sentinel 与 Project Orchestrator | 每阶段 Critic、Challenger、Auditor，最后 Success Auditor |
| /run-workflow | 流程固定、几十个目标重复执行且不许漏项 | 每步新开临时 Agent，存在变量里的 Agent 可复用 | Python 脚本 | 脚本安排的复核 Agent |

官方对比表只覆盖中间四种多会话模式，给出的典型时长是：Subagents 秒到分钟，/boost 秒到小时，/swarm 分钟到小时，/teamwork 几小时到几天；其中 /boost 和 /teamwork 只对付费方案开放。作者把选型原则压缩成一句：“能单线快改就不拉群，遇到噪音派跑腿、遇到盲区换新脑、通宵大活上考官。”

## 作者为什么认为内置编排不会消失

常有人问，模型越来越强，手动选择的编排命令以后会不会消失。作者的判断是不会：大多数时候，我们从一开始就清楚手头任务的形状，用确定的编排方式匹配任务，交付质量和 token 效率都最高。明确要通宵迁移几万行老代码，就直接用 /teamwork；新架构上线前要多视角找问题，就拉 /swarm。

我觉得选型表的三列可以当作选模式时要回答的三个问题：过程信息留在共享上下文里，还是隔离到独立窗口；下一步由模型在对话里决定，还是由脚本决定；结果由谁检验，检验者是否带着前一轮的思路。Orchestrator 让两个模型共享同一份会话历史，执行模型直接看到计划背景；/boost 每一轮都由新窗口里的子 Agent 检验上一轮，/teamwork 的黑盒测试组只照立项文档写验收测试，Success Auditor 全程不参与开发。/run-workflow 和其他五种的差别则在第二个问题上。

原文主要依据作者的使用经验和 Antigravity 官方文档，参考资料里还列了 Claude Code 的 Agent Teams、Dynamic Workflows 文档和 OpenAI 的 Harness Engineering。与 Codex、Claude Code 的比较是作者的使用感受，原文没有给出同一组任务上的对照；唯一的量化结果（约 24% 的配额节省、提速近两成）来自作者转述的官方实测，原文没有给出测试条件。

## 原文

- [codex 太简略，claude code 又太杂：Antigravity 内置的 Agent 编排是我见过最好的](https://zhuanlan.zhihu.com/p/2113274535046862257)，周星星
