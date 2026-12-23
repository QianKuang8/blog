---
date: '2026-06-05T21:28:00+08:00'
lastmod: '2026-12-23T11:31:30+08:00'
title: "蚂蚁开源大模型生态全景图 2.0：先看筛选口径，再看项目变化"
summary: "蚂蚁开源的全景图 2.0 收录 114 个项目，比上一版新增 39 个、移出 60 个。两版的起点和热度门槛都变了，移出不一定代表项目被淘汰，应该先看筛选方法，再按 Agent、Infra、Data 三层找项目。"
tags: ["行业动向", "agent"]
categories: ["好文分享"]
learning_status: done
---

2025 年 9 月，蚂蚁集团开源团队发布大模型开源生态全景图 2.0。机器之心的[报道](https://mp.weixin.qq.com/s/D58GfDHogMS43Dl75fostw)给出一组醒目的数字：114 个项目里有 39 个是新面孔，上一版的 60 个消失了，包括 NextChat、OpenManus、GPT4All，还有 TensorFlow。

看到这组数字，先别急着下结论，因为选项目的方法也换了。

## 两版的选法不一样

| | 1.0（2025 年 5 月） | 2.0（2025 年 9 月） |
| --- | --- | --- |
| 从哪里找 | 从 PyTorch、vLLM、LangChain 等已知项目往外延伸 | 直接拉取 GitHub 全域的 OpenRank 排名，再筛出大模型相关项目 |
| 门槛 | OpenRank 月均值不低于 10 | 当月 OpenRank 大于 50 |
| 收录 | 135 个 | 114 个 |

OpenRank 是华东师范大学 X-lab 的开源影响力指标。新办法更容易发现突然火起来的项目，但门槛也高了很多。报道说，NextChat 等几个项目是因为更新慢、社区不够活跃，被后来者超过了。它也提醒，谁能进图，很大程度上取决于选法。我的理解是，移出的项目里有一部分可能只是没过新门槛；某个项目还能不能用，要去看它自己的更新记录。

![大模型开源开发生态全景图：分为 AI Agent、AI Infra、AI Data 三个板块，每个板块内按类别排列代表性开源项目。](landscape-2-0-overview.png)

*图 1：原图，来源：[机器之心报道](https://mp.weixin.qq.com/s/D58GfDHogMS43Dl75fostw)。上方是 AI Agent，左下是 AI Infra，右下是 AI Data，可点击放大。*

## 三层里发生了什么

**AI Agent 变化最大。** AI 编程工具仍在快速上升，Gemini CLI、Codex CLI 和 OpenCode 都是新面孔。跌得最多的项目里，有四个是 Agent 框架：Eliza、LangChain、LlamaIndex 和 AutoGen。报道的解释是，这些项目的投入在收缩，大家的注意力也转向了记忆、工具调用等更具体的部分。聊天应用在年初达到顶峰，5 月之后逐渐降温，不过报道认为这不算衰退。

**AI Infra 里推理服务和运维最热。** vLLM、SGLang 仍是云端推理的主流，ollama 让模型跑在个人电脑上。Langfuse、Promptfoo 等项目负责监控、评测提示词，是 2025 年增长最快的方向之一。模型训练项目的热度则跌破了年初水平。

**AI Data 最平静。** 多数项目诞生于 2014 至 2020 年。报道推测，一是技术已经成熟，二是它们主要给企业用，个人开发者感受不到，所以社区热度难以持久。

## 年轻，而且不一定算开源

连同已经移出的项目，整个生态的年龄中位数只有 30 个月，62% 诞生于 2022 年 10 月之后。

不少项目不再用 MIT、Apache 2.0 这类传统许可证，而是加上自己的限制。报道当时举的例子是：Dify 用带限制的许可证，n8n 强调防止大厂白用，Cherry Studio 商用需要另外授权。这是 2025 年 9 月的说法，条款可能已经变了。Cursor 和 Claude Code 甚至没有公开代码，只在 GitHub 上收集反馈，同样很热。我的理解是，要在公司里用，star 再多也得先读一遍许可证。

报道还提醒，Gemini CLI、Codex CLI 这类开源工具背后，是大厂想用工具把开发者留在自家闭源模型的生态里。

想看上一版的涨跌数据，见[2025 年 5 月版解读]({{< relref "/posts/llm-open-source-2-landscape" >}})；2026 年的新版见 [Agentic AI Landscape]({{< relref "/posts/llm-oss-landscape" >}})。
