---
date: '2026-12-23T10:23:02+08:00'
lastmod: '2026-12-23T10:23:02+08:00'
title: '每日认知拓展阅读 001｜为什么系统变快了，监控面板却显示慢请求更多了？'
summary: "九条快请求各省 1 秒，平均首响从 3.6 秒降到 2.7 秒，慢请求在快照里的占比反而从 50% 升到 66.7%。同一条请求会被记录多少次，取决于它等了多久。"
tags: []
categories: ["原创文章"]
---

## 一、一个可能让你误判的监控指标

假设你正在负责一款 AI Agent 的性能优化。

为了了解用户体验，你设计了一个监控面板，每隔一秒，记录所有仍在等待首次响应的请求。等请求结束后，再根据最终首响时间，标记哪些属于慢请求。

某天，你发现一个令人困惑的现象。

- 平均首响时间下降了 25%。
- 每一类请求的响应速度都没有变差。
- 监控面板中，慢请求的占比却从 50% 上升到了 66.7%。

团队开始怀疑，新版本是否引入了某种隐藏的性能退化。

如果你是负责人，你会要求回滚吗？

先别急着回答。

## 二、你究竟在随机抽取什么？

我们把系统简化到只有十条请求，假设首响超过 5 秒就算慢请求。

其中九条请求各需要 2 秒，一条需要 18 秒。

如果每条请求只统计一次，慢请求占比显然是 10%。

但如果监控系统每秒记录一次所有正在等待的请求，事情就发生了变化。

九条快请求一共贡献了 9 × 2 = 18 秒的等待时间。一条慢请求也贡献了 1 × 18 = 18 秒。这里让每条请求每等待一整秒就留下 1 条记录，完整覆盖所有请求。

因此，在所有采样记录中，慢请求占了整整一半。

**一条持续时间更长的请求，天然拥有更多被观察到的机会。**

现在，我们把九条快请求的耗时优化到每条 1 秒，慢请求维持原状。拖动下面的滑块，对比按条数和按累计等待时间计算的慢请求占比。滑块按实际秒数计算，半秒也计入总时长。

<section id="wait-sampling-demo" lang="zh-CN" aria-labelledby="ws-title">
  <style>
    #wait-sampling-demo {display:grid;gap:1.15em;min-width:0;--ws-fast:var(--accent);--ws-slow:var(--video)}
    #wait-sampling-demo {margin:1.6em 0;padding:1.2em;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);font:0.93em/1.55 var(--sans);font-variant-numeric:tabular-nums}
    #wait-sampling-demo .ws-heading{font-size:1.1em;font-weight:650}
    #wait-sampling-demo input{width:100%;margin:0;accent-color:var(--accent);cursor:pointer}
    #wait-sampling-demo .text-small{color:var(--muted);font-size:0.9em}
    #wait-sampling-demo .ws-line {display:flex;justify-content:space-between;gap:.25em .75em;flex-wrap:wrap;align-items:baseline}
    #wait-sampling-demo .ws-label {display:inline-flex;align-items:center;gap:.5em}
    #wait-sampling-demo .ws-label::before {content:"";height:.75em;width:.75em;border-radius:2px;background:var(--ws-fast)}
    #wait-sampling-demo .ws-label.ws-slow::before {background:var(--ws-slow)}
    #wait-sampling-demo .ws-strip {display:flex;height:26px;overflow:hidden;border-radius:5px;margin:.48em 0}
    #wait-sampling-demo .ws-strip > div {display:grid;grid-template-columns:repeat(9,1fr);background:var(--ws-fast);width:90%}
    #wait-sampling-demo .ws-strip > div > i {background:linear-gradient(to right,transparent calc(100% - 1.5px),var(--paper) calc(100% - 1.5px))}
    #wait-sampling-demo .ws-strip > span {flex:1;background:var(--ws-slow)}
    #wait-sampling-demo .ws-sections {display:grid;gap:1.1em}
    #wait-sampling-demo .ws-value {font-weight:500;font-size:1.13em}
    #wait-sampling-demo .ws-control {display:grid;gap:.38em}
  </style>
  <div class="ws-heading" id="ws-title">同一批请求，两种计数方式</div>
  <div class="ws-control">
    <div class="ws-line">
      <label for="ws-fast-seconds" class="ws-label">快请求首响 <output id="ws-current" for="ws-fast-seconds">2 秒</output></label>
      <span class="ws-label ws-slow">慢请求首响 18 秒</span>
    </div>
    <input type="range" id="ws-fast-seconds" min="0.5" max="5" step="0.5" value="2">
    <div class="ws-line text-small"><span>0.5 秒</span><span>5 秒</span></div>
  </div>
  <div class="ws-sections" aria-live="polite" aria-atomic="true">
    <div>
      <div class="ws-line"><span>按请求条数</span><span class="ws-value">慢请求占 10%</span></div>
      <div class="ws-strip" aria-hidden="true"><div><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><span></span></div>
      <div class="ws-line text-small"><span>快请求 9 条</span><span>慢请求 1 条</span></div>
    </div>
    <div>
      <div class="ws-line"><span>按累计等待时间</span><span class="ws-value" id="ws-ratio">慢请求占 50%</span></div>
      <div class="ws-strip" aria-hidden="true"><div id="ws-flex" style="width:50%"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><span></span></div>
      <div class="ws-line text-small"><span id="ws-fast-total">快请求 18 秒</span><span>慢请求 18 秒</span></div>
    </div>
    <div class="ws-line"><span id="ws-total">累计等待 36 秒</span><span id="ws-average">平均首响 3.6 秒</span></div>
  </div>
  <script>
    (() => {
      const root = document.getElementById("wait-sampling-demo");
      const el = id => root.querySelector("#ws-" + id);
      const control = el("fast-seconds");
      const fmt = new Intl.NumberFormat("zh-CN", {maximumFractionDigits:2});
      function show(t) {
        const fast = 9 * t, total = fast + 18;
        const pct = Math.round(18000 / total) / 10;
        el("current").textContent = t + " 秒";
        control.setAttribute("aria-valuetext", t + " 秒");
        el("flex").style.width = (100 * fast / total) + "%";
        el("ratio").textContent = "慢请求占 " + pct + "%";
        el("fast-total").textContent = "快请求 " + fast + " 秒";
        el("total").textContent = "累计等待 " + total + " 秒";
        el("average").textContent = "平均首响 " + fmt.format(total / 10) + " 秒";
      }
      control.addEventListener("input", () => show(control.valueAsNumber));
      show(control.valueAsNumber);
    })();
  </script>
</section>

把滑块从 2 秒拖到 1 秒。平均首响从 36 ÷ 10 = 3.6 秒降到 27 ÷ 10 = 2.7 秒。慢请求仍然只有一条，却占了 18 ÷ 27 ≈ 66.7% 的采样记录。

整个系统确实变快了。只是快请求越来越快地从你的视野中消失了。

## 三、概率论中隐藏的一个陷阱

这个现象称为**长度偏倚抽样（Length-biased sampling）**，它是检查悖论背后的重要机制。

假设第 i 类事件占全部事件的比例为 pᵢ，平均持续时间为 tᵢ。只要完整覆盖这些事件，按时间均匀采样且没有系统性漏采，汇总后的观测占比就可以用下面的式子估算。

**第 i 类的观测占比 ≈ pᵢ × tᵢ ÷ 所有类别的（占比 × 平均持续时间）之和。**

这个公式里，事件的持续时间悄悄变成了抽样权重。

持续时间越长，被你观察到的概率就越大。

这也是为什么增加采样频率无法从根本上消除这种偏差。即使采集了无限多的数据，你依然可能非常精确地回答了另一个问题。

布朗大学的概率论讲义通过随机时间点落入不同长度区间的数学推导，解释了这种现象。

参考：[Brown University，APMA 1655，Example 4.5 — Inspection Paradox](https://appliedmath.brown.edu/sites/default/files/APMA1655_Theory_Overall.pdf#page=53)

## 四、为什么你总觉得地铁来得特别慢？

现在把视角从软件工程切换到城市交通。

假设一个地铁站的发车间隔交替为 2 分钟和 18 分钟。

从运营公司的角度来看，平均发车间隔是 10 分钟。

如果你没有查看时刻表，随机选择一个时间到达地铁站，那么你落入哪个发车间隔的概率更大？

显然，18 分钟的间隔占据了更多时间。

你有 90% 的概率落入长间隔，只有 10% 的概率落入短间隔。

在每个间隔内均匀到达，平均要等半个间隔。短间隔里平均等 1 分钟，长间隔里平均等 9 分钟。按到站时落入各个间隔的概率加权，平均等待时间为 **0.1 × 1 + 0.9 × 9 = 8.2 分钟**。

而按照平均发车间隔除以二的直觉，你原本可能认为只需要等待 5 分钟。

**发车间隔的波动，本身就会增加乘客的平均等待时间。**

这甚至意味着，在平均发车间隔完全不变的情况下，仅仅让发车变得更加规律，就能改善乘客体验。

这个例子也有现实观测支持。

统计学作者 Allen Downey 收集了波士顿地铁红线的 70 次列车到站记录。在这份样本中，平均发车间隔为 7.8 分钟，而按照随机到站乘客的视角模拟，乘客所处的发车间隔平均达到 9.2 分钟，高出约 20%。

注意，9.2 分钟指乘客所处的完整发车间隔，并非剩余等待时间。

参考：[Allen Downey，《Probably Overthinking It》第二章](https://allendowney.github.io/ProbablyOverthinkingIt/inspection.html)

## 五、重新审视你正在做的产品

回到 Agent 监控和 Trace 分析。

假设你准备设计一个「最值得优化的问题排行榜」，你需要先决定自己究竟想解决什么问题。

| 你想回答的问题 | 合适的统计方式 |
|---|---|
| 哪类问题发生得最频繁？ | 按独立请求计数 |
| 哪类问题消耗了最多用户等待时间？ | 按累计等待时长统计 |
| 哪类问题最容易出现在实时监控中？ | 对进行中的请求采样 |
| 有多少请求的首响超过了 10 秒？ | 按完整请求计算超时比例 |

这几种统计方式可能产生完全不同的排行榜，而且都可能是正确的。

事实上，数据库领域早已在主动利用这个原理。

Oracle 的 Active Session History 每秒对活跃会话进行采样，每个活跃会话在一次采样中产生一条记录。长时间活跃的会话自然会留下更多记录，这有助于分析数据库负载。

参考：[Oracle Database 19c — V$ACTIVE_SESSION_HISTORY](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-ACTIVE_SESSION_HISTORY.html)

同一种抽样机制，用来估算事件发生频率时可能产生偏差，用来定位时间消耗时却非常有价值。

## 六、先看一个对象能出现几次

以后，当你看到一组统计数据时，可以养成一个习惯。

在分析数据之前，先问自己三个问题：

- 什么样的对象更容易进入这份数据？
- 每个对象被观察到的机会是否相等？
- 如果同一个对象能够反复出现，它出现的次数由什么决定？

你会逐渐发现，这套思维方法还能迁移到许多领域。

例如，为什么在医院某天随机调查住院患者，可能高估平均住院时长？为什么在某个时间点调查失业人群，可能更容易遇到长期失业者？为什么日常工作中最容易引起你注意的问题，未必是发生频率最高的问题？

它们都涉及一个相似的机制。

**我们所观察到的世界，同时受到事件发生频率和事件可见性的影响。**

而这两者，经常被我们混为一谈。

---

## 今日理解检验

### 第一题｜原理理解

在文章最初的例子中，九条快请求各耗时 2 秒，一条慢请求耗时 18 秒。如果把采样频率从每秒一次提高到每 0.1 秒一次，其他条件不变，仍允许同一请求被重复记录，那么慢请求在全部采样记录中的占比是多少？

A. 10%  
B. 50%  
C. 90%  
D. 随着采样频率提高而趋近于零

### 第二题｜独立应用

某系统共有 100 条请求，其中 80 条各耗时 1 秒，另外 20 条各耗时 6 秒。假设观测覆盖全部请求的完整等待过程，每秒采样一次并汇总所有记录。

耗时 6 秒的请求贡献了全部采样记录的百分之多少？

### 第三题｜跨学科迁移

一家图书馆只有两种借阅期限，分别为 7 天和 21 天。所有图书均按期归还。图书馆每天对全部在借图书进行一次快照，且完整覆盖每笔借阅过程。

现在你只有这些快照记录，希望还原两类借阅的真实笔数占比。如果每条 7 天期的快照记录赋予权重 1，那么每条 21 天期的快照记录应该赋予多少权重？

A. 3  
B. 1  
C. 1/3  
D. 1/21
