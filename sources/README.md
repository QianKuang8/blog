# 原文归档

`sources/archive/` 是私有仓库 `blog-sources` 的克隆，存放外部文章全文，被 git 忽略：

```bash
git clone https://github.com/QianKuang8/blog-sources.git sources/archive
```

- `sources/archive/orig/<slug>.md`：一篇原文的全文，写作和审校以它为准。
- 公开的来源记录在各文章的文件夹里：`content/posts/<slug>/source.md`，字段见 [docs/site.md](../docs/site.md)。
- 抓取失败与补档记录在 [docs/failed-sources.md](../docs/failed-sources.md)。
