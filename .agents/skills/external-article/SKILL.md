---
name: external-article
description: 把一篇外部文章或一本书写成博客解读：抓取全文、选图、写卡片或长文、发布。用户给出文章链接、要求处理 inbox.md、补档抓取失败的原文，或修改外部文章解读时使用。
---

# 外部文章解读

标准见 `docs/writing-style.md`，硬性规则见 `AGENTS.md`，来源记录字段见 `docs/site.md`“来源记录”。

## 单篇步骤

```bash
# 0. 每个克隆首次：取得私有归档
git clone https://github.com/QianKuang8/blog-sources.git sources/archive

# 1. 抓取：写出私有全文、content/posts/<slug>/source.md 和草稿 index.md
.venv/bin/python scripts/new_post.py <slug> "https://..."
# check: 行列出要手工确认的事项。漏了日期或作者用 --published YYYY-MM-DD、--author 补；已保存的 defuddle JSON 用 --from-json 读入。

# 2. 配图：草稿注释列出了原文图片，逐张看过再决定
.venv/bin/python scripts/add_image.py <slug> <name> "<图片 URL>" --title "原图标题"
# 截图、重绘、本文绘制的本地文件另加 --source-url <依据的页面> --method "原页面图表截图"（或“重绘”“本文绘制”）。

# 3. 写作：先定卡片还是长文，改标题，删去草稿注释和 draft

# 4. 更新受影响的概念页（content/concepts/）和阅读路径（data/reading_paths.json）
#    这篇补充或反驳了哪一页，就改那一页；适合哪条路径，就写推荐理由。

# 5. 检查，并核对提交身份（三个仓库共用同一个脚本）
.venv/bin/python scripts/build_site.py
sh scripts/setup_git_identity.sh

# 6. 先提交私有全文，再提交本仓库，并从 inbox.md 移除对应条目
git -C sources/archive add orig/<slug>.md
git -C sources/archive commit -m "add: <slug>"
git -C sources/archive push
git add content/posts/<slug> inbox.md    # 改过概念页或阅读路径时一并加入
git commit -m "add: 文章标题"
```

## 要点

- 依据私有归档 `sources/archive/orig/<slug>.md` 写作；`source.md` 只有元信息，不能作为写作依据。没有完整正文就不发布。
- 标题不沿用原题，用户说的“文章标题为……”默认指原文标题。
- 归档要保留每张原文图片的地址。页面读取工具把图片换成占位符（如 `【2†Image†…】`）时，从页面 HTML 的 `src`／`data-src` 补回 `![标题](URL)`；关注横幅、二维码等推广图不属于原文，不写入归档。
- defuddle 可能漏掉交互图表，要对照原页面，不据此判断原文没有图。交互图表截取完整图表区域。
- 换图或撤图：先从正文删掉图片和图注并重排图号，再运行 `scripts/add_image.py <slug> <name> --remove`。文章因此不再有图而原文有图时，加 `--image-note "原因"`。
- 一篇文章依据多份原文时，其余记录写成同一文件夹里的 `source-<name>.md`，私有全文对应 `sources/archive/orig/<name>.md`。
- 批量处理按主题分批，每批 5-10 篇；个别失败不停下整批，结束后汇报失败项。
- 哪些文章要由独立 reviewer 审查，见 review-post Skill。

## 抓取失败时

遇到 403、提取为空或正文不完整，按下面的顺序继续，无需逐次请求授权：

1. **先试原站。** 原站能打开但提取为空、被截断或漏了图表时，用浏览器或页面读取工具提取渲染后的正文。明确的 403 不反复重试同一方式。
2. **查找同文。** 搜索原文链接、标题和作者：先查作者的其他发布渠道，再查有署名、标注原始出处的可信转载（青稞社区、智源社区曾用过，每篇仍要核对）。
3. **确认是同一篇且完整。** 核对标题、原作者、原文链接、开头、主要章节、结尾、图片、表格和参考链接。摘要、节选和他人解读不能代替全文。原站不可访问时如实写明核对依据。
4. **记录来源。** 转载页可以用 `new_post.py <slug> <转载地址>` 提取（或 `--from-json`），但脚本会把传入的地址写成来源，之后要在 `source.md` 改回原文。`source_url` 和 `domain` 保留原文的，`archived_from` 写实际取得全文的地址，`author` 写原作者（转载页的上传者不自动视为原作者），`extractor` 写实际提取方式，`extraction_note` 写失败原因、替代来源、核对结果和仍有的缺失。只能确认转载日期时，`published_at` 写 `null`，把转载日期写进 `extraction_note`。博文同时说明并链接转载页。
5. **仍无法补齐就暂停。** 告诉用户已试过的方式和缺少的材料，请其提供替代 URL、文本或本地文件。

在 `docs/failed-sources.md` 的开头加一条，补档成功后更新状态：

```markdown
### [日期] 批次名称

| URL | 失败原因 | 补档来源 | 状态 |
|-----|---------|---------|------|
| https://... | 无法访问 | - | 待处理 |
```

## 书籍导读

归入 `好文分享`，`source.md` 设 `source_type: book` 和 `extractor: manual-book-evidence`，`source_url` 用作者或出版社的官方页面。它的正文是公开的证据索引：作者、版本、出版信息，以及关键论点对应的章节；不含原书或译本全文。`image_sources` 直接写在 `source.md`。

原书、完整译稿、HTML 或 PDF 只放私有仓库 `QianKuang8/books`（不开启 GitHub Pages），不进入本仓库、`blog-pdfs` 或站点产物。从博客回查时，入口标注“个人阅读资料（需仓库权限）”，普通读者使用官方书籍链接。写作与审校要读对应的书籍材料，不把官方介绍页当作整本书的依据。
