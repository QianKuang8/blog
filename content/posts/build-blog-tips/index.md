---
date: '2024-12-08T00:00:00+08:00'
lastmod: '2026-12-22T15:00:19+08:00'
title: "维护这个博客：把给 Agent 的规则写成检查"
summary: "写下来的规则仍会被漏掉，往往是因为它只在文档或提交信息里，没有进入 Agent 干活时用到的步骤和检查。本站的改法是：能机械判断的写成检查，需要读懂内容的写进标准和审查清单。"
tags: ["blog"]
categories: ["原创文章"]
learning_status: done
---

这个博客用 Hugo 生成静态页面，由 GitHub Pages 托管，模板、样式和检查脚本都放在同一个仓库里。日常的抓取原文、写解读、改模板和发布，常由 Agent 执行，因此仓库里还有一部分内容是写给 Agent 看的：规则、步骤，以及检查它有没有照做的脚本。

下面的事例和数字来自仓库的提交历史与 `docs/decisions.md`。

## 几次出错，以及后来的改法

| 时间 | 出了什么错 | 原因 | 改法 |
| --- | --- | --- | --- |
| 2026-10-27 | 6 条提交的邮箱被 GitHub 关联到另一个账号 | 云环境的全局 Git 配置带着错误身份，初始化脚本没有覆盖 | 新增 `setup_git_identity.sh`，固定本仓库身份，每次提交前核对 |
| 2026-10-29 | 一篇解读直接用原题作标题，也没有配图 | 标题规则只写在写作文档里；草稿只提示“换成中文标题”，原题本来就是中文；提取后的图片只剩占位符 | 草稿列出剩余步骤和原文图片；检查拒绝与原题相同的标题，也拒绝没有交代的缺图 |
| 2026-12-10 | 正文用自编例子代替了原文案例 | 一个月前改过同样的问题，但只写在提交信息里，没有进入写作标准 | 写作标准加入“举例优先用原文案例”，审查清单同步，重写该文 |
| 2026-12-22 | 引用式图片和换行书写的 `<img>` 能绕过配图检查 | 检查用正则解析 Markdown，认不全所有写法 | 改为检查 Hugo 生成的 HTML，各种写法结果一致 |

第一次是环境配置的问题，靠固定身份和提交前核对解决。第二、三次有一个共同点：正确的做法之前已经写下来过，却没有出现在 Agent 干活时会用到的步骤、标准或检查里。改法也因此分成两类。能机械判断的，写成检查，例如标题是否与原题相同、图片有没有登记来源。需要读懂内容才能判断的，写进步骤和审查清单，由独立的 reviewer 对照原文核对。

检查本身也会漏。第四次的漏洞在被发现之前没有文章触发，是全库审阅时看出来的。修复后，在仓库副本里注入 31 类错误与旧版对照，新版全部报出。

## 规则越写越长，也是问题

每次出错都补一条规则，文档就会一直变长。到 2026 年 12 月，三份规则文档共 713 行，写一篇外部文章要先读完视频、PDF、标签和专题的全部约定。

这次整理做了三件事：

- **按任务拆开。** 外部文章、视频笔记、概念页和发布前审查各写成一个 Skill，用到时才读；`AGENTS.md` 只留硬性规则、常用命令和一张“先读哪份”的表。
- **让结构承担规则。** 原来一篇文章的正文、来源记录和配图分在三个目录，公开的来源记录还要用脚本从私有归档同步。现在三者放在同一个文件夹，来源信息以公开的这份为准，同步脚本和“无人引用的来源记录”检查随之删去。
- **能生成的不再手写。** 文末的原文链接和来源标签原来要逐篇维护，现在来源栏和来源页由模板从来源记录生成；哪些文章提到了这一篇，也从站内链接自动列出。

## 现在的发布步骤

![左侧自上而下依次是写文章、本地预览、正式构建、推送到 main 和验收五个阶段；正式构建一行展开 build_site.py 的检查文章和来源记录、临时目录干净构建、检查产物、全部通过才替换 public/，任何一步失败都保留上一次通过检查的产物；推送后 GitHub Actions 依次校验 Hugo 安装包 checksum、运行测试、用同一个 build_site.py 构建并部署，最后确认 workflow 部署成功和线上页面显示本次修改。](blog-publish-pipeline.svg)

*图 1：本文绘制，依据仓库配置与本文步骤整理。本地正式构建和 GitHub Actions 调用同一个 build_site.py，检查不通过时不会替换 public/。*

首次准备：Hugo 用 extended 版本，版本号与 `.github/workflows/hugo.yaml` 一致，检查脚本需要 Python 3.10 以上。

```bash
sh scripts/setup_git_identity.sh         # 固定提交身份
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
git submodule update --init static/pdfs   # 视频笔记的 PDF，正式构建需要完整历史
```

起稿有三个入口，都会生成 `content/posts/<slug>/` 文件夹和带 `draft: true` 的正文：

```bash
.venv/bin/python scripts/new_post.py <slug> <url>      # 外部文章：抓取全文
hugo new content --kind video content/posts/<slug>     # 视频笔记：附来源记录模板
hugo new content content/posts/<slug>/index.md         # 原创文章
```

外部文章的全文写入私有仓库 `blog-sources` 的本地克隆（`sources/archive/`，没有克隆时脚本会报错），公开仓库只有标题、作者、日期等元信息。

写作时用 `hugo server -D` 预览草稿。提交前运行正式构建：

```bash
.venv/bin/python scripts/build_site.py
```

它先检查源文件，再到临时目录做干净构建，最后检查生成的页面，全部通过才替换 `public/`。直接运行 `hugo` 也能生成页面，但旧文件可能残留，不适合作为发布前的依据。改了模板或脚本，再跑两组测试：

```bash
.venv/bin/python -m unittest discover -s tests
node --test tests/*.test.mjs
```

推送 `main` 后，GitHub Actions 重复同样的测试和构建再部署；只改说明文档的提交不触发部署。验收看两个结果：workflow 部署成功，线上页面显示本次修改。文章带 PDF 时先推送 PDF 仓库，再更新子模块指针，避免博客引用尚未公开的文件。

预览里有文章而正式产物里没有时，先看是否还带着 `draft: true`，再看 `date` 是否晚于当前时间。

## 仍然要由人决定的部分

- 文章是否读过。写完、发布或有笔记都不算，`learning_status` 只在确认后改成 `done`。
- 读完的一句话意见。写在文章的 `takeaway` 字段里，新解读默认留空，Agent 不代写。
- 事实和表达是否站得住。脚本能查链接、日期和格式，查不出一段转述有没有改变原意；这部分靠对照原文的审查。

## 参考资料

- [Hugo：部署到 GitHub Pages](https://gohugo.io/hosting-and-deployment/hosting-on-github/)
- [Hugo：链接渲染钩子](https://gohugo.io/render-hooks/links/)
- [Hugo：页面资源](https://gohugo.io/content-management/page-resources/)
