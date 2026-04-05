# Efficient Memory Management for Large Language Model Serving with PagedAttention

- Raw Source: [source.md](../../raw/pagedattention-paper/source.md)
- Source Type: `paper`
- Topic: [AIInfra 推理栈](../topics/inference-stack.md)
- Last Updated: `2026-04-04 17:42`
- Source URL: https://arxiv.org/abs/2309.06180

## Summary

这篇论文提出了 PagedAttention 和 vLLM，核心目标是通过分页式 KV Cache 管理减少碎片和冗余复制，从而显著提升大模型推理吞吐。

## Related Concepts

- [PagedAttention](../concepts/pagedattention.md)
- [KV Cache](../concepts/kv-cache.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Continuous Batching](../concepts/continuous-batching.md)
- [Scheduler](../concepts/scheduler.md)

## Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

## Backlinks

- [AIInfra 推理栈](../topics/inference-stack.md)
- [PagedAttention](../concepts/pagedattention.md)
- [KV Cache](../concepts/kv-cache.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Continuous Batching](../concepts/continuous-batching.md)
- [Scheduler](../concepts/scheduler.md)

## Highlights

- 现有 LLM serving 系统中，KV Cache 的管理方式会导致严重的 internal fragmentation 和 external fragmentation。
- PagedAttention 受到操作系统虚拟内存与分页机制启发，把每个请求的 KV Cache 拆成固定大小的 blocks，而不是要求连续内存。
- 在这个抽象之上构建的 vLLM 能做到近乎零浪费的 KV Cache 管理，并支持更灵活的 cache sharing。
- 论文报告在相近延迟水平下，相比 FasterTransformer 和 Orca，vLLM 的吞吐可提升 2-4 倍，且长序列、大模型、复杂解码场景下提升更明显。
- 这篇论文应当作为 `PagedAttention`、`KV Cache`、`Serving Engine` 三个概念页的核心来源之一。
- 它和 `Continuous Batching`、`Scheduler` 的关系值得单独扩写，因为分页式缓存管理会直接影响请求调度策略的可行空间。

## Source Outline

- Paper Positioning
- Core Claims
- Why It Matters
- Notes For This Knowledge Base
- Key Excerpts
