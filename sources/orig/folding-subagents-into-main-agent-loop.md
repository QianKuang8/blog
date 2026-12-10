---
title: 'Building agents: When to fold subagents into your main agent loop'
source_url: https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop
domain: claude.com
author: Diane Sarkis
published_at: '2026-10-22'
description: 对哪些子 Agent 适合并入主循环及如何迁移的工程建议。
retrieved_at: '2026-10-27T11:10:21+08:00'
extractor: defuddle
image_sources:
- title: "常见的五层结构与推荐的单 Agent 循环"
  path: "/images/folding-subagents-into-main-agent-loop/layers-vs-loop.png"
  source_url: "https://assets.claude.com/a7cb2cf08bfcef461166310c0c55f28b72c33b0d.gif"
  method: "局部截取：原文 GIF 动图的最后一帧，转存为 PNG"
  retrieved_at: "2026-12-10T17:35:53+08:00"
- title: "减少子 Agent 的三种方式"
  path: "/images/folding-subagents-into-main-agent-loop/three-ways-to-fold.png"
  source_url: "https://assets.claude.com/ed6bd97496ffdab88763806d9e14f1ec61ed9255.gif"
  method: "局部截取：原文 GIF 动图第 82 帧（共 89 帧），即合并完成后停留约 2 秒的完整状态，转存为 PNG；最后一帧已回到初始状态，不用"
  retrieved_at: "2026-12-10T17:35:54+08:00"
- title: "按问题类型拆分与按上下文拆分"
  path: "/images/folding-subagents-into-main-agent-loop/split-by-context.png"
  source_url: "https://assets.claude.com/cd4b9c4417d5ba31776e8aa79e204966c08c6a43.png"
  method: "原图文件，未改动"
  retrieved_at: "2026-12-10T17:35:59+08:00"
---
