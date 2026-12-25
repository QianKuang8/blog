# AGENTS.md

本文件适用于整个仓库，只列硬性规则。每条规则只写在一处，其他文档引用而不复述。

- Hugo 静态博客，模板与样式在仓库内（`layouts/`、`assets/`），不依赖外部主题。
- 推送 `main` 后由 `.github/workflows/hugo.yaml` 测试、构建并部署到 GitHub Pages。
- 仓库公开。第三方文章全文只放私有仓库 `QianKuang8/blog-sources`，书籍原文与译稿只放私有仓库 `QianKuang8/books`，该仓库不开启 GitHub Pages。

## 先读哪份

| 要做的事 | 先读 |
|----------|------|
| 写外部文章或书籍解读、处理 `inbox.md`、补档原文 | [external-article](.agents/skills/external-article/SKILL.md) |
| 写视频笔记、更新 PDF | [video-note](.agents/skills/video-note/SKILL.md) |
| 新建或更新概念页 | [concept-page](.agents/skills/concept-page/SKILL.md) |
| 发布前审查 | [review-post](.agents/skills/review-post/SKILL.md) |
| 写任何正文 | [docs/writing-style.md](docs/writing-style.md) |
| 改标签、专题、来源记录、模板或检查 | [docs/site.md](docs/site.md) |
| 了解某条规则的来由 | [docs/decisions.md](docs/decisions.md) |

## 常用命令

在仓库根目录执行：

```bash
# 每个克隆首次
sh scripts/setup_git_identity.sh                 # 固定提交身份（云环境启动脚本也应执行）
git config core.hooksPath scripts/hooks          # 提交前的 lastmod 提醒，不阻止提交
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
git submodule update --init static/pdfs          # 正式构建需要完整历史

# 新文章
.venv/bin/python scripts/new_post.py <slug> <url>             # 外部文章
hugo new content --kind video content/posts/<slug>            # 视频笔记
hugo new content content/posts/<slug>/index.md                # 原创文章

# 配图：保存到文章文件夹并登记 image_sources
.venv/bin/python scripts/add_image.py <slug> <name> <图片 URL 或本地文件> --title "图片标题"
.venv/bin/python scripts/add_image.py <slug> <name> --remove

# 预览（含草稿）与正式构建
hugo server -D
.venv/bin/python scripts/build_site.py

# 修改模板或脚本后
.venv/bin/python -m unittest discover -s tests
node --test tests/*.test.mjs
```

## 博文 frontmatter

```yaml
---
date: '2024-12-08T17:22:55+08:00'
lastmod: '2024-12-08T17:22:55+08:00'
title: '标题'
summary: "摘要"
tags: ["tag1", "tag2"]
categories: ["好文分享"]
learning_status: pending
takeaway: ""
---
```

`learning_status` 和 `takeaway` 用于有来源的文章，原创文章可以省略。其他可选字段只有 `draft`、`slug` 和 `aliases`。未知字段会被 `scripts/check_content.py` 拒绝；作者、目录和中文处理写在 `config.yaml`。

## 规则

**时间**
- 日期必须带时区，否则文章可能被当成未来时间而不显示。
- 新建时 `date` 和 `lastmod` 用当前时间，用户指定日期时按其要求；修订保留首次发布的 `date`。
- 摘要或正文变化时更新 `lastmod`；正文包括配图、图注和新增的导航或推荐链接。
- 只改标题、栏目、标签、学习状态、`takeaway`、已有链接的路径写法、随标题同步的链接文字或格式时保留原 `lastmod`；只改 `data/`、来源记录或模板时也不变。

**内容结构**
- 一篇文章一个文件夹 `content/posts/<slug>/`，只放 `index.md`、`source*.md` 和正文用到的图片。
- 每篇只属于一个栏目：`好文分享`、`原创文章` 或 `视频笔记`。内部值和 URL 保持稳定，不新增栏目。
- `tags` 通常 1-3 个主题标签，没有合适主题的非技术文章用 `tags: []`；标签必须登记在 `data/tag_groups.json`，slug 保持稳定。来源不写成标签，由 `/sources/` 自动归类。
- 站内图片写文件名，PDF 从站点根目录写（`/pdfs/...`），不写 `/blog/` 前缀；引用站内页面用 `relref`。
- 专题顺序和推荐理由只在 `data/reading_paths.json` 维护，正文里的篇数用 `{{< reading_path_count >}}`。
- 来源栏、相关文章、反向链接和概念依据由模板生成，不在正文手工维护。

**学习状态与个人意见**
- 有来源的文章必须写 `learning_status`：新文章一律 `pending`，只有用户确认已读才改 `done`。写作、发布、笔记或 PDF 都不算已学习；不批量补标，修订时保留已有状态。
- `takeaway` 只由用户本人填写。Agent 不代写、不改写，也不从正文摘一句填进去。
- 学习状态不在文章页和普通文章列表显示；首页只列待学习的文章，浏览器不保存状态。

**来源**
- 外部文章的全文写入 `sources/archive/orig/<slug>.md`，提交到 `blog-sources`，先于本仓库提交；公开的 `source.md` 不含全文。
- 抓取失败时按 external-article Skill 继续找原文或可信同文，无需逐次请求授权；仍拿不到可确认的完整正文时，再暂停并请用户提供材料。
- 视频笔记的 `source.md` 必须记录来源、时间戳和证据范围。

**标题与配图**
- 外部文章的标题由本站自己写，来源在前，冒号后写最值得记住的内容；不沿用原题，原题是中文也一样。用户说的“文章标题为……”默认指原文标题；只有用户明确要求博客标题用某个写法时才照用。
- 写作前逐张看过原文图片。解读选用的图都用 `scripts/add_image.py` 保存（原创文章没有来源记录，直接把图放进文章文件夹）；原文有图而一张不用时，在 `source.md` 写 `image_note` 说明原因。

**PDF**
- PDF 使用选定源文件，不压缩、不重新编码，只提交到公开仓库 `blog-pdfs`；本仓库只提交 `static/pdfs` 子模块指针。先推送 `blog-pdfs`，再更新指针和文章。两个仓库分别检查、分别提交，不用 `git add .` 代替。

**展示**
- 站点以桌面阅读为准，日常只检查桌面显示；窄屏只有单栏回退样式，除非用户要求，不做手机适配或验证。
- 站点不提供 RSS（`config.yaml` 的 `disableKinds`）。用户已确认不需要，不要重新开启，也不要再作为优化建议提出。

**提交**
- 发布前 `scripts/build_site.py` 必须通过；校验器只豁免 `draft: true` 的文章。
- 批量处理、长文、重要文章、改旧文，以及新建或较大改动的概念页，提交前必须经独立 reviewer 按 review-post Skill 审查。
- 本仓库、`blog-sources` 与 `blog-pdfs` 的 author 和 committer 姓名均可用 `QianKuang8` 或 `Qian`，邮箱统一使用 `71264725+QianKuang8@users.noreply.github.com`。
- 用本地 Git 提交前，执行 `sh scripts/setup_git_identity.sh` 并核对输出。脚本为已存在的三个克隆配置默认姓名 `QianKuang8`。不继承云环境的全局身份，不用 `--author` 或 `GIT_AUTHOR_*` / `GIT_COMMITTER_*` 覆盖。
- 直接在 `main` 上修改、提交并 `git push origin main`，也可用 GitHub 插件将更改直接提交到本仓库的 `main`。不新建分支，不开 PR，也不做 merge。`blog-sources` 与 `blog-pdfs` 两个仓库同样直接提交到各自的 `main`。
- 云端会话同样直接提交并推送 `main`：环境默认分配的 `claude/...` 分支不使用，也不推送到远端。这条是用户的明确授权，无需逐次确认。
- 只用单行 git commit 信息。
- 更新博文后主动提交；不适合直接提交时，先询问用户。
