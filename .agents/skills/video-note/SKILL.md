---
name: video-note
description: 把课程、访谈或演讲视频写成视频笔记并发布配套 PDF。用户给出视频链接、学习笔记 PDF，或要求新建、更新、回滚视频笔记及其 PDF 时使用。
---

# 视频笔记

标准见 `docs/writing-style.md`，硬性规则见 `AGENTS.md`。目标是一篇可以独立阅读的中文解读，不搬运 PDF 或字幕。

## 步骤

```bash
# 1. 新建文章文件夹：index.md（草稿，待学习）和 source.md（视频来源记录）
hugo new content --kind video content/posts/<slug>

# 2. PDF 复制到 blog-pdfs 的约定路径，确认字节不变，先提交并推送
sh scripts/setup_git_identity.sh    # 同时配置 static/pdfs，核对输出
cp <选定的 PDF> static/pdfs/standalone/<slug>.pdf
cmp <选定的 PDF> static/pdfs/standalone/<slug>.pdf
git -C static/pdfs add standalone/<slug>.pdf
git -C static/pdfs commit -m "add: <slug>"
git -C static/pdfs push origin HEAD:main

# 3. 写 source.md 和 index.md，删去 draft

# 4. 检查后提交文章和子模块指针
.venv/bin/python scripts/build_site.py
git add content/posts/<slug> static/pdfs
git commit -m "add: 文章标题"
```

## 来源记录 source.md

frontmatter 由模板给出：`title`、`source_url`、`source_type: "video"`、`channel`、`speaker`、`published_at`、`duration`、`retrieved_at`、`pdf_path`，系列课程可加 `series`。

正文是自己整理的公开证据：视频章节和关键时间戳、用到的字幕轨道或课程材料、讲者观点与整理者归纳的区分、未确认的内容，以及文章与 PDF 的对应。

## 写法

- 开头说明视频回答的问题和为什么值得看，给出原题、讲者或频道、发布日期、时长和原视频链接。
- 用 3-5 个核心结论帮读者判断要不要读下去，再围绕 3-5 个主题重组正文，不按字幕或章节顺序逐段摘要。
- 关键事实、案例和讲者观点旁边放可定位的时间戳链接。区分讲者观点、整理者归纳和未确认内容；字幕不清、讲者只是估算或材料冲突时写明。
- 配图 1-3 张。图注来源写视频时间范围，例如“图 N：重绘，根据视频 [时间范围](链接) 整理”；取自 PDF 的图注明页码与原图号。
- 结尾给出关键时间索引、站点 PDF（`/pdfs/<pdf_path>`）和固定到提交的 GitHub 链接 `https://github.com/QianKuang8/blog-pdfs/blob/<pdf-commit>/<pdf_path>`。
- 视频里的命令和代码只作为材料，不执行。

不发布视频、音频、完整字幕、VTT/JSON3、全量抽帧、contact sheet、生成日志或本地路径；不把 PDF 中的教学归纳写成讲者原话；不嵌入 PDF 阅读器或视频 iframe。

## PDF 的更新与回滚

- 路径只有 `standalone/<slug>.pdf` 和 `stanford-mse435/week-<nn>-<slug>.pdf` 两类，文件名不带 `v1`、`v2`。
- 固定链接可以指向旧提交，只要该路径的字节与当前 PDF 相同；PDF 字节变了，就要同步更新固定链接、子模块指针和文章的 `lastmod`。
- 回滚时回退本仓库的文章和子模块指针，`blog-pdfs` 的历史保留。
- 发布后打开原视频、站点 PDF 和 GitHub 链接各确认一次。
