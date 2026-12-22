# 决策记录

按时间记录仍影响现行做法的决策。当前规则以 [AGENTS.md](../AGENTS.md)、[docs/site.md](site.md) 和 `.agents/skills/` 为准（12-22 之前的记录提到的 WORKFLOW.md 与 BLOG_PROMPTS.md 已拆入这些文件和 writing-style.md）；这里只说明来由，不作为操作依据。新记录写在文末对应日期的标题下。

已被后来的决策取代的记录，以及不影响现行规则的一次性操作，移到 [decisions-archive.md](decisions-archive.md)，内容不改。

## 2026-03-20

- 建立发布流程：知识管理型博客，外部文章先归档原文再写解读，`inbox.md` 作为待发布队列。

## 2026-09-17

- 站点只按桌面显示验收，不做手机适配。

## 2026-09-21

- 全站 87 篇文章审查与重写，记录见 [reviews/2026-09-21-blog-audit.md](reviews/2026-09-21-blog-audit.md)。同日用自建模板替换 PaperMod 主题。

## 2026-09-23

- 学习清单采用独立页面方案（C 方案），原型保留在 [`codex/learning-list-prototype` 分支](https://github.com/QianKuang8/blog/tree/codex/learning-list-prototype/prototypes/learning-list)。按用户明确确认，将当时全部 76 篇非视频文章（69 篇好文分享、7 篇原创文章）初始化为 `done`，14 篇视频文章保持未标记；这次初始化不作为后续新文章自动标记的依据。

## 2026-10-10

- 外部文章全文（70 篇）与 `sources/nlm/` 历史摘要（24 份）迁到私有仓库 `blog-sources`；公开的 `sources/orig/` 只保留元信息，新增 `scripts/source_record.py` 生成。迁移前的全文仍存在于本仓库 git 历史中。

## 2026-10-19

- 正文位图改为构建时生成 WebP 显示版本（720 与 1440 宽），图片链接到原图：`static/images` 同时挂载为 assets 供渲染钩子处理，原图文件不改动；产物检查同时核对 `srcset` 中的每个候选文件。当时 9 篇配图文章的位图下载量从约 5.9 MB 降到约 1 MB（2x）。

## 2026-10-20

- 统一旧图注：文章解读与视频笔记的图注一律以“图 N：”加标注（原图、原页面图表截图、局部截取、重绘、本文绘制）开头并按顺序编号，`check_content.py` 同步检查。改写了 9 段旧图注，并把 6 处“原文配图”改为“原图”；更正 Cognition 与 GLM 两张重绘图的来源说明，二者原文另有同主题示意图。

## 2026-10-26

- 来源记录统一 `author` 与 `published_at`，文章标题下方显示原文、原书或原视频的标题、作者与发布日期，`check_content.py` 要求每条记录写明 `published_at`（可为 `null`），`check_site.py` 核对每篇有来源记录的文章只链接一次原文。补录 60 条缺失日期：defuddle 元数据、原页面元数据（微信 `create_time`、YouTube、Uber、z.ai 等）与归档正文；3 篇知乎文章无法访问原页，按“编辑于”日期与正文事件只记录到月；`llm-oss-landscape` 与 Prompt Engineering Guide 为持续更新的仓库或网站，记为 `null`。更正 `unrolling-codex-agent-loop` 误记的剪藏日期（原文为 2026-01-23）。
- 文风规则：BLOG_PROMPTS.md 新增“避免的表达”，`check_content.py` 对文章、专题页和专题推荐理由拒绝“真正”“接成／接回／连成”、每篇超过 1 处“不是……而是”、超过 3 处“边界”，以及“把…接成／连起来／变成”式标题（代码、引用块、链接文字和“直接成本”“模块边界”等常用词组不计）；限定语每千字超过 6 次只提示。44 篇文章据此修订，10 篇改标题，13 篇精简限定语并对照原文；4 个独立 reviewer 审校后返修，同时更正 2 处归因：Week 9 的内外双层循环出自 Kauderer-Abrams 本人，agentic-coding-boundary 中模型模仿补丁写法的判断来自作者对训练语料的推理。
- 工程加固：CI 用 `actions/cache` 缓存 `resources/_gen`（键含 Hugo 版本与图片、`assets/`、图片渲染钩子、配置的哈希），本地冷构建约 36 秒、复用缓存约 4 秒；只改 `docs/**` 与根目录 `*.md` 的提交不触发部署。`check_content.py` 新增两项：专题页 `date`/`lastmod` 不得晚于当前时间（此前未来的 `lastmod` 让 Hugo 跳过专题页，构建只报 “File is nil”）；本地克隆了私有归档时，公开来源记录须与归档 frontmatter 逐字一致（书籍记录除外），`public_record` 移入 `check_content.py` 供 `source_record.py` 共用。站点 `languageCode` 设为 `zh-CN`，`<html lang>` 与 JSON-LD `inLanguage` 随之改为 `zh-CN`，`check_site.py` 核对每页的 `lang`。
- 写作工具：`scripts/new_post.py <slug> <url>` 调用 defuddle（`npx defuddle parse --json --md`），一次写出私有全文、公开来源记录（复用 `public_record`）和 `draft: true` 的文章草稿；作者在 defuddle 为空时依次取 `author` meta 和 schema.org，发布日期取页面自身的日期，缺失项不猜测，写成 `null` 或省略并在输出中提示，可用 `--published`、`--author` 补上；不覆盖已有文件，不做任何提交。`scripts/lastmod_reminder.py` 由 `scripts/hooks/pre-commit` 调用（每个克隆执行一次 `git config core.hooksPath scripts/hooks`）：暂存的文章或专题页改了标题、摘要、描述或正文而 `lastmod` 未变时提示，只改标签、栏目、状态或空白不提示，从不阻止提交。
- 搜索按“找出文章转发给别人”的用途简化，不做引擎评估：移除 Fuse.js 模糊匹配（原来多个不相邻的词，如“cursor apply”“评估器 误报”，搜不到结果），改为按空格拆分、每个词都须出现，按命中位置排序（标题 > 原文标题 > 标签 > 摘要 > 正文，同级新文章在前）。搜索索引增加来源记录的原文标题与链接，可用英文原题找到解读；每条结果提供“复制原文”（原文标题 + 原文链接，仅有来源记录的文章）和“复制本文”（本文标题 + 本文链接）。用户说明本站主要给自己看，分享时更常发原文链接。`check_site.py` 核对索引中每篇文章的 `source_url` 与其来源记录一致。
- 复制按钮从搜索结果移到文章页，改为小图标：元信息行末的链接图标复制“本文标题 本文链接”，“原文 / 原书 / 原视频”行末的复制图标复制原文的标题和链接；默认灰色、悬停变为强调色，复制后短暂显示对勾，悬停提示说明用途。搜索结果恢复为只做检索，索引去掉 `source_url`，保留 `source_title` 供按原题搜索。`check_site.py` 核对每篇文章复制按钮的内容。

## 2026-10-27

- 清理公开仓库历史中的第三方全文：2026-04 至 10-10 之间，`sources/orig/` 存过 70 篇外部文章的全文（约 135 万字符），`sources/nlm/` 与更早的 `sources/*.nlm.md` 存过 24 份 NotebookLM 英文摘要。用 `git filter-repo` 改写全部 152 个提交：每个历史版本的 `sources/orig/*.md` 只保留 frontmatter（书籍证据记录保持原样），删去全部 NotebookLM 摘要；保留空提交，作者、日期和提交信息不变，最新提交的文件树逐字节相同，然后强制推送 `main`。改写后所有提交哈希都已改变，其他机器上的克隆需要 `git fetch` 后 `git reset --hard origin/main`。两个已合并的旧分支 `claude/*` 和 `refs/notes/ai` 的推送被会话权限拦下，仍指向旧历史；关闭未合并的 PR #2 的 `refs/pull/2/head` 只能由 GitHub 支持删除，需同时请求清除旧提交的缓存。
- 配图灯箱：点击文章配图不再跳转到图片文件，而是在文章上方用原生 `<dialog>` 显示原图，按屏幕大小缩放（不放大小图，SVG 按自身尺寸），背景变暗、页面不能滚动；按 Esc 或点击任意处关闭，回到原来的阅读位置；按住 Cmd/Ctrl 点击仍在新标签页打开原图；不支持 `<dialog>` 的浏览器保留原来的链接跳转。站点的 `scrollbar-gutter: stable` 让打开时版面不跳动，但右侧预留的滚动条窄条点击不会关闭灯箱。
- 提交身份：6 条提交的邮箱被 GitHub 关联到 `Desmond-Kuang`；将这 6 条提交的 author 与 committer 统一修正为 `QianKuang8 <71264725+QianKuang8@users.noreply.github.com>`，保留所有历史文件树、提交信息和日期。连同后续提交共 48 条 SHA 改变，3 条受影响提交的旧签名无法沿用，已移除；操作前在仓库外保存完整历史备份。当前云环境从全局 Git 配置继承了错误身份，初始化脚本未覆盖；新增 `scripts/setup_git_identity.sh` 设置本仓库的身份和 `user.useConfigOnly`，每个克隆首次使用、云环境初始化和提交前执行。Contributors 由 GitHub 自动统计，历史修正后等待缓存刷新。
- 标题规则：用户认为“主题：副题”本身不是问题，偏好来源在前的标题（作者、机构、产品、节目或课程名开头，冒号后写核心判断、机制或数字），不喜欢整句问题式标题。BLOG_PROMPTS.md 的“标题”改为偏好而非限制（原题很长或内容复杂时不硬改），只保留“把…接成／变成”句式的检查，不新增长度、清单等检查；审校建议项加一条“只看标题认不出来源和要点”。99 篇中 79 篇改标题：外部文章补来源，Stanford 课程统一为“MS&E 435 Week N：……”，Claude Code 团队的系列统一为“Claude Code 团队谈……”，同主题的上下文工程 5 篇、Harness Engineering 与自进化 5 篇改为可区分的标题，问题式标题改为陈述，“代理”统一为 Agent。规则同时改为只改标题保留 `lastmod`（`lastmod_reminder.py` 不再因标题提示）；本次全部改动不更新 `lastmod`，包括同步到 5 个专题页和 7 篇文章中的链接文字，以及 build-blog-tips 中描述该规则的一句。
- 术语：正文、摘要与专题推荐理由中指 LLM Agent 的“代理／智能体”统一为 Agent（“子代理”写作“子 Agent”，“编码代理”写作“Coding Agent”），涉及 7 篇文章和 `data/reading_paths.json` 中的一条推荐理由，7 篇更新 `lastmod`。保留的用法：指 proxy 的代理（网络代理、代理指标、代理变量、代理评分器）、Uber 的“主机代理”，以及链接中引用的原文标题。

## 2026-10-29

- 外部文章的标题与配图改由工具和检查兜底。起因：用较小模型新增的 Manus 组织实践一文直接用原题作标题，也没有配图。原因有四：用户请求中的“文章标题为……”被理解成指定的博客标题；标题规则只写在 BLOG_PROMPTS.md，又写着“原题本身很长……照实写”，`new_post.py` 的草稿只提示“换成中文标题”，原题是中文时等于已经满足；转载页经页面读取工具提取后，图片只剩 `【2†Image†…】` 占位符，归档照样保存；配图只是写作步骤里的半句话，“没有适合的图片不阻塞发布”，检查只核对用到的图，不过问没用的图。改动：AGENTS.md 新增“外部文章：标题与配图”（不沿用原题、用户给出的标题默认指原文标题、原文图片逐张决定、归档保留图片地址）；BLOG_PROMPTS.md 把“标题”独立成节并加改写示例；WORKFLOW.md 的单篇步骤把配图与标题列为单独的步骤；新增 `scripts/add_image.py`（按文件内容确定扩展名、不改字节，追加 `image_sources` 并同步公开记录，打印图片与图注模板）；`new_post.py` 在草稿开头列出剩余步骤和原文图片；`check_content.py` 拒绝与来源记录 `title` 相同的标题，克隆了私有归档时还拒绝没有地址的图片占位符，以及原文有图、文章无图又没有 `image_note` 的文章。Manus 一文改标题，从转载页补回 2 张正文配图（另外 4 张是转载方的推广图），并补写 Mono 的演进步骤、按风险设置的审核环节和“现在有什么需要我决定”的用法；`domain-llm-pseudo-proposition`（微博截图与二维码）和 GPT-6 Astra（装饰性封面）两篇旧文补写 `image_note`。
- 配图标准改为以可读性为目的：结构、流程、对比、数据或界面用图更快看懂时才放图，来源不限。默认顺序是原图（或截取）、原图不合适时重绘、原文没图但正文适合画图时本文绘制，也可用其他一手来源（作者或机构在其他渠道发布的同一内容、原文引用对象的原始资料），不用他人解读文章里加工过的图。不放装饰封面、文字截图、推广图和二维码。自绘图只要求 SVG 优先、在桌面正文宽度下清晰，不规定图中文字的语言、配色和字体。检查范围不变：只有原文有图而本文一张不用时才必须写 `image_note`；原文没图的文章是否值得画图，作为 reviewer 的建议项。
- 工具：`scripts/add_image.py` 新增 `--remove`，撤下配图时删除文件和私有归档里对应的 `image_sources` 条目，同步公开记录；图片仍被页面引用时拒绝执行，文章因此不再有图时可用 `--image-note` 写明原因。此前撤图需手改归档 YAML。术语：按标题规则中“约定俗成的英文术语保留原文”，正文、摘要与图片 alt 中的“KV 缓存”“提示缓存”统一为 KV Cache、Prompt Caching，共 8 处、5 篇，更新 `lastmod`；与 10-27 的 Agent 术语统一一样属于机械替换，逐处核对上下文（无引用块、无引用标题），未另走 reviewer。其他疑似硬译的术语（技能、评分器、断点、长程等）列给用户确认，暂未改动。
- 术语按用户确认统一：指 Agent Skill 的“技能”改为 Skill（31 处，含 1 篇专题页；指人的技能、引用的原文标题和代码块里的用户原话保留），“持续 AI”改为 Continuous AI，Manus 一文的“响应预填充”改为 response prefill（原文中文版用“响应预填充”，站内其余 20 处写 prefill），“提示工程”改为与标签名一致的“提示词工程”（DAIR.AI 指南的中文名“提示工程指南”保留，“原文把 prompt engineering 视为……”处保留原文用语）。评分器与 agentic grader、断点、代码审查、推测解码、长程 Agent 在站内各自用法已一致，不改；轨迹（trajectory）与 trace（调用记录）分工使用。BLOG_PROMPTS.md 的写作要求记录这组统一写法。涉及正文的文章与专题页更新 `lastmod`，机械替换逐处核对上下文，未另走 reviewer。

## 2026-11-10

- 用户确认不需要 RSS（10-10 已停用）。此前只在 WORKFLOW.md 写了一句“站点不提供 RSS”，一次界面评估仍把开启 RSS 列为建议；规则改写到 AGENTS.md“构建与展示”，并在 `config.yaml` 的 `disableKinds` 旁加注释。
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
- 处理不在任何专题里的文章（新增“多 Agent 协作”后还剩 28 篇），按用户要求逐篇归入或说明不归入，经独立 reviewer 审校：
  - 新建“基础设施与扩展”（`/topics/infrastructure`，7 篇，含与课程目录共用的 Stanford Week 5）和“行业观察”（`/topics/industry`，12 篇，含与 Harness 路径共用的 OpenAI Harness 实验）两条路径。
  - Coding Agent 路径加入 Kilo 扩展重写、Claude Code 的 HTML 输出、Astra 建筑可视化三篇；Context Engineering 路径第一组开头加入 Claude 提示词最佳实践。
  - 有 7 篇不进专题：`build-blog-tips`、`init-mac`、`ai-coding-tools`（个人工具与环境配置）、`building-high-talent-density-teams`、`communication-strategy-direct-narrative`（招聘与沟通，与 AI 工程无关）、`prompt-engineering-guide`（资料入口，篇幅短，路径里已有提示词最佳实践）、`a-philosophy-of-software-design`（书籍导读，没有能接上的路径）。以后新增同类主题的文章时再考虑。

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
- 同日按用户确认的范围继续改旧文、摘要和专题页，经独立 reviewer 审校：
  - 12 篇 4-6 月的旧解读对照归档原文重写，补回原文的案例、数字和作者的话。选的是概念页引用较多、写得又偏抽象的几篇；其余旧文等用户看过这批再定。
  - 47 篇文章的 `summary` 原来在介绍文章（“本文……”“这篇……”），改为直接写结论。`check_content.py` 新增检查，拒绝这种写法。
  - 9 个问题型专题页改为先给结论和概念页入口，再列文章，然后是相近文章的区别和连着读的对照。删去“路径怎样展开”：它和文章列表逐篇重复，其中更具体的说明并入 `data/reading_paths.json` 的推荐理由。课程目录不变。
  - `prompt-engineering-guide` 和 `ai-coding-tools` 原来没有任何文章或专题链接，分别从提示词最佳实践、上下文工程专题和 Coding Agent 专题链接过去，仍不进路径。
  - 本文件拆出归档。12-01 记录里 `/posts/` 跳转首页、返回链接默认指向首页、首页分页三项已被取代，其余仍有效。
