---
date: '2026-06-05T21:30:00+08:00'
lastmod: '2026-12-22T15:00:19+08:00'
title: "Claude Auto-Caching：缓存断点随对话自动移动"
summary: "Claude API 的 auto-caching 会随对话增长自动移动缓存断点，开发者不用手工维护。历史仍要每次完整发送，前面改了一个字符，后面就无法命中；命中部分当时按原价的 10% 计费，不等于整次任务省 90%。"
tags: ["context-engineering", "caching-and-cost", "harness-engineering"]
categories: ["好文分享"]
learning_status: done
---

Lance Martin 在 2026 年 2 月的 [Prompt auto-caching with Claude](https://x.com/RLanceMartin/status/2024573404888911886) 里，介绍了 Claude API 刚加上的自动缓存：请求里写一个参数，缓存断点就会随对话自动往后移。API 行为和价格都以当时为准。

## 缓存省的是重复计算

Claude 的 Messages API 不记得上一次说过什么。Agent 每走一步，都要把工具说明、系统指令和全部历史重新发一遍，再加上一小段新内容。

![第 N 轮把上下文发给 Claude；第 N+1 轮重新发送完整的旧上下文，再加上新内容。](turn-n-vs-n-plus-1.jpg)

*图 1：原图，来源：[Prompt auto-caching with Claude](https://x.com/RLanceMartin/status/2024573404888911886)。蓝色部分两轮完全相同，没有缓存时每轮都要按全价付一次。*

模型处理请求分两步：先读完整个输入（prefill），再逐个生成输出（decode）。缓存保存的是读输入这一步的计算结果，下次开头相同就直接用。历史还是要发，输出也还是要重新生成。

## 断点做两件事

原来的用法是在某个内容块上加 `cache_control`，叫作断点。它有两个作用：

1. **写入**：把从开头到这个块的全部内容缓存下来，用哈希标记，只在同一个 workspace 内有效。
2. **查找**：从断点往前最多看 20 个块，找有没有以前写过的缓存，找到就接着用。

哈希要求内容完全一致，差一个字符就算不同。Manus 举过一个典型的例子：在系统提示开头写了精确到秒的时间戳，后面的内容一字未改，也全部无法命中（见 [Manus 的上下文工程]({{< relref "/posts/manus-context-engineering" >}})）。

## 自动缓存省掉的是移动断点

对话每长一轮，断点就要挪到最新的块上，否则新增的内容不会被缓存。以前这一步要开发者自己写，现在在请求最外层放一个参数就行：

```json
{
  "cache_control": {"type": "ephemeral"},
  "messages": [
    {"role": "user", "content": "A"},
    {"role": "assistant", "content": "B"},
    {"role": "user", "content": "C"}
  ]
}
```

断点会自动落在最后一个可以缓存的块上。想在系统提示等位置另外固定一个断点，也可以同时使用。

![三轮对话的缓存示意：每轮在末尾追加新的动作和观察，断点随之向后移动，断点之前的内容命中缓存。](breakpoint-advance.png)

*图 2：原图，来源同上。黑色虚线是断点，每轮往下移一段；绿色虚线框是缓存命中的范围，也跟着变长。*

自动的只有这一步。改了历史、调了工具顺序，前缀照样会断。怎样组织提示才能少断，作者推荐同事 Thariq Shihipar 同期的文章，站内解读见 [Claude Code 团队谈缓存]({{< relref "/posts/claude-code-prompt-caching-is-everything" >}})。

## 10% 是哪一部分的价格

命中缓存的输入 token，当时按普通输入价格的 10% 计费。按原文的说法，每段新内容只付一次全价，以后命中都是一折。

这个折扣只算在命中的输入上，新增的输入和生成的输出都不打折。原文也没有提写入缓存本身怎么收费，要估算整次任务的费用，还得查当时的价格页。我的理解是，对话轮次多、开头固定的部分长，省得多；只问一次的短请求基本用不上。

原文没有讲怎样确认生效。我的理解是，要看返回里实际命中了多少 token；命中率忽然变低时，先查请求的前半部分最近改过什么，再查两次请求是不是隔得太久。各家怎样避免缓存失效，见概念页 [Prompt Caching]({{< relref "/concepts/prompt-caching" >}})。
