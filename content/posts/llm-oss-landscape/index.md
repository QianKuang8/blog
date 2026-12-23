---
date: '2026-06-05T21:28:00+08:00'
lastmod: '2026-12-23T11:31:30+08:00'
title: "蚂蚁开源 Agentic AI Landscape：用三层地图定位项目"
summary: "蚂蚁开源把 Agentic AI 项目分成三层：Agent Infra 管怎样组织模型做事，Model Infra 管训练和推理，Large Models 是模型本身。先判断缺的是哪一层，再从图里找候选；入选只说明有代表性，不是质量排名。"
tags: ["行业动向", "agent"]
categories: ["好文分享"]
learning_status: done
---

蚂蚁开源和 InclusionAI 维护着一份 [Agentic AI 开源项目地图](https://github.com/antgroup/llm-oss-landscape)，2026 年版分成三张图，每张对应一层。想找某类开源工具时，可以先来这里看有哪些候选。

本站只读了 2026 年 6 月保存的 README，没有逐个试用图里的项目。

**Agent Infra**：应用、框架、运行时和工具，管的是怎样把模型组织起来做事。

![Agent Infra Landscape 2026：按应用、框架、运行时、工具等类别排列的代表性开源项目图标。](agent-infra-landscape-2026.png)

*图 1：原图，来源：[Agentic AI Landscape](https://github.com/antgroup/llm-oss-landscape)。图片较大，可点击查看原图。*

**Model Infra**：数据、训练、推理服务和部署，管的是怎样把模型做出来、跑起来。

![Model Infra Landscape 2026：数据、训练、模型服务与部署等类别的代表性开源项目。](model-infra-landscape-2026.png)

*图 2：原图，来源同上。*

**Large Models**：模型本身，给上面两层提供能力。这张图按月份排列，紫底是开源模型，白底是闭源模型。

![Large Models Landscape 2026：各机构从 9 月到次年 4、5 月发布的代表性大模型，按月排列，紫底是开源，白底是闭源。](large-models-landscape-2026.jpg)

*图 3：原图，来源同上。*

README 说得很清楚：图里只放当前最有代表性的项目，不打算收全。所以没找到某个项目，可能只是没收录；找到了，也不代表它最适合你。

我的用法建议是三步：先说清自己缺什么，例如是缺一个管理 Agent 运行的工具，还是缺一个跑模型的推理引擎；再到对应的那张图里挑几个候选；最后去看各个项目的文档，并用自己的任务试一试。

想看更全的排名和项目数据，README 推荐去 [InclusionAI Insights](https://www.inclusion-ai.org/insight/)。仓库里还有一份持续维护的项目名单 `data/agentic-ai-projects.csv`，发现遗漏可以在 issue 里补充。

早两版的情况，见机器之心对 [2025 年 5 月版]({{< relref "/posts/llm-open-source-2-landscape" >}})和[同年 9 月 2.0 版]({{< relref "/posts/llm-open-source-development" >}})的报道解读。
