# Qian's Blog

使用 Hugo 和自建模板的个人知识库，部署在 GitHub Pages：<https://qiankuang8.github.io/blog/>。

内容分三层：文章解读单个来源，概念页综合多篇来源的共识与分歧，专题给出阅读顺序。

## 快速上手

需要 Python 3.10+ 和 Hugo extended，Hugo 版本号与 [hugo.yaml](.github/workflows/hugo.yaml) 中的 `HUGO_VERSION` 一致。安装依赖、预览、构建和测试的命令见 [AGENTS.md](AGENTS.md)“常用命令”。推送 `main` 后由 workflow 测试、构建并部署。

## 文档

| 文件 | 内容 |
|------|------|
| [AGENTS.md](AGENTS.md) | 硬性规则和常用命令 |
| [docs/site.md](docs/site.md) | 目录结构、栏目、标签、概念、专题、来源记录和构建检查 |
| [docs/writing-style.md](docs/writing-style.md) | 写作标准：篇幅、标题、配图和避免的表达 |
| [.agents/skills/](.agents/skills/) | 分步流程：外部文章、视频笔记、概念页、发布前审查 |
| [docs/decisions.md](docs/decisions.md) | 历史决策 |
| [docs/failed-sources.md](docs/failed-sources.md) | 抓取失败与补档记录 |
| [docs/reading-sources.md](docs/reading-sources.md) | 常读的博客 |
