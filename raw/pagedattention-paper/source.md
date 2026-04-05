---
title: Efficient Memory Management for Large Language Model Serving with PagedAttention
source_url: https://arxiv.org/abs/2309.06180
source_type: paper
topic: inference-stack
topic_title: AIInfra 推理栈
tags: [pagedattention, kv-cache, serving-engine, continuous-batching, scheduler]
summary: 这篇论文提出了 PagedAttention 和 vLLM，核心目标是通过分页式 KV Cache 管理减少碎片和冗余复制，从而显著提升大模型推理吞吐。
---

# Efficient Memory Management for Large Language Model Serving with PagedAttention

## Paper Positioning

这是当前 AIInfra 推理栈知识库里最关键的基础论文之一。它不是单纯介绍一个 attention kernel，而是把大模型 serving 的核心瓶颈重新定义为：如何高效管理动态增长和收缩的 KV Cache。

## Core Claims

- 现有 LLM serving 系统中，KV Cache 的管理方式会导致严重的 internal fragmentation 和 external fragmentation。
- PagedAttention 受到操作系统虚拟内存与分页机制启发，把每个请求的 KV Cache 拆成固定大小的 blocks，而不是要求连续内存。
- 在这个抽象之上构建的 vLLM 能做到近乎零浪费的 KV Cache 管理，并支持更灵活的 cache sharing。
- 论文报告在相近延迟水平下，相比 FasterTransformer 和 Orca，vLLM 的吞吐可提升 2-4 倍，且长序列、大模型、复杂解码场景下提升更明显。

## Why It Matters

如果只把 PagedAttention 理解成“一个更快的 attention 算法”，会低估它的重要性。更准确地说，它把显存管理、请求生命周期、批处理规模和系统吞吐连接到了同一个资源问题上，也就是 KV Cache 如何被分配、复用和回收。

## Notes For This Knowledge Base

- 这篇论文应当作为 `PagedAttention`、`KV Cache`、`Serving Engine` 三个概念页的核心来源之一。
- 它和 `Continuous Batching`、`Scheduler` 的关系值得单独扩写，因为分页式缓存管理会直接影响请求调度策略的可行空间。
- 后续适合继续补充：
  - vLLM 代码里 block manager 的实现
  - 与 TensorRT-LLM / SGLang 在缓存抽象上的差异
  - 它和 FlashAttention 的边界：一个偏在线 serving 的缓存与执行组织，一个偏 attention kernel 的 IO 优化

## Key Excerpts

- 高吞吐 serving 依赖足够大的 batch。
- batch 规模又受到 KV Cache 内存浪费限制。
- PagedAttention 通过非连续分页式管理降低碎片和复制成本。
- vLLM 在此基础上实现了显著吞吐提升。
