# 决策记录

按时间记录影响流程的决策和一次性操作。当前规则以 [AGENTS.md](../AGENTS.md)、[docs/site.md](site.md) 和 `.agents/skills/` 为准（12-22 之前的记录提到的 WORKFLOW.md 与 BLOG_PROMPTS.md 已拆入这些文件和 writing-style.md）；这里只说明来由，不作为操作依据。新记录写在文末对应日期的标题下。

## 2026-03-20

- 建立发布流程：知识管理型博客，外部文章先归档原文再写解读，`inbox.md` 作为待发布队列。

## 2026-04-05

- 确定 tag 体系：粗细结合的主题标签。

## 2026-04

- 停用 NotebookLM / `nlm` 摘要流程，直接基于原文归档写作；原文归档改为单文件 frontmatter + 正文格式，并可在 Obsidian 中浏览。早期设计稿保存在 git 历史的 `docs/plans/`（最后见于提交 `bd38d9b`）。

## 2026-06-05

- 清空 inbox 文章队列；无法发布的条目记录在 `docs/failed-sources.md`（当时在 `sources/failed/`）。

## 2026-08-31

- 视频笔记使用 `sources/video/` 来源记录；PDF 移到公开仓库 `blog-pdfs`，以 `static/pdfs` 子模块挂载。

## 2026-09-16

- 标签按主题与来源分组，补齐来源标签；`视频笔记`、`博客推荐` 标签停用并保留兼容入口。

## 2026-09-17

- 站点只按桌面显示验收，不做手机适配。

## 2026-09-21

- 全站 87 篇文章审查与重写，记录见 [reviews/2026-09-21-blog-audit.md](reviews/2026-09-21-blog-audit.md)。同日用自建模板替换 PaperMod 主题。

## 2026-09-23

- 学习清单采用独立页面方案（C 方案），原型保留在 [`codex/learning-list-prototype` 分支](https://github.com/QianKuang8/blog/tree/codex/learning-list-prototype/prototypes/learning-list)。按用户明确确认，将当时全部 76 篇非视频文章（69 篇好文分享、7 篇原创文章）初始化为 `done`，14 篇视频文章保持未标记；这次初始化不作为后续新文章自动标记的依据。

## 2026-10-10

- 仓库整体整理：
  - 外部文章全文（70 篇）与 `sources/nlm/` 历史摘要（24 份）迁到私有仓库 `blog-sources`；公开的 `sources/orig/` 只保留元信息，新增 `scripts/source_record.py` 生成。迁移前的全文仍存在于本仓库 git 历史中。
  - 停用 RSS（`disableKinds: ["rss"]`），旧订阅地址不再提供。
  - 栏目设置集中到 `data/categories.json`；文章中站内链接改为从站点根目录书写，由渲染钩子补部署路径。
  - 文章 JSON-LD 不再内嵌全文（`articleBody`），搜索页与停用标签跳转页不进入 sitemap。
  - 产物检查改为只验证不变量（链接、canonical、sitemap、搜索索引、专题、学习清单、兼容入口），移除对界面文案和 RSS 的断言；`origStatus` 等无用字段清理，并启用 frontmatter 字段允许列表。
  - 窄屏增加单栏回退样式；日常仍只验收桌面。
  - CI 安装 Hugo 时校验 checksum。
  - 删除 `docs/plans/`。
- 界面借用 [OINK](https://github.com/pgsty/oink) Paper 预设的视觉风格：暖色中性底色、二级标题尾随细线、圆角代码块、目录竖线与当前章节标记、胶囊标签、`/` 聚焦搜索；保留自建模板与绿色强调色，只参考配色与设计，不复制其代码。整体迁移到 OINK 主题也评估过，因首页、学习清单、专题与产物检查都要重写而未采用。

## 2026-10-19

- 正文位图改为构建时生成 WebP 显示版本（720 与 1440 宽），图片链接到原图：`static/images` 同时挂载为 assets 供渲染钩子处理，原图文件不改动；产物检查同时核对 `srcset` 中的每个候选文件。当时 9 篇配图文章的位图下载量从约 5.9 MB 降到约 1 MB（2x）。

## 2026-10-20

- 配图规则纳入 `scripts/check_content.py`：所有文章的图片须有 alt、是 `/images/` 下实际存在的文件，且 `static/images/` 不留无人引用的文件；文章解读与视频笔记的图片后须有斜体图注；文章解读用到的站内图片须列入 `image_sources`，条目字段完整，且不列文章未用的图片。补录了 4 张早期重绘图与 1 张书籍导读图的 `image_sources`。同日在 AGENTS.md 写明所有仓库直接在 `main` 上提交和推送，不新建分支、不开 PR。
- 文章末尾新增“相关文章”：模板按共同主题标签为每篇选出最多 3 篇，单个标签权重为 100 除以使用该标签的文章数，来源标签减半且不能单独构成相关；同分取较新的文章，跳过专题路径中的下一篇。产物检查核对相关链接共享主题标签、不重复、不指向自身或专题下一篇，并在存在候选时必须出现。
- 统一旧图注：文章解读与视频笔记的图注一律以“图 N：”加标注（原图、原页面图表截图、局部截取、重绘、本文绘制）开头并按顺序编号，`check_content.py` 同步检查。改写了 9 段旧图注，并把 6 处“原文配图”改为“原图”；更正 Cognition 与 GLM 两张重绘图的来源说明，二者原文另有同主题示意图。

## 2026-10-26

- 新增主题标签 `evals`（评估（Evals））与 `skills`（Agent Skills），归入 Agent 系统分组。13 篇以评估或 Skill 为主题的文章改用新标签，并替换被覆盖的 `agent`、`harness-engineering`、`agentic-coding` 与 1 处 `行业动向`，每篇主题标签仍不超过 3 个；纯标签调整，保留 `lastmod`。
- 来源记录统一 `author` 与 `published_at`，文章标题下方显示原文、原书或原视频的标题、作者与发布日期，`check_content.py` 要求每条记录写明 `published_at`（可为 `null`），`check_site.py` 核对每篇有来源记录的文章只链接一次原文。补录 60 条缺失日期：defuddle 元数据、原页面元数据（微信 `create_time`、YouTube、Uber、z.ai 等）与归档正文；3 篇知乎文章无法访问原页，按“编辑于”日期与正文事件只记录到月；`llm-oss-landscape` 与 Prompt Engineering Guide 为持续更新的仓库或网站，记为 `null`。更正 `unrolling-codex-agent-loop` 误记的剪藏日期（原文为 2026-01-23）。
- Context Engineering 专题页新增导读样稿：区分站内 5 篇相近的上下文工程文章（其中 3 篇尚不在路径中），并说明路径三个阶段各篇的分工；确认风格与篇幅后再推广到其他专题。
- 文风规则：BLOG_PROMPTS.md 新增“避免的表达”，`check_content.py` 对文章、专题页和专题推荐理由拒绝“真正”“接成／接回／连成”、每篇超过 1 处“不是……而是”、超过 3 处“边界”，以及“把…接成／连起来／变成”式标题（代码、引用块、链接文字和“直接成本”“模块边界”等常用词组不计）；限定语每千字超过 6 次只提示。44 篇文章据此修订，10 篇改标题，13 篇精简限定语并对照原文；4 个独立 reviewer 审校后返修，同时更正 2 处归因：Week 9 的内外双层循环出自 Kauderer-Abrams 本人，agentic-coding-boundary 中模型模仿补丁写法的判断来自作者对训练语料的推理。
- 专题页的文章列表改为紧凑样式：去掉栏目、阅读时长和箭头，缩小标题与间距，与普通文章列表区分。Context Engineering 路径按导读的划分加入 LangChain 定义篇（第一阶段开头）、Manus 案例（第二阶段开头）和 Lance Martin 的长程 Agent 模式汇总（第三阶段开头），共 14 篇。
- 专题路径收录盘点：当时 96 篇文章中 46 篇不在任何路径。12 篇加入现有路径：Coding Agent 6 篇（六个组件、Codex Agent Loop、Claude Code 团队实践、会话管理、美团重构、前移代码审查），Context Engineering 2 篇（Codex 压缩实验、Auto-Caching），Harness 2 篇（Building Effective Agents、Routa 可视化），记忆与 Skill 3 篇（Codex 压缩实验与 Context Engineering 共用、五个 Agent Skills、按任务选择 Skill）。代码编辑 8 篇与 Agent Engineering 留给随后新建的代码编辑和 Agent 评估路径。其余 25 篇不进路径：非 AI 主题、时效性强的行业综述与观点、篇数尚少的模型推理工程与提示工程，以及依附单一产品或场景的文章。`ai-coding-tools`（ccstatusline 配置笔记）去掉不相关的 `code-editing` 标签。
- 新增两条阅读路径：代码编辑（8 篇，按编辑格式、快速应用、下一处编辑预测分三段）与 Agent 评估（7 篇，按评分方法、公开基准与产品评测、评估进入开发流程分三段）。为缩短原有路径，Agent 评估方法与产品评估两篇从 Harness 移入评估路径，Uber 软件工厂只保留在 Context Engineering 路径；CursorBench 与 SWE-bench 从 Coding Agent 移入评估路径，Coding Agent 最后一段改为“验收与审查”。调整后 Coding Agent 13 篇、Harness 15 篇。专题切换栏的标签去掉标题末尾的“阅读路径”（前面不论有无空格）和“课程笔记目录”，七个专题在桌面宽度下排成一行。
- Coding Agent、代码编辑、Harness Engineering、Agent 评估、记忆与 Skill 五个专题按 Context Engineering 样稿补写导读：用表格区分相近文章，说明排序理由和各段分工，结尾列出读完应能回答的三个问题。5 个独立 reviewer 逐句对照文章与来源记录审校，返修 47 处：主要是把解读者的推论和假设场景与原文区分开，收紧强于原文的概括（如整文件输出、公开基准“失效”、Harness 组件“都随模型调整”），补全漏掉的前提（Meta Muse 授权后才换真实凭证、Deep Agents 的推理预算调整），表格作者与来源记录对齐。顺带更正 `useful-skills` 的推荐理由（第四项是自建 Skill 的需求记录，不是现成工具），以及 `every-cli-coding-agent-compared` 中原文作者名（Michael Livshits）。
- 工程加固：CI 用 `actions/cache` 缓存 `resources/_gen`（键含 Hugo 版本与图片、`assets/`、图片渲染钩子、配置的哈希），本地冷构建约 36 秒、复用缓存约 4 秒；只改 `docs/**` 与根目录 `*.md` 的提交不触发部署。`check_content.py` 新增两项：专题页 `date`/`lastmod` 不得晚于当前时间（此前未来的 `lastmod` 让 Hugo 跳过专题页，构建只报 “File is nil”）；本地克隆了私有归档时，公开来源记录须与归档 frontmatter 逐字一致（书籍记录除外），`public_record` 移入 `check_content.py` 供 `source_record.py` 共用。站点 `languageCode` 设为 `zh-CN`，`<html lang>` 与 JSON-LD `inLanguage` 随之改为 `zh-CN`，`check_site.py` 核对每页的 `lang`。
- `check_content.py` 重构：原来约 350 行的 `validate_content` 拆成 `ContentChecker` 类，共享状态（失败列表、栏目、已登记标签、被引用的来源记录、PDF 子模块状态）放在实例上，每类规则一个 `check_*` 方法（文章字段、图注、来源记录、图片来源、视频与 PDF 历史、无人引用的记录、归档一致性、专题页、推荐理由、孤立图片），`validate_content` 只负责按原顺序调用，约 30 行。只重构不改行为：在仓库副本中注入 35 类错误，旧版与新版在有无产物目录两种模式下输出的失败列表逐条一致（47 / 48 条）。
- 写作工具：`scripts/new_post.py <slug> <url>` 调用 defuddle（`npx defuddle parse --json --md`），一次写出私有全文、公开来源记录（复用 `public_record`）和 `draft: true` 的文章草稿；作者在 defuddle 为空时依次取 `author` meta 和 schema.org，发布日期取页面自身的日期，缺失项不猜测，写成 `null` 或省略并在输出中提示，可用 `--published`、`--author` 补上；不覆盖已有文件，不做任何提交。`scripts/lastmod_reminder.py` 由 `scripts/hooks/pre-commit` 调用（每个克隆执行一次 `git config core.hooksPath scripts/hooks`）：暂存的文章或专题页改了标题、摘要、描述或正文而 `lastmod` 未变时提示，只改标签、栏目、状态或空白不提示，从不阻止提交。
- 搜索按“找出文章转发给别人”的用途简化，不做引擎评估：移除 Fuse.js 模糊匹配（原来多个不相邻的词，如“cursor apply”“评估器 误报”，搜不到结果），改为按空格拆分、每个词都须出现，按命中位置排序（标题 > 原文标题 > 标签 > 摘要 > 正文，同级新文章在前）。搜索索引增加来源记录的原文标题与链接，可用英文原题找到解读；每条结果提供“复制原文”（原文标题 + 原文链接，仅有来源记录的文章）和“复制本文”（本文标题 + 本文链接）。用户说明本站主要给自己看，分享时更常发原文链接。`check_site.py` 核对索引中每篇文章的 `source_url` 与其来源记录一致。
- 复制按钮从搜索结果移到文章页，改为小图标：元信息行末的链接图标复制“本文标题 本文链接”，“原文 / 原书 / 原视频”行末的复制图标复制原文的标题和链接；默认灰色、悬停变为强调色，复制后短暂显示对勾，悬停提示说明用途。搜索结果恢复为只做检索，索引去掉 `source_url`，保留 `source_title` 供按原题搜索。`check_site.py` 核对每篇文章复制按钮的内容。

## 2026-10-27

- 合并重复规则：每条规则只写在一处，其他文档引用而不复述。AGENTS.md 保留硬性规则和常用命令，日期与 `lastmod` 的各种情形（配图、图注、新增导航链接算正文；补来源标签、只改路径数据或模板不更新）集中写在“时间”；WORKFLOW.md 只写流程和目录约定，删去复述的标签数量、桌面显示、PDF 存放、克隆命令、图注格式和 reviewer 门禁，并接收“相关文章”的生成方式；BLOG_PROMPTS.md 删去日期、学习状态、标签和视频 frontmatter 的复述，已由构建检查覆盖的审校项合为一条“`build_site.py` 不通过”，reviewer 流程从 13 条合为 5 条；README 的命令块改为指向 AGENTS.md。合并时统一了四处不一致：WORKFLOW 的 reviewer 门禁漏了“改旧文”；`tags: []` 在 AGENTS 只说视频，在 WORKFLOW 说非技术文章；BLOG_PROMPTS 的 `lastmod` 例外漏了链接路径，AGENTS 漏了新建时 `lastmod` 也用当前时间；README 的命令缺少 hooks 启用和 `new_post.py`。
- 清理公开仓库历史中的第三方全文：2026-04 至 10-10 之间，`sources/orig/` 存过 70 篇外部文章的全文（约 135 万字符），`sources/nlm/` 与更早的 `sources/*.nlm.md` 存过 24 份 NotebookLM 英文摘要。用 `git filter-repo` 改写全部 152 个提交：每个历史版本的 `sources/orig/*.md` 只保留 frontmatter（书籍证据记录保持原样），删去全部 NotebookLM 摘要；保留空提交，作者、日期和提交信息不变，最新提交的文件树逐字节相同，然后强制推送 `main`。改写后所有提交哈希都已改变，其他机器上的克隆需要 `git fetch` 后 `git reset --hard origin/main`。两个已合并的旧分支 `claude/*` 和 `refs/notes/ai` 的推送被会话权限拦下，仍指向旧历史；关闭未合并的 PR #2 的 `refs/pull/2/head` 只能由 GitHub 支持删除，需同时请求清除旧提交的缓存。
- 界面：文章元信息行不再显示作者名（全站只有一位作者，`<meta name="author">` 与 JSON-LD 保留）；首页大标题由与侧栏重复的“文章与笔记”改为“最新文章”，与导航项一致，并去掉面向新读者的“从阅读专题开始”；站名统一为 “Qian's Blog”（此前 `<title>` 是 “Qian's blog”）。
- 配图灯箱：点击文章配图不再跳转到图片文件，而是在文章上方用原生 `<dialog>` 显示原图，按屏幕大小缩放（不放大小图，SVG 按自身尺寸），背景变暗、页面不能滚动；按 Esc 或点击任意处关闭，回到原来的阅读位置；按住 Cmd/Ctrl 点击仍在新标签页打开原图；不支持 `<dialog>` 的浏览器保留原来的链接跳转。站点的 `scrollbar-gutter: stable` 让打开时版面不跳动，但右侧预留的滚动条窄条点击不会关闭灯箱。
- 提交身份：6 条提交的邮箱被 GitHub 关联到 `Desmond-Kuang`；将这 6 条提交的 author 与 committer 统一修正为 `QianKuang8 <71264725+QianKuang8@users.noreply.github.com>`，保留所有历史文件树、提交信息和日期。连同后续提交共 48 条 SHA 改变，3 条受影响提交的旧签名无法沿用，已移除；操作前在仓库外保存完整历史备份。当前云环境从全局 Git 配置继承了错误身份，初始化脚本未覆盖；新增 `scripts/setup_git_identity.sh` 设置本仓库的身份和 `user.useConfigOnly`，每个克隆首次使用、云环境初始化和提交前执行。Contributors 由 GitHub 自动统计，历史修正后等待缓存刷新。
- 新增主题标签 `caching-and-cost`（缓存与成本），归入 Agent 系统分组，用于以上下文缓存或 Agent 使用成本为主题的文章。7 篇加标签：Claude Platform 成本优化、Cursor token 效率、Manus 上下文工程直接添加；Claude Auto-Caching 与 Uber 软件工厂替换宽标签 `agent`，Claude Code 稳定前缀缓存替换 `harness-engineering`，Devin Fusion 替换 `context-engineering`，每篇主题标签仍不超过 3 个。只有一节讲缓存的长程 Agent 上下文设计、Codex Agent Loop，推理侧 KV Cache 的两篇，以及 Stanford 课程中讲算力与产业经济的几周不加。纯标签调整，保留 `lastmod`。
- 标题规则：用户认为“主题：副题”本身不是问题，偏好来源在前的标题（作者、机构、产品、节目或课程名开头，冒号后写核心判断、机制或数字），不喜欢整句问题式标题。BLOG_PROMPTS.md 的“标题”改为偏好而非限制（原题很长或内容复杂时不硬改），只保留“把…接成／变成”句式的检查，不新增长度、清单等检查；审校建议项加一条“只看标题认不出来源和要点”。99 篇中 79 篇改标题：外部文章补来源，Stanford 课程统一为“MS&E 435 Week N：……”，Claude Code 团队的系列统一为“Claude Code 团队谈……”，同主题的上下文工程 5 篇、Harness Engineering 与自进化 5 篇改为可区分的标题，问题式标题改为陈述，“代理”统一为 Agent。规则同时改为只改标题保留 `lastmod`（`lastmod_reminder.py` 不再因标题提示）；本次全部改动不更新 `lastmod`，包括同步到 5 个专题页和 7 篇文章中的链接文字，以及 build-blog-tips 中描述该规则的一句。
- 术语：正文、摘要与专题推荐理由中指 LLM Agent 的“代理／智能体”统一为 Agent（“子代理”写作“子 Agent”，“编码代理”写作“Coding Agent”），涉及 7 篇文章和 `data/reading_paths.json` 中的一条推荐理由，7 篇更新 `lastmod`。保留的用法：指 proxy 的代理（网络代理、代理指标、代理变量、代理评分器）、Uber 的“主机代理”，以及链接中引用的原文标题。

## 2026-10-29

- 外部文章的标题与配图改由工具和检查兜底。起因：用较小模型新增的 Manus 组织实践一文直接用原题作标题，也没有配图。原因有四：用户请求中的“文章标题为……”被理解成指定的博客标题；标题规则只写在 BLOG_PROMPTS.md，又写着“原题本身很长……照实写”，`new_post.py` 的草稿只提示“换成中文标题”，原题是中文时等于已经满足；转载页经页面读取工具提取后，图片只剩 `【2†Image†…】` 占位符，归档照样保存；配图只是写作步骤里的半句话，“没有适合的图片不阻塞发布”，检查只核对用到的图，不过问没用的图。改动：AGENTS.md 新增“外部文章：标题与配图”（不沿用原题、用户给出的标题默认指原文标题、原文图片逐张决定、归档保留图片地址）；BLOG_PROMPTS.md 把“标题”独立成节并加改写示例；WORKFLOW.md 的单篇步骤把配图与标题列为单独的步骤；新增 `scripts/add_image.py`（按文件内容确定扩展名、不改字节，追加 `image_sources` 并同步公开记录，打印图片与图注模板）；`new_post.py` 在草稿开头列出剩余步骤和原文图片；`check_content.py` 拒绝与来源记录 `title` 相同的标题，克隆了私有归档时还拒绝没有地址的图片占位符，以及原文有图、文章无图又没有 `image_note` 的文章。Manus 一文改标题，从转载页补回 2 张正文配图（另外 4 张是转载方的推广图），并补写 Mono 的演进步骤、按风险设置的审核环节和“现在有什么需要我决定”的用法；`domain-llm-pseudo-proposition`（微博截图与二维码）和 GPT-6 Astra（装饰性封面）两篇旧文补写 `image_note`。
- 配图标准改为以可读性为目的：结构、流程、对比、数据或界面用图更快看懂时才放图，来源不限。默认顺序是原图（或截取）、原图不合适时重绘、原文没图但正文适合画图时本文绘制，也可用其他一手来源（作者或机构在其他渠道发布的同一内容、原文引用对象的原始资料），不用他人解读文章里加工过的图。不放装饰封面、文字截图、推广图和二维码。自绘图只要求 SVG 优先、在桌面正文宽度下清晰，不规定图中文字的语言、配色和字体。检查范围不变：只有原文有图而本文一张不用时才必须写 `image_note`；原文没图的文章是否值得画图，作为 reviewer 的建议项。
- 按新的标题与配图标准检查旧文。标题：11 篇改标题，只改标题、保留 `lastmod`。7 篇补来源或把冒号后的主题词、名词清单改为要点（蚂蚁开源全景图 2.0、Claude Code 工具设计、Manus 上下文工程、Lance Martin 设计模式、思码逸、Harrison Chase、OpenAI Habitat）；2 篇可选项（周星星 2025 复盘、美团重构）；2 篇把硬译的术语改回原文（Prompt Caching、Code Review 与 Spec），Uber 软件工厂中引用旧标题的链接文字同步更新。BLOG_PROMPTS.md“标题”补充：约定俗成的英文术语和名称保留原文，如 KV Cache，中文已通用的说法（如上下文工程）照常用中文。配图：表格、代码或整句文字做成的图改为正文，包括 Lance Martin 的记忆类型表、Google 的端到端基准与行为评估对照表、思码逸的 AI 边界控制思维导图、周星星文中的 LangGraph 状态代码；思码逸与 Google 两篇因此不再有图，补写 `image_note`。周星星文中低分辨率、带水印的 supervisor 流程图重绘为 SVG。原文无图的 LangChain 上下文工程定义与 Cursor 团队访谈各补一张本文绘制的 SVG。核对了 10 篇无图解读的原页面，原文确实没有正文配图（微信原文一篇因验证码页无法核对）；另几张担心看不清的图在桌面宽度下渲染核对后保留。1978 年 Unix 期刊扫描页按用户决定保留。
- 工具：`scripts/add_image.py` 新增 `--remove`，撤下配图时删除文件和私有归档里对应的 `image_sources` 条目，同步公开记录；图片仍被页面引用时拒绝执行，文章因此不再有图时可用 `--image-note` 写明原因。此前撤图需手改归档 YAML。术语：按标题规则中“约定俗成的英文术语保留原文”，正文、摘要与图片 alt 中的“KV 缓存”“提示缓存”统一为 KV Cache、Prompt Caching，共 8 处、5 篇，更新 `lastmod`；与 10-27 的 Agent 术语统一一样属于机械替换，逐处核对上下文（无引用块、无引用标题），未另走 reviewer。其他疑似硬译的术语（技能、评分器、断点、长程等）列给用户确认，暂未改动。
- 术语按用户确认统一：指 Agent Skill 的“技能”改为 Skill（31 处，含 1 篇专题页；指人的技能、引用的原文标题和代码块里的用户原话保留），“持续 AI”改为 Continuous AI，Manus 一文的“响应预填充”改为 response prefill（原文中文版用“响应预填充”，站内其余 20 处写 prefill），“提示工程”改为与标签名一致的“提示词工程”（DAIR.AI 指南的中文名“提示工程指南”保留，“原文把 prompt engineering 视为……”处保留原文用语）。评分器与 agentic grader、断点、代码审查、推测解码、长程 Agent 在站内各自用法已一致，不改；轨迹（trajectory）与 trace（调用记录）分工使用。BLOG_PROMPTS.md 的写作要求记录这组统一写法。涉及正文的文章与专题页更新 `lastmod`，机械替换逐处核对上下文，未另走 reviewer。

## 2026-11-10

- 用户确认不需要 RSS（10-10 已停用）。此前只在 WORKFLOW.md 写了一句“站点不提供 RSS”，一次界面评估仍把开启 RSS 列为建议；规则改写到 AGENTS.md“构建与展示”，并在 `config.yaml` 的 `disableKinds` 旁加注释。
- 界面调整，起因是用户认为站点不够好看，按评估后确认的方案实施：
  - 文章列表（首页、栏目、标签详情）改为 720px 列表加 220px 右栏，右栏列出阅读专题和主题分组及篇数，首页原来的“按主题浏览”横条并入右栏。10-27 去掉的是面向新读者的引导语，这次把专题作为常驻入口放回首屏；放在右栏而不是列表上方，是为了不把最新文章往下推。文章页目录栏同为 220px，版心由 1248px 改为 1216px。
  - 归档改为单行索引（日期、标题、文章类型），不再显示阅读时长和标签。
  - 标题改用衬线字体栈（思源宋体、Noto Serif CJK、macOS 的 Songti SC）；Windows 没有合适的宋体，仍显示无衬线。正文字体不变。把 `site.css` 里的 `--display` 改为 `var(--sans)` 即可关闭。
  - 字号收敛为 8 级变量、圆角 3 级，链接和按钮加颜色过渡；侧栏当前项加底色；文章类型前用圆点区分原创、视频笔记和解读。
  - 文章页：图注显示为正体并居中（Markdown 仍写斜体，检查规则不变）；表格由 render hook 包一层带边框、可横向滚动的容器并撑满正文栏；图片加白底、细边框和圆角，深色主题下压暗；深色主题里 diff 增删行改为半透明底色；“专题下一篇”改为带底色的卡片。
  - 侧栏的主题切换改为图标按钮。评估时建议过在侧栏列出 7 个专题，因为列表页右栏已经列出而没有做。
  - 分享图：有位图配图的文章用首张配图合成 `share/<slug>.jpg`，其余页面仍用原来的 `site-card.png`。卡片上不写标题，因为渲染中文标题需要在仓库里放一份中文字体；`check_site.py` 开始检查分享图地址指向的文件存在。
- 云端会话也直接推 `main`。这类会话的环境默认分配一个 `claude/...` 分支并要求只推该分支，与“不新建分支”冲突；界面调整那次先推了分支，等用户确认后才进 `main`。用户确认以后不必再问，规则写入 AGENTS.md“提交”。云端会话没有删除远端分支的权限（推送删除被拒绝，返回 403），那次遗留的分支由用户自行删除。
- 默认分享图 `static/site-card.png` 重绘，与新界面和文章分享卡片一致：纸色底、站点图标、衬线站名、站点简介和底部的站点地址；原图是深色像素风。它和 `assets/share/base.png` 都是用 Pillow 加 Noto Serif / Sans CJK 一次性绘制的，仓库里不保留绘制脚本；站名、简介（`homeInfoParams.Content`）或站点地址变化时需要重画。

## 2026-12-01

- 列表分页（首页、栏目、标签详情）原来只有“上一页 / 下一页”，跳到远处要逐页翻。先改成页码导航（首末页、当前页前后两页、省略号），用户认为占位置、效率不高，同日改为输入页码跳转：两端仍是上一页、下一页，中间的“第 N / M 页”里 N 是输入框，输入页码后按回车或离开输入框（点击别处、Tab）即跳转，只有 Esc 取消并恢复当前页码，超出范围跳到首页或末页，清空或输入当前页不跳转；切换到其他窗口不算离开。输入框按三位数定宽（最初按总页数位数定宽，总页数为个位数时放不下两位数；最初失焦会恢复原页码，用户认为不合理，均于同日修正）；各页地址由模板写进 `data-pages`，脚本不拼接路径；没有 JavaScript 时显示原来的纯文本。列表第 2 页起 `<title>` 带页码（如“最新文章 · 第 3 页”），浏览器标签和历史记录可以区分。取分页器的逻辑抽成 `layouts/partials/list_pager.html`，canonical 与标题共用，保证与列表渲染用同一个集合。
- 浏览导航，按用户从建议中选定的 5 项实施（键盘左右键翻页按用户意见不做）：
  - 旧的 `/posts/` 与首页列出同样的文章，却显示英文标题 “posts”，每篇文章顶部的“← 全部文章”都指向它。新增 `content/posts/_index.md`（不进 sitemap）与 `layouts/posts/legacy-posts.html`，`/posts/` 及其分页跳转到首页的对应分页；返回链接改指首页。
  - 返回链接由 `site.js` 按来源改写：从站内列表（首页、栏目、标签的任一分页）、归档（含筛选参数）、搜索结果、专题或学习清单进入文章时，指回原页面并改写为“返回列表／归档／搜索结果／专题／学习清单”；直接打开或从另一篇文章进入时仍回首页。只用 `document.referrer`，浏览器不保存状态。
  - 文末新增按时间相邻的“较早一篇／较新一篇”，顺序与归档一致；专题导航在“第 N / M 篇”前加“← 上一篇”。`check_site.py` 核对专题上一篇、相邻文章是时间上最近的一篇（同一时间的文章可在任一侧），以及 `/posts/` 的跳转。
  - 每页由 10 篇改为 20 篇：首页 11 页变 6 页，阅读与解读 9 页变 5 页，标签详情最多 2 页。原来第 7 页以后的分页地址不再存在。
  - 归档页加栏目筛选（全部 / 研究与实践 / 阅读与解读 / 视频笔记，附篇数），筛选后隐藏没有文章的年份并重算各年篇数，选择写入 `?category=` 便于链接；没有 JavaScript 时不显示筛选，列出全部。

## 2026-12-10

- 复查 Antigravity CLI 编排一文（当天发布）：正文用自编的例子代替了原文案例（如“批量升级依赖”“批量替换 API”，原文是 Redis 验证码、领券重复领取、结算后端硬编码作弊等），漏掉了 Orchestrator 的缓存成本账、/boost 不退回一号的理由、/teamwork 的防作弊设计，也没有写作者对 Codex 与 Claude Code 的判断；图 2 画的防作弊流程在正文没有对应。11-05 修订 Pando 与 hillclimbing 两篇时已改为“以原文案例为主体，删去自拟假设例子”，但只写在提交信息里，没有进入写作标准，因此重犯。改动：BLOG_PROMPTS.md“写作要求”新增“举例优先用原文案例”，发布前检查加对应建议项；按用户确认重写该文（恢复原文案例，补缓存成本、防作弊与选型表，标题改为作者的选型原则，新增 /boost 原图，两张表格截图改写为正文表格），经独立 reviewer 审校；加入 Coding Agent 阅读路径“再看产品和工作流”，专题页同步篇数与说明。
- 全站复查后按用户确认做三项调整，各经独立 reviewer 审校：
  - 子 Agent 合并一文（10-27 发布）原以自编的“报价助手”案例为主体，按“举例优先用原文案例”重写为原文的案例（康威定律式的团队子 Agent、五层方案对单循环、按上下文拆分、示例客服 Agent 跳过物流专员），补“合并后放在哪里”表格；删去自绘 SVG，改用原文三张图，其中两张取自 GIF：所选帧须是动画完成后停留的那一帧，GIF 末帧可能已回到初始状态（第一版图 3 因此用错帧）。
  - 新增“多 Agent 协作”阅读路径（`/topics/multi-agent`，3 组 8 篇），回答什么时候拆、怎样交接、怎样整合与验收、何时并回一个；专题索引同步。
  - 蚂蚁开源两篇（`llm-open-source-2-landscape`、`llm-open-source-development`）去掉 `agentic-coding` 标签：两篇讲开源生态全景与项目统计，AI Coding 只是其中一类项目、各占一两段，挂这个标签会让相关文章推荐偏向 Coding Agent 文章；只改标签，`lastmod` 不变。
- 处理不在任何专题里的文章（新增“多 Agent 协作”后还剩 28 篇），按用户要求逐篇归入或说明不归入，经独立 reviewer 审校：
  - 新建“基础设施与扩展”（`/topics/infrastructure`，7 篇，含与课程目录共用的 Stanford Week 5）和“行业观察”（`/topics/industry`，12 篇，含与 Harness 路径共用的 OpenAI Harness 实验）两条路径。
  - Coding Agent 路径加入 Kilo 扩展重写、Claude Code 的 HTML 输出、Astra 建筑可视化三篇；Context Engineering 路径第一组开头加入 Claude 提示词最佳实践。
  - 有 7 篇不进专题：`build-blog-tips`、`init-mac`、`ai-coding-tools`（个人工具与环境配置）、`building-high-talent-density-teams`、`communication-strategy-direct-narrative`（招聘与沟通，与 AI 工程无关）、`prompt-engineering-guide`（资料入口，篇幅短，路径里已有提示词最佳实践）、`a-philosophy-of-software-design`（书籍导读，没有能接上的路径）。以后新增同类主题的文章时再考虑。

## 2026-12-11

- 扩写两篇偏短的旧文，各经独立 reviewer 审校：
  - Uber Arm 迁移一文改以两篇原文的过程和数字为主体：Makisu 依赖链与 Bazel 重建顺序、双架构原生构建的收益与成本、放置约束与自动退回 x86、monorepo 优先与镜像清理、四种检查手段、分批迁移与目标状态系统，标题改为点出循环依赖和 2800 多个服务。第一篇的三张原图托管在 blog.uber-cdn.com，云端环境经代理无法访问，图片地址仍保留在私有归档；新增一张本文绘制的 SVG，只依据正文画出构建栈依赖和分布式构建流水线。
  - Prompt Engineering Guide 一文原来只有首页导言可依据。补档中文版简介部分的五个页面（基本概念、模型设置、提示词要素、通用技巧、示例）和两页英文原文，列入主记录的 `related_sources`；正文按四种要素整理前后对照示例和参数建议，并列出中文版三处与英文不符的译文。这篇仍不进专题：Context Engineering 路径已有提示词最佳实践作为入口，这份指南的示例基于 gpt-3.5-turbo，更适合按需查阅。
- 改写三篇仍以自拟示例为主的外部文章，改用原文自己的案例和数字，各经独立 reviewer 审校：
  - Eugene Yan 产品评估一文按原文三步法重写（二元标签与失败样本、每个维度一个评估器与 Kappa 校准、样本量与置信区间算例），原标题不符合“来源：要点”格式，一并改写。
  - Google 行为评估一文改以原文的考试类比、宏观与微观评估对照表、天气查询断言代码和 2% 的例子为主体。
  - Astra 建筑可视化一文按原文阶段重写（平面图、几何与近景渲染、镜头导览、Unreal 漫游、故事板，以及 HELIOS 与 AURELION-07 的自查），用三张原图（概念平面图、水槽近景、实体模式视图）替换原先本文绘制的流程图。
- 继续把自拟示例换成原文自己的材料，各经独立 reviewer 审校：
  - OpenAI Habitat 一文删去整理者构造的请求时间线和“100 个进程×20 条连接”估算，改以原文的案例和数字为主体（客户端库发布协调引发的故障、Statsig 配置解析、LIFO 连接复用造成的亚稳态故障、Envoy 汇聚连接、Rust 改写），标题里的“存储库”改为“存储客户端库”以免误读为代码仓库。原页面的 6 张图是互动动画、没有图片文件，无头浏览器遇到 Cloudflare 验证页无法截图；从普通请求取得的页面 HTML 中补出各图的文字和示例数字写入私有归档，并据此重绘 3 张图。
  - GPT-6 Astra 指令整理一文删去自拟的“月度数据报告”场景，改用原文的 Postgres 迁移 Skill 描述、AGENTS.md 读文档写法和本地测试授权示例。
  - Anthropic Agent 评估指南的图 2 从本文绘制换成原图；原图曲线的单次成功率约 73%，与正文 75% 的算例略有出入，图注写明。

## 2026-12-22

- 全库审阅后，按用户确认重构检查脚本并清理残留，页面内容不变：
  - 起因：`check_content.py` 用正则解析 Markdown，引用式图片（`![][x]`）和换行书写的 `<img>` 不受 alt、图注与 `image_sources` 检查，引用式链接也能写死 `/blog/`。当时没有文章用到这些写法。
  - 配图、图注、视频链接与 PDF 改在 Hugo 生成的 HTML 上检查（新增 `check_articles.py`），测试也用站点自己的渲染钩子生成页面；读取文章、来源记录和设置的代码集中到 `content_model.py`，每个文件只读一次，`check_content.py` 不再兼作其他脚本的公共库，构建后也不再重跑一遍源文件检查。在仓库副本中注入 31 类错误与旧版对照，新版全部报出。
  - `author`、`isCJKLanguage`、`showToc` 在 105 篇文章中完全相同，移到 `config.yaml`；删去不起作用的 `hideMeta`，以及没有页面使用的 `cover`、`images`、`canonicalURL`、`searchHidden`、`hiddenInHomeList`、`hideSummary`、`disableAnchoredHeadings`。属于格式调整，`lastmod` 不变。
  - 专题页正文的篇数改用 `reading_path_count` shortcode；篇数与专题短名集中由 `reading_path_index.html` 计算。
  - `site.js` 按功能拆成 `assets/js/site/` 下的模块，由 Hugo 打包成一个文件；返回链接、归档筛选和页码跳转新增测试。
  - `new_post.py` 固定 `defuddle` 版本；删除已不使用的 Fuse.js 许可文件和 4 个 CSS 变量；本文件由表格改为按日期分节。
- 同日按用户“全部按你的想法做完”的授权，重做内容结构、界面和文档：
  - 定位：站点从按时间排列的文章流改为知识库。新增概念页（`content/concepts/`），综合多篇来源的共识、分歧和选择条件；首批四页是上下文压缩、Prompt Caching、子 Agent、评估器校准，经独立 reviewer 对照所引的 26 篇文章审校，修正 4 个阻塞问题。
  - 个人意见：新增 `takeaway`（我的一句话），只由用户填写。15 篇原来未标记的解读和视频笔记改为 `pending`，有来源的文章从此必须有 `learning_status`，“未标记”分组取消。已标 `done` 的文章不变。
  - 篇幅：以后默认先写 300-600 字的卡片，机制值得展开时才写长文；旧文不改。
  - 文件：105 篇文章各成一个文件夹，正文、来源记录（`source.md`、`source-<name>.md`）和配图放在一起，取代 `content/posts/*.md`、`sources/orig/`、`sources/video/`、`static/images/`。公开的 `source.md` 成为元信息的唯一版本，不再从私有归档同步，删去 `source_record.py`；`add_image.py` 也只写公开记录。文章网址不变；配图的旧地址 `/blog/images/...` 不再存在。
  - 来源标签（`anthropic` 等 7 个）改为自动生成的 `/sources/`，原标签地址跳转过去；机构按 `data/publishers.json` 的域名识别。`视频笔记`、`博客推荐` 旧标签改为 `aliases` 跳转到栏目，删去相应的兼容模板。`/posts/` 恢复为全部文章的列表，首页旧分页地址跳转到它。
  - `description` 与 `summary` 内容重复，文章只留 `summary`，并显示在文章开头。74 篇手写的“原文”一节删去，由文章旁的来源栏代替；两篇含补档说明的改为“来源说明”。以上属于格式和元信息调整，文章 `lastmod` 不变。
  - 界面：左侧栏改为顶部导航；首页依次是搜索、概念、最近文章和待学习；`/` 在任何页面打开搜索框；文章旁显示来源、相关概念和所在专题，图注移到边栏；悬停站内链接显示摘要；文末增加“提到这篇的文章”；列表加缩略图。专注阅读模式随侧栏取消。
  - 文档：WORKFLOW.md 与 BLOG_PROMPTS.md 拆成 `docs/site.md`、`docs/writing-style.md` 和 `.agents/skills/` 下四个 Skill，`.claude/skills` 链接到同一目录；失败记录和常读来源移到 `docs/`。
  - 审校发现 `setup_git_identity.sh` 只配置本仓库，`static/pdfs` 仍继承云环境的全局邮箱；脚本改为同时配置已存在的 `blog-pdfs` 和 `blog-sources` 克隆。`check_content.py` 新增：已发布文章的 `lastmod` 不得晚于当前时间。
  - `docs/reviews/2026-09-21-blog-audit.json` 原打算删除，查看后发现它有 Markdown 版没有的逐篇审查依据，保留。
- 同日按用户反馈统一各页版式。逐页截图并测量后发现：索引页有三种栏宽（来源和学习清单右侧留空，标签、归档、专题占满全宽），分组标题有五种字号和线条，首页标题小于其他页，日期有 `2026.12.10`、`2026-06-05` 和 `12.10` 三种写法，归档、标签和栏目页没有导航高亮。
  - 改为两种版式、一套分组标题和两种条目，规则写入 `docs/site.md` 的“页面版式”。来源页右侧增加固定的来源目录，学习清单的操作说明移到侧栏。
  - 概念和专题共用一种卡片，专题卡片不再列阶段名；专题页标题用短名（`Coding Agent`），并补上类型、篇数和更新日期，`title` 不变。搜索结果的类型名改为与文章列表一致。
  - 修改过程中专题页一度缺少标题而检查没有报错，`check_site.py` 新增“每页恰好一个 h1”。
- 同日再次审阅后，用户确认处理搜索、概念页、旧文开头和站内链接；`takeaway` 留给以后的文章，旧文不再提醒填写：
  - 搜索：`子agent`、`提示词缓存`、`多智能体` 原来找不到结果。现在忽略空格和连字符，并用一张小的同义词表处理中英文叫法；仍不做模糊匹配。标题锚点的“#”改由样式绘制，不再进入搜索索引。
  - 新增三页概念页：Skill、Agent 的权限与隔离、代码编辑。
  - 42 篇外部文章的开头改为第一句交代作者、时间、原文和主张，其余正文不变；顺带补站内链接。写法已写入 `writing-style.md`。
