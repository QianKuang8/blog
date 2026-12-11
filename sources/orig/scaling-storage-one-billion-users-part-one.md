---
title: Rapidly scaling online storage to serve over 1 billion ChatGPT users
source_url: https://openai.com/index/scaling-storage-one-billion-users-part-one/
domain: openai.com
author: "Jon Lee, Chaomin Yu, Ben Ries"
published_at: "2026-09-11"
description: How we adapted our application storage platform, Habitat, in Python to
  manage unprecedented growth.
retrieved_at: '2026-09-21T16:37:17+08:00'
extractor: browser DOM; user-authorized fallback after defuddle HTTP 403
extraction_note: "原页面有 6 个互动动画图表（Figure 01、02、03、04A、04B、05），没有图片文件。2026-12-11 复查时用普通请求取得页面 HTML，把各图的标题、说明文字和示例数字补进归档正文相应位置；无头浏览器打开原页面遇到 Cloudflare 验证页，未截图。文章图 1–3 依据 Figure 02、04A/04B 和 05 的文字与数字重绘。"
image_sources:
  - title: "Figure 02 · Simplified Habitat request flow（重绘）"
    path: "/images/scaling-storage-one-billion-users-part-one/request-flow.svg"
    source_url: "https://openai.com/index/scaling-storage-one-billion-users-part-one/"
    method: "重绘：依据原页面互动图表 Figure 02 的节点和请求方向，去掉动画"
    retrieved_at: "2026-12-11T16:34:20+08:00"
  - title: "Figure 04A/04B · Client-side connection pooling: LIFO vs FIFO（重绘）"
    path: "/images/scaling-storage-one-billion-users-part-one/lifo-fifo.svg"
    source_url: "https://openai.com/index/scaling-storage-one-billion-users-part-one/"
    method: "重绘：依据原页面互动图表 Figure 04A 与 04B 的图表说明，两段动画合成一张对照"
    retrieved_at: "2026-12-11T16:34:20+08:00"
  - title: "Figure 05 · Connection fan-in（重绘）"
    path: "/images/scaling-storage-one-billion-users-part-one/connection-fan-in.svg"
    source_url: "https://openai.com/index/scaling-storage-one-billion-users-part-one/"
    method: "重绘：依据原页面互动图表 Figure 05 的示例数字（18、6、1 条连接），只画稳定后的状态"
    retrieved_at: "2026-12-11T16:34:20+08:00"
---
