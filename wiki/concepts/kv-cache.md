# KV Cache

### Definition

KV Cache 指 Transformer 自回归推理中累积的 key/value tensors，它记录了已经生成的 token 的上下文，并在后续解码自动复用。

### Why It Matters

它是 batched inference 的核心资源，因为每个请求都需要占用独立的 KV Cache，显存占用会随着 request 数增加而线性放大，导致吞吐受限。

### Key Mechanisms

- 使用 block-level caching（如 PagedAttention）以减少 fragmentation
- 连续批处理和 dynamic scheduling 依据 cache 占用动态调整 batch
- Prefix cache 与 shared cache 的设计让多个请求复用一致前缀

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

### Related Concepts

- [PagedAttention](../concepts/pagedattention.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Continuous Batching](../concepts/continuous-batching.md)
- [Scheduler](../concepts/scheduler.md)

### Backlinks

- [Concepts Index](../concepts.md)
