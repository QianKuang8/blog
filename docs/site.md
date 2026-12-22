# 站点与内容结构

本文件说明内容怎样组织、页面怎样生成、检查做什么。硬性规则见 [AGENTS.md](../AGENTS.md)，写法见 [writing-style.md](writing-style.md)，操作步骤见 `.agents/skills/`。

博客定位为知识管理：主要为自己回查，也方便读者按问题阅读。

## 文件结构

```
content/
├── posts/<slug>/           # 一篇文章一个文件夹
│   ├── index.md            # 正文
│   ├── source.md           # 主来源记录（解读和视频笔记必有，原创文章没有）
│   ├── source-<name>.md    # 其余来源记录
│   └── *.svg / *.png …     # 正文用到的图，没有别的文件
├── concepts/<slug>.md      # 概念页
├── topics/<slug>.md        # 专题页
├── categories/、tags/      # 显示名、说明和旧地址的 aliases
└── sources.md、learning/ …  # 来源页、学习清单、归档、搜索
data/                       # categories、tag_groups、publishers、reading_paths（均为 .json）
layouts/、assets/            # 模板、样式和脚本
sources/archive/orig/       # 私有仓库 blog-sources 的克隆（git 忽略），外部文章全文
static/pdfs/                # 子模块：公开仓库 blog-pdfs
scripts/、tests/            # 工具、检查和测试
docs/                       # 本文件、写作标准、决策记录、抓取失败记录、常读来源
.agents/skills/             # 各类内容的操作步骤；.claude/skills 链接到这里
inbox.md                    # 待处理文章队列（标题 + 链接），处理完移除
```

slug 在文章、私有归档和 PDF 之间保持一致。`source*.md` 只供模板和检查读取，不会发布。

## 五种入口各回答什么

| 入口 | 回答的问题 | 数据来自 |
|------|------------|----------|
| 概念 `/concepts/` | 关于这件事，目前知道什么 | `content/concepts/`，手写并持续更新 |
| 专题 `/topics/` | 按什么顺序读 | `data/reading_paths.json` |
| 标签 `/tags/` | 这篇在谈什么 | 文章的 `tags` |
| 来源 `/sources/` | 原文是谁发布、谁写的 | 各文章的 `source.md` 和 `data/publishers.json` |
| 栏目 `/posts/` 顶部 | 这是哪类文章 | 文章的 `categories` |

首页依次是搜索、概念、最近文章和待学习。

### 栏目

| 内部值 | 显示名 | 适用范围 | 来源记录 |
|--------|--------|----------|----------|
| `好文分享` | 阅读与解读 | 外部网页文章或书籍的中文解读 | 必有；书籍记录另含章节证据 |
| `原创文章` | 研究与实践 | 个人实践、研究、观点或工具清单 | 没有 |
| `视频笔记` | 视频笔记 | 课程、访谈或演讲的主题式笔记 | 必有，并有对应 PDF |

内部值和 URL 不变，显示名在 `content/categories/<栏目>/_index.md`，类型设置在 `data/categories.json`。

### 标签

标签按主题分组，登记在 `data/tag_groups.json`，显示名在 `content/tags/<tag>/_index.md`。

| Tag | 用于 |
|-----|------|
| `agent` | 跨任务的 Agent 架构、工程和设计，不限于编程 |
| `agentic-coding` | AI 编程产品、工作流和工程实践 |
| `harness-engineering` | Harness Engineering |
| `context-engineering` | 上下文工程 |
| `caching-and-cost` | 以 Prompt Caching、token 用量或 Agent 使用成本为主题；只有一节讲缓存时不加，推理服务的 KV Cache 归 `model-engineering` |
| `prompt-engineering` | 提示词工程 |
| `skills` | 以 Skill 的设计、触发、分发或改进为主题 |
| `evals` | 以评估方法为主题；只用分数说明某项改进时不加 |
| `code-editing` | AI 代码编辑总类 |
| `next-edit`、`apply`、`speculative-edit` | 代码编辑的细分技术，文章少也保留 |
| `model-engineering` | 模型架构、推理优化、Serving、KV Cache |
| `行业动向` | 充分展开的趋势、生态、产业经济或竞争格局；不作兜底标签 |
| `software-design`、`架构迁移`、`arm` | 软件设计；系统架构迁移；Arm 与多架构 |
| `blog`、`init` | 博客维护；开发环境配置 |

- 先选最能描述内容的主题。更具体的标签能覆盖时，不再加 `agent`、`harness-engineering` 这类宽标签；两条主线都独立成立时才同时使用。
- 没有合适主题的非技术文章用 `tags: []`，积累到一定数量再考虑新增主题。
- 新增标签前检查同义词和大小写变体，先登记分组，再写 `_index.md`。
- 发布者不用标签表示。旧的 `/tags/anthropic/` 等地址跳转到 `/sources/`，`/tags/视频笔记/`、`/tags/博客推荐/` 跳转到对应栏目。

### 来源页与发布者

`/sources/` 从来源记录自动生成：文章先按 `data/publishers.json` 里的域名归到机构，其余按作者归类，没有作者时按域名；视频按频道归类。某个机构的文章增多、需要统一名称时，在 `publishers.json` 登记它自己的官方域名。微信公众号、X、YouTube、GitHub 和转载站等平台域名不代表发布者，不登记。

### 专题

- 顺序、分组和推荐理由在 `data/reading_paths.json`；专题页用 `{{< reading_path >}}` 展示目录，用 `{{< reading_path_count >}}` 写篇数。文章旁和文末据此显示所属专题、上一篇和下一篇。
- 问题型专题页的顺序是：要解决的问题；“先看结论”，链接到相关概念页；文章列表；“几篇相近的文章怎样区分”；“连着读能看出什么”，只写跨文章的对照，不逐篇复述；继续探索。单篇文章讲什么写在推荐理由里。课程目录按周次排列。
- 新建专题需有明确问题和足够的现有内容。发布或修订文章时检查是否适合补入已有专题，不求每篇都进。

### 自动生成的关联

- 文章旁列出引用它的概念页和所属专题；概念页文末列出正文链接到的文章作为依据。
- 文末列出相关文章、提到这篇的文章，以及时间上相邻的两篇。相关文章按共同标签计算，越少见的标签权重越高；推荐不合适时调整标签。
- 悬停站内链接时显示目标的标题和摘要。

## 页面版式

全站只有两种版式，样式都在 `assets/css/site.css`。新增页面时选一种，用现有的组件，不为单个页面另写样式。

| 版式 | 用于 | 结构 |
|------|------|------|
| 索引页 `.with-rail` | 首页、文章列表、标签、概念与专题总览、来源、学习清单、归档、搜索、404 | 页头，下面是主栏和右侧栏；侧栏放其他入口、目录或说明 |
| 阅读页 `.reading` | 文章、概念页、专题页 | 目录、720px 正文、边栏 |

- 页头：需要时先写返回链接，再写标题、元信息和一段说明。索引页用 `page_head.html`，阅读页用同样的类名。
- 分组标题都压在一条深色线上，条目之间用浅色线：主栏用 `.section-head`，侧栏和文末用 `.panel-head`，边栏用更小的 `.margin-note h2`。
- 条目有两种：带摘要的 `.post-row` 标题加粗，不带摘要的 `.index-row` 标题不加粗。概念和专题的卡片共用 `card.html`。
- 日期一律写成 `2026-12-22`。文章类型用 `article_type.html` 的圆点加名称。
- 栏目、标签和归档页属于“文章”，顶部导航高亮“文章”。

## 学习状态与“我的一句话”

- `learning_status` 决定文章在 `/learning/` 的分组：`pending` 待学习，`done` 完成过一轮学习，不表示完全掌握。
- `takeaway` 是用户自己写的一句收获或反对意见，显示在文章开头和列表里，留空时不显示。概念页也有这个字段。
- 清单里每篇都有 GitHub 编辑入口，改完推送，部署后各设备同步。仓库和学习记录都公开。

## 来源记录

`source.md` 只有 frontmatter，由 `scripts/new_post.py` 生成，以后直接改这一份；私有归档保存全文，两边的 frontmatter 不需要同步。

```yaml
---
title: "原文标题"
source_url: "https://..."
domain: "example.com"
author: "作者或发布机构"
published_at: "2025-11-23"
description: "原文描述"
retrieved_at: "2026-04-08T21:01:02+08:00"
extractor: "defuddle"
---
```

- `source_url` 指向原文，`domain` 与它对应；经转载补档时也写原文的。书籍用作者或出版社的官方页面。
- `author` 写作者姓名，多位用英文逗号加空格分隔；没有署名时写发布机构或公众号名，不知道时省略。
- `published_at` 必填，写原文页面标明的日期（加引号）。只能确定到月或年时写 `"YYYY-MM"`、`"YYYY"`；无法确认时写 `null`，并在 `extraction_note` 说明。转载、剪藏或抓取日期不能代替。
- `image_sources` 由 `scripts/add_image.py` 写入：标题、文件名、原图或页面 URL、取得方式和时间。原文有图而文章一张不用时写 `image_note`。

视频记录和书籍记录的字段见对应 Skill。

## 图片

- 图片放在文章自己的文件夹，正文写 `![说明](文件名)`。原图不改动、不手工压缩。
- 构建时为 PNG、JPEG、WebP 生成 720 与 1440 宽的 WebP 显示版本和列表缩略图，点击配图在灯箱里看原图；SVG 原样显示。
- 桌面宽度足够时，图注显示在图片右侧的边栏；与旁边内容重叠时回到图片下方。

## 搜索

按 `/` 在任何页面打开搜索，也可以用 `/search/?q=…`。范围是文章、概念和专题。关键词按空格拆分，每个词都要出现在标题、原文标题、标签、摘要或正文里，按命中位置排序，标题优先。空格和连字符不影响匹配（`子agent` 能找到“子 Agent”，`gpt5` 能找到“GPT-5”）；同一事物的不同叫法登记在 `assets/js/site/search.mjs` 的 `SYNONYMS`，搜其中一个会找到全部。其他情况不做模糊匹配。文章标题旁的链接图标复制“标题 链接”，来源旁的图标复制原文的标题和链接。

## 构建与检查

`scripts/build_site.py` 依次执行，全部通过才替换 `public/`，失败时保留上次通过的产物：

1. `check_content.py` 检查源文件：frontmatter、时区、栏目、标签、来源记录、文章文件夹里的文件、概念页和专题页、站内链接写法和“避免的表达”。克隆了私有归档时，还检查每份来源都有全文、归档没有丢失地址的图片占位符。
2. 在临时目录做干净的 Hugo 构建。
3. `check_site.py` 检查产物。`check_articles.py` 对照来源记录检查正文：图片的 alt、图注和 `image_sources`，原文有图而文章一张不用时有没有 `image_note`（需克隆私有归档），视频笔记的三种链接和 PDF 字节。全站检查包括每页恰好一个 h1、链接与资源、canonical、语言、sitemap、JSON-LD、搜索索引、来源页、概念页的依据与反向链接、专题导航、相关文章和学习清单。

链接和配图在生成的 HTML 上检查，所以各种 Markdown 写法一视同仁。检查不联网，也不能代替事实审校。直接运行 `hugo` 只用于调试。

推送 `main` 后，GitHub Actions 运行同样的测试和构建再部署。CI 缓存 `resources/_gen`；只改 `docs/`、`.agents/`、`.claude/` 或根目录 `*.md` 的提交不触发部署，需要时在 Actions 页面手动运行。

PDF 子模块需要完整历史，因为正式构建要解析固定到提交的 GitHub 链接。只预览时可以用 `--depth 1`，之后用 `git -C static/pdfs fetch --unshallow` 补齐。
