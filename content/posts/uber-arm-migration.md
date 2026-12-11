---
date: '2025-04-13T13:58:21+08:00'
lastmod: '2026-12-11T11:55:59+08:00'
title: "Uber 的 Arm 迁移：先拆开构建栈的循环依赖，再分批迁移 2,800 多个 Go 服务"
summary: "为了在 Arm 上构建第一个服务，Uber 先用 Bazel 依次重建主机代理、Odin、Buildkite 和 Makisu，再靠双架构原生构建、按架构放置和自动回退，把 2,800 多个无状态 Go 服务分批迁到 Arm。本文按原文顺序梳理每一步解决的问题和付出的代价。"
description: "解读 Uber 两篇 Arm 迁移文章：构建栈引导、双架构原生构建、仓库与镜像清理、四种检查手段和目标状态驱动的分批迁移。"
tags: ["arm", "架构迁移", "uber"]
categories: ["好文分享"]
author: "Qian"
isCJKLanguage: true
showToc: true
learning_status: done
---

2023 年 2 月，Uber 开始把业务从自建机房迁到 Oracle Cloud Infrastructure（OCI）和 Google Cloud，同时决定在以 x86 为主的机群里加入 Arm 主机，目的是降低成本、提高性价比，并在供应链不确定时保留硬件选择。OCI 采用 Ampere 的 Arm 处理器，能效高，同样的机房面积能放下更多算力；原文说这部分节省会直接体现在 Uber 拿到的性价比上，Uber 也把它算作零排放目标的一步。

Uber 用两篇文章记录了这次迁移：[第一篇](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-bootstrapping-infrastructure/)讲怎样让第一个服务在 Arm 上构建和运行，[第二篇](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-transitioning-to-a-multi-architecture-environment/)讲怎样推广到几千个服务。到第二篇发布的 2025 年 2 月，超过 2,800 个无状态 Go 服务已经迁到 Arm 主机，OCI 上将近 20% 的容量从 x86 换成了 Ampere A1、A2 处理器，期间没有严重事故。原文把工作分成七个阶段：主机、构建、平台、SKU 评估、负载、迁移准备和迁移，大体按顺序推进，部分阶段并行。下面按这条线看每一步卡在哪里。

## 构建一个服务，牵出整条构建栈

起点目标很小：为一个服务构建 Arm 版本，用现有发布平台部署到 Arm 主机。第一步是做 Arm 主机镜像，操作系统、内核和主机级软件都要重新构建和验证。

接着卡在镜像构建器上。Uber 多年来用 Makisu 构建容器镜像，它跑在集中的 Buildkite 流水线里，速度快，针对单一架构的构建做了优化，但不能交叉编译出 Arm 镜像。5,000 多个服务的构建流程和 Makisu 绑在一起，不少还有依赖 Makisu 构建流程的自定义步骤，换掉 Makisu 的工作量太大。

Uber 决定保留 Makisu：先造一个 Arm 版 Makisu，再用它构建其他服务。造 Arm 版 Makisu 用的是 Bazel，它借助容器镜像规则 rules_oci（名字里的 OCI 指开放容器标准 Open Container Initiative，不是前文的 Oracle 云），可以在一种架构的主机上为另一种架构构建镜像；Uber 的语言 monorepo 本来就用 Bazel，现成的经验和工具都能用上。

麻烦在于 Makisu 运行在 CI 系统 Buildkite 上，Buildkite 运行在有状态平台 Odin 上，Odin 又依赖部署在每台主机上的日志、指标、网络等主机代理，而这些组件的镜像原来都由 Makisu 构建。Makisu 要在 Arm 上运行，它下面的三层得先有 Arm 版本。Uber 只能按依赖顺序，把它们逐层改成用 Bazel 构建：先是主机代理，然后是 Odin 的组件、Buildkite，最后是 Makisu 本身。

![左侧是构建栈的依赖：Makisu 运行在 Buildkite 上，Buildkite 运行在 Odin 上，Odin 依赖主机代理，虚线表示下面三层的镜像原来都由 Makisu 构建；编号表示改用 Bazel 重建的顺序，主机代理最先，Makisu 最后。右侧是分布式构建流水线：一次构建分发到 x86 和 Arm 主机，各自用 Makisu 原生构建，最后借助多架构 manifest 合成一个多架构镜像，同一个镜像 tag 可部署到两种主机。](/images/uber-arm-migration/build-stack-bootstrap.svg)

*图 1：本文绘制，依据 [Adopting Arm at Scale: Bootstrapping Infrastructure](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-bootstrapping-infrastructure/) 的正文整理；原文 Figure 2、3 的图题对应这两部分，整理时图片地址无法访问，本图没有参照原图。左侧虚线就是循环所在：Makisu 依赖的三层，镜像都由 Makisu 自己构建。*

## 双份原生构建换来同一个镜像 tag

Makisu 和整套 Buildkite 都能在 Arm 主机上运行以后，Uber 把镜像构建改成分布式流水线（图 1 右侧）：一次构建分发到 x86 和 Arm 主机，两边各自用 Makisu 原生构建，最后一步借助多架构 manifest，把两个镜像合成一个多架构镜像。

原文列出了这样做的三个好处：不用把每个服务的镜像构建从 Makisu 迁到 Bazel；不能交叉编译的负载也能构建；省掉交叉编译的开销，构建时间能守住构建延迟 SLA。代价也写得明确：每个镜像要构建两次，按写作时每周 40 万次以上的镜像构建量，新增成本很快变得可观。Uber 的判断是，迁到 Arm 的单位经济收益仍然覆盖这笔开销。同一个镜像 tag 能部署到两种架构，后面的渐进迁移就建立在这一点上。

平台这边，无状态和有状态平台都加了按架构放置的约束，可以逐个服务决定跑在哪种架构上。平台还内置了一道保护：如果某个服务部署了只含单一架构的镜像，平台自动撤掉 Arm 放置约束，让服务退回 x86。有了这两样，第一批服务完成了在 Arm 主机上的构建、调度和运行。

我的理解是，这道保护针对的是两件事分开决定的情况：服务跑在哪种架构由迁移计划决定，镜像含有哪些架构由每次构建决定。如果一次构建只产出 x86 镜像，已经放到 Arm 上的服务就没有可运行的版本，退回 x86 让这类错误变成一次自动回退。原文没有讲这道保护的设计动机。

## 推广到几千个服务：先清理仓库和镜像

第二篇从几个服务跑通讲起。全平台有 5,000 多个服务，大多来自三个语言 monorepo，按 CPU 分配量算，Go 占 60%，Java 占 20%，Web 占 10%，其余分散在大量独立的小仓库里。monorepo 都用 Bazel 构建，结构统一，比较好迁；小仓库各有自定义工具链，适配费时。Uber 先做 monorepo，只为关键的小仓库服务开例外，避免被零散的工作拖住。

源码层面，monorepo 的所有依赖都要有 Linux Arm 版本。Bazel 从内部 JFrog Artifactory 拉取的仓库依赖要先准备好；C++ 依赖用擅长交叉编译的 Zig CC 编译，Uber 为它写了 Bazel 封装 hermetic_cc_toolchain，放进构建工具链。做完这些，Arm 就成了构建系统里的一个普通目标。

镜像层面，开始大批量构建后冒出一批旧依赖。一些服务用的基础镜像只有单一架构，要换成多架构版本；一些服务依赖从没为 Arm 构建过的 Debian 包，只能逐个重新构建或替换。原文说这部分工作相当耗时，但省不掉。

## 四种检查分别在什么时候起作用

服务能构建出多架构镜像以后，还要确认它在 Arm 上行为正确、性能达标。Uber 用了四种手段：

| 手段 | 起作用的时机 | 做法 | 原文举的例子或用途 |
| --- | --- | --- | --- |
| 双架构单元测试 | 代码进入生产之前 | CI 在 x86 和 Arm 上都跑测试 | Go 语言规范允许实现使用融合浮点运算，舍入结果可能不同；测试在上线前发现了这类浮点差异 |
| 开发环境 | 写代码和调试时 | 远程开发环境 Dev Pod 增加 Arm 版本 | 工程师可以在两种架构上运行、构建和调试服务，提早接触架构差异，写出与架构无关的代码 |
| SKU 评估与压测 | 选定硬件、安排流量之前 | 自动化性能测试模拟生产条件，并和产品团队在 Arm 上做合成负载测试 | 合成负载测试暴露了受控基准里没有的差异，例如 Ampere A1 实例的性能稳定可预期，没有部分 x86 主机那种机会性突发；结果还用来决定 x86 和 Arm 主机之间怎样分配网络流量 |
| 迁移后监控 | 服务迁移之后 | 跟踪延迟、错误率、CPU 使用率和资源限流，按架构和故障域做 A/B 对比 | 服务在 Arm 上表现异常时，在小差异演变成事故前发现 |

## 迁移按三个维度分批，由目标状态系统执行

迁移沿三个维度推进：

- **按服务等级**：每个服务有表示业务关键程度的 tier，先迁关键度低的。每迁完一个 tier 的一大批服务，做一次生产就绪评审，决定这个 tier 能否全部迁移、下一个 tier 能否开始。
- **先非生产后生产**：先迁服务的非生产环境，没有问题再迁生产环境。
- **按可用区**：一次一个可用区，出现重大事故时可以故障切换，或把流量从这个可用区排空。

每次部署都会自动触发测试，持续监控检查迁移后的表现；一旦有告警或 SLA 下降，迁移自动回退，整个过程不需要人工盯着。

几千个服务靠人工迁移既慢又容易出错，Uber 为此做了一个目标状态驱动的系统。它读取一份高层计划，计划写明哪些服务、在哪些可用区迁移；一个用 Cadence workflow 实现的协调循环在每一步决定移动哪些服务，以小批次执行，不做一次性切换。

![目标状态驱动的迁移系统：高层计划按服务等级、服务类型、环境和可用区选出服务，协调计划后，在可用区 1 把 Go 服务从 x86 域迁到 Arm 域，可用区 2 暂不变化。](/images/uber-arm-migration/goal-state-adoption.png)

*图 2：原图，来源：[Adopting Arm at Scale: Transitioning to a Multi-Architecture Environment](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-transitioning-to-a-multi-architecture-environment/) Figure 1。左下的高层计划限定了这一批的范围（Tier 4–5、Go 服务、非生产、zone1），迁移只在选中的可用区发生。*

## 结果只覆盖无状态 Go 服务

开头的 2,800 多个服务都是无状态 Go 服务，Go 在 CPU 分配量里占六成。按原文的计划，Java 服务会在下一年加入；Redis、etcd、Cassandra、MySQL、M3 这类有状态负载，以及批处理和机器学习任务，是之后要处理的更复杂的部分。

我的理解是，两篇文章可以按四个问题来读：一个服务能否在 Arm 上构建和部署，几千个服务的依赖能否产出 Arm 版本，服务在 Arm 上是否行为正确、性能达标，迁移出问题时能否自动回退。前两个问题靠拆开构建栈、清理多年积累的旧依赖来回答，后两个靠测试、监控和分批推进来回答。原文明确列为取舍的只有双份构建：构建成本翻倍，Uber 的理由是迁到 Arm 的单位经济收益仍然划算，同时不必改动各服务的构建方式，同一个镜像 tag 也能在两种架构之间渐进切换。

## 延伸阅读

- [Adopting Arm at Scale: Bootstrapping Infrastructure — Uber](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-bootstrapping-infrastructure/)
- [Adopting Arm at Scale: Transitioning to a Multi-Architecture Environment — Uber](https://www.uber.com/kr/en/blog/adopting-arm-at-scale-transitioning-to-a-multi-architecture-environment/)
