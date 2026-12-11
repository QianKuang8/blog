---
title: "Adopting Arm at Scale: Bootstrapping Infrastructure"
source_url: "https://www.uber.com/kr/en/blog/adopting-arm-at-scale-bootstrapping-infrastructure/"
domain: "www.uber.com"
author: "Andreas Lykke, Jesper Borlum"
published_at: "2025-02-13"
description: "In February 2023, Uber embarked on a strategic journey: migrating from on-premise data centers to the cloud with Oracle® Cloud Infrastructure and Google Cloud Platform™. While the scale of such a migration was already daunting, Uber added another ambitious goal: integrating Arm-based computers into a fleet dominated by x86. Why? To reduce costs, improve price-performance, and secure hardware flexibility in an unpredictable supply chain environment."
retrieved_at: "2026-09-21T10:14:01+08:00"
extractor: "defuddle"
extraction_note: "正文 Figure 1–3 是托管在 blog.uber-cdn.com 的 SVG，地址保留在正文中；2026-12-11 复查时该域名已无法解析（云端代理与 WebFetch 均失败），三张原图未能取得。文章图 1 依据正文本文绘制，图 2 取自第二篇的 tb-static 原图。"
related_sources: ["uber-arm-migration-transition"]
image_sources:
  - title: "Figure 1: Goal state driven system for automating the adoption process"
    path: "/images/uber-arm-migration/goal-state-adoption.png"
    source_url: "https://tb-static.uber.com/prod/udam-assets/58e7c266-d69d-58db-a4a6-05dec83a832d.png"
    method: "原图文件，未改动；来自第二篇文章 Figure 1"
    retrieved_at: "2026-10-19T11:08:10+08:00"
  - title: "构建栈引导顺序与分布式构建流水线（本文绘制）"
    path: "/images/uber-arm-migration/build-stack-bootstrap.svg"
    source_url: "https://www.uber.com/kr/en/blog/adopting-arm-at-scale-bootstrapping-infrastructure/"
    method: "本文绘制：依据第一篇原文对构建栈依赖、Bazel 引导顺序和分布式构建流水线的文字说明整理；原文 Figure 2、3 的图片地址整理时无法访问，未参照原图"
    retrieved_at: "2026-12-11T11:46:15+08:00"
---
