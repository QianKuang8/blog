## 失败记录

> 2026-10-10 起，下文提到的 `sources/orig/<slug>.md` 全文已迁到私有仓库 `blog-sources`（本地路径 `sources/archive/orig/<slug>.md`），公开仓库只保留元信息。

### [2026-12-10] Antigravity CLI Agent 编排

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://zhuanlan.zhihu.com/p/2113274535046862257 | 知乎原页返回 HTTP 403 | 用户上传的知乎 Markdown 剪藏，包含原文链接、署名、六种模式的正文、参考资料和 14 张正文图的地址；只显示编辑日期 | 已解决，全文归档至私有仓库 `blog-sources` 的 `orig/antigravity-cli-agent-orchestration.md`，首发日期未确认 |

### [2026-11-03] DeepSeek Super-agent 设计探索

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://mp.weixin.qq.com/s/zoS7GlReWPhfCjENGxXCdg | 页面读取工具无法打开原页，curl 返回 HTTP 403 | defuddle 成功提取 UIED 同文转载 `https://www.uied.cn/posts/922127`，其文章来源精确指向该微信链接；已核对第 1–9 节、实验、结语、作者致谢及 14 张正文图，保留图片地址。原站不可访问，未逐段比对；发布日期由 IT之家与上海证券报当日报道交叉确认 | 已解决，全文归档至私有仓库 `blog-sources` 的 `orig/deepseek-super-agent.md` |

### [2026-10-29] Manus AI Native 组织文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://mp.weixin.qq.com/s/I_hNNAf7LFBf5nJ0rEJHig | `scripts/new_post.py` 调用 defuddle 返回 `Proxy CONNECT failed: 403` | 智源社区的 Founder Park 授权转载 `https://hub.baai.ac.cn/view/59129`；小互和 ReelOS 的原文链接均指向该微信 URL。已核对转载正文从开头到结尾及主要章节；原站不可访问，无法逐段比对，图和视频仅保留转载页面的可提取占位信息 | 已解决，使用转载补档 |

### [2026-10-28] Agent Team / Agent Swarm 文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://zhuanlan.zhihu.com/p/2069524382196691517 | 原页返回 403；`npx --yes defuddle parse <URL> --json --md` 同样返回 `Failed to fetch: 403` | 经用户授权查找转载，defuddle 成功抓取青稞社区同文转载 `https://qingkeai.online/blog/%20Multi-Agent-form-Agent-to-Swarm`，页面署名周星星并标注同一知乎 URL；已核对前言、四章正文和总结，归档至私有仓库 `blog-sources` 的 `orig/from-agent-team-to-agent-swarm.md` | 已解决，使用转载补档；未推定知乎首发日期 |

### [2026-10-15] Self-evolving / Self-improving / RSI 自进化文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://zhuanlan.zhihu.com/p/2065227313973825752 | `npx --yes defuddle parse <URL> --md` 返回 `Failed to fetch: 403`，未生成可用全文归档 | 经用户指定，defuddle 成功抓取青稞社区同文转载 `https://www.qingkeai.online/blog/Self-evolving`，与用户提供的知乎 Markdown 核对并补齐一张分类图和参考资料；归档至私有仓库 `blog-sources` 的 `orig/self-evolving-agents-rsi.md` | 已解决，原文已补档 |

### [2026-09-28] Meta Muse Agent 安全文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://research.meta.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse | defuddle 首次请求超时；延长超时后仍返回 `fetch failed` | 经用户授权使用浏览器核对全文；网络恢复后 defuddle 重试成功，归档至 `sources/orig/meta-muse-agent-security.md`，补入提取器遗漏的原架构图链接 | 已解决，原文已补档 |

### [2026-09-21] OpenAI Habitat 存储扩展文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://openai.com/index/scaling-storage-one-billion-users-part-one/ | `npx --yes defuddle parse <URL> --md` 返回 `403 Forbidden`；对浏览器 HTML 的提取又遗漏末尾章节 | 经用户授权，从浏览器完整 DOM 正文补档至 `sources/orig/scaling-storage-one-billion-users-part-one.md`，已核对全部正文章节 | 已解决，原文已补档 |

### [2026-09-20] GLM 推理基础设施文章

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://z.ai/blog/glm-built-its-inference-infrastructure | defuddle 无法提取正文（No content could be extracted）；使用 `npx --yes defuddle parse <URL> --md` 执行 | 用户授权改用浏览器，从渲染后的原文正文补档至 `sources/orig/glm-built-its-inference-infrastructure.md` | 已解决，原文已补档 |

### [2026-08-31] Inbox 清理批次

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://tech.meituan.com/2026/05/07/agent-ai-coding.html | 页面 404（美团技术博客返回迷路页面） | 正确 URL：`https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html` | ✅ 已用正确 URL 补档发布 |

### [2026-06-05] Inbox 全量处理批次

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://zhuanlan.zhihu.com/p/1953085369328337945 | defuddle 拉取失败（403 Forbidden） | 本地 Markdown：`sources/orig/why-context-engineering-needed.md` | ✅ 已用本地补档发布 |
| https://artificialanalysis.ai/ | defuddle fetch failed，未生成可用原文归档 | 非博客网站 | 不发布 |
| https://z.ai/blog/scaling-pain | defuddle 无法提取正文（No content could be extracted） | 本地 Markdown：`sources/orig/scaling-pain-coding-agent-serving.md` | ✅ 已用本地补档发布 |
| LLM Open Source Landscape and Trends | inbox 只有标题、缺少 URL，无法生成原文归档 | 非独立文章，疑似标题或 tag | 不发布 |

### [2026-04-09] Agentic Coding / Agent Engineering 批次

| URL | 失败原因 | Notebook ID | 状态 |
|-----|---------|-------------|------|
| https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ | defuddle 拉取失败（403）；2026-04-10 重试原 URL 和 `zh-Hans-CN` URL 仍为 403 | - | ✅ 已用本地 Clippings 手动补档 |
| https://openai.com/index/harness-engineering/ | defuddle 拉取失败（403）；2026-04-10 重试原 URL 和 `zh-Hans-CN` URL 仍为 403 | - | ✅ 已用本地 Clippings 手动补档 |
| https://blog.langchain.com/improving-deep-agents-with-harness-engineering/ | 初次抓取为站点错误页；2026-04-10 重试成功 | - | ✅ 已恢复原文归档 |

### [2026-04-09] Orig 补档批次

| URL | 失败原因 | Notebook ID | 状态 |
|-----|---------|-------------|------|
| https://blog.zihanjian.com/article/2b69db82-fa86-80f4-abc2-f6a70258f7ad | defuddle 无法提取正文（No content could be extracted） | - | ✅ 已用本地 Clippings 手动补档 |
| https://zhuanlan.zhihu.com/p/1983512173549483912 | defuddle 拉取失败（403） | - | ✅ 已用本地 Clippings 手动补档 |
| https://openai.com/zh-Hans-CN/index/unrolling-the-codex-agent-loop/ | defuddle 拉取失败（403） | - | ✅ 已用本地 Clippings 手动补档 |

### [2026-04-06] Agent 批次 — 全部完成 ✅

| URL | 原始失败原因 | 最终状态 |
|-----|-------------|---------|
| https://zhuanlan.zhihu.com/p/1983512173549483912 | 知乎反爬 | ✅ 用本地 Obsidian md 文件添加到 nlm，已发布 |
| https://blog.zihanjian.com/article/2b69db82-fa86-80f4-abc2-f6a70258f7ad | 429 | ✅ 重试成功，已发布 |
| https://blog.langchain.com/agent-engineering-a-new-discipline/ | 429 | ✅ 重试成功，已发布 |
| https://manus.im/zh-cn/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus | 429 | ✅ 重试成功，已发布 |
| https://openai.com/zh-Hans-CN/index/unrolling-the-codex-agent-loop/ | 429 | ✅ 重试成功，已发布 |
| https://claude.com/blog/introduction-to-agentic-coding | 429 | ✅ 重试成功，已发布 |
