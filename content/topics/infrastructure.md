---
title: "基础设施与扩展阅读路径"
description: "从算力交付、模型结构到推理服务排障，再到存储、代码仓库与硬件架构迁移，串起 Qian's Blog 中关于基础设施的文章。"
summary: "负载的形状变了以后，系统怎样跟上：先看资源花在哪里，再看推理服务怎样排障和优化，最后看平台怎样承接新负载，以及迁移怎样分阶段完成。"
lastmod: "2026-12-22T14:41:25+08:00"
---

Agent 让推理服务和工程平台的负载换了形状。Z.ai 报告，Coding Agent 请求的平均输入超过 7 万 token。OpenAI 的单体仓库在 Codex 普及以后，推送、合并和获取都大幅增加，原有的 Git 后端可靠性一度跌到 90% 以下。这条路径适合要为这类负载做推理服务或平台改造的读者：{{< reading_path_count >}} 篇文章先看资源花在哪里，再看推理服务怎样排障与优化，最后看存储、代码仓库和硬件架构怎样迁移。

## 先看结论

- 结构图看得出资源省在哪里，看不出服务有多快。MoE 减少的是激活计算，没被选中的专家仍然占着权重；速度要在同样的硬件、输入长度和并发下测（[LLM 架构对比]({{< relref "/posts/big-llm-architecture-comparison" >}})）。
- 只在负载下出现的故障，重放请求内容不够，还要还原时序并加大负载（[GLM-5 推理故障]({{< relref "/posts/scaling-pain-coding-agent-serving" >}})）。
- 扩展能力常靠收窄承诺换来：Pando 放弃仓库级的一致快照，Habitat 限制在线查询的能力（[OpenAI Pando]({{< relref "/posts/scaling-git-at-openai" >}})、[OpenAI Habitat]({{< relref "/posts/scaling-storage-one-billion-users-part-one" >}})）。
- 前缀能不能复用，对长输入负载的成本和延迟影响很大，见概念页 [Prompt Caching]({{< relref "/concepts/prompt-caching" >}})。

{{% reading_path %}}

## 几篇相近的文章怎样区分

路径里有两组文章出自同一家公司：

| 文章 | 原文 | 回答的问题 |
| --- | --- | --- |
| [Z.ai 排查 GLM-5 推理故障]({{< relref "/posts/scaling-pain-coding-agent-serving" >}}) | Z.ai，2026-04 | 线上服务偶发乱码和重复时，怎样复现、检测，并定位到具体的缓存竞态 |
| [Z.ai 的 Infra Agent]({{< relref "/posts/glm-built-its-inference-infrastructure" >}}) | Z.ai，2026-09 | 让 Agent 参与搭建和优化推理系统时，需要什么样的反馈，它才知道下一步查什么 |
| [OpenAI Habitat]({{< relref "/posts/scaling-storage-one-billion-users-part-one" >}}) | Jon Lee 等（OpenAI），2026-09 | 存储客户端库改成 Python 服务以后，尾延迟和连接压力出在哪里 |
| [OpenAI Pando]({{< relref "/posts/scaling-git-at-openai" >}}) | Aaron Friel 等（OpenAI），2026-11 | Codex 带来大量并发推送后，Git 后端放弃了什么保证，换来了什么 |

两篇 Z.ai 文章都处理 GLM 的推理服务，区别在谁来查：前者是团队排查线上服务的偶发故障，后者让 Agent 在可验证的反馈下参与搭建和优化。两篇 OpenAI 文章讲的是两个不同的系统。

## 连着读能看出什么

**一处变快，瓶颈就移到别处。** Stanford Week 5 的嘉宾讲算力交付时提到这一点，Habitat 是具体例子：下游响应很快，请求却在等事件循环，于是增加进程；进程多了，aiohttp 默认的 LIFO 连接复用又把流量推向最慢的进程；改成 FIFO 以后，大量进程的连接还可能压垮下游，要靠 Envoy 汇聚。

**好的反馈要能定位、便宜、可验证。** GLM-5 的排障靠推测解码的两个指标当线索；Infra Agent 一篇把同样的要求提给 Agent，用参考实现、时间线和对照实验检查每个假设。作者报告不到两周、吞吐约 3 倍，但没有分开模型、反馈环境和工程师各自的贡献。

**迁移都是渐进切换，并留好退路。** Pando 先作为旧系统前面的代理运行，两边保持同步，流量逐步切过去；Uber 按服务重要性、环境和可用区分阶段推广，告警或 SLA 下降时自动回退。

读完这条路径，应该能回答三个问题：一项新负载会先在哪种资源上碰到上限；生产故障只在负载下出现时，要保留哪些运行条件才能复现；改造或迁移平台时，放弃了什么保证，用什么指标判断改动有效、什么时候回退。

## 继续探索

- [Stanford MS&E 435 课程笔记目录]({{< relref "/topics/stanford-mse435" >}})：继续看能源、推理成本与企业落地。
- [Context Engineering 阅读路径]({{< relref "/topics/context-engineering" >}})：继续看缓存前缀、命中率与 token 成本。
- [行业观察阅读路径]({{< relref "/topics/industry" >}})：继续看模型能力怎样变成产品、团队与生态的变化。
