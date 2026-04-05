# Continuous Batching

### Definition

Continuous Batching 是一种按请求进度动态组合批次的机制，允许新请求在解码过程中被并入已有 batch，从而提高资源利用。

### Why It Matters

通过让 batch 随时间滑动，它降低了等待时间和显存占用的峰值，特别适合多模态、beam search 等复杂 decoding 场景。

### Key Mechanisms

- 基于 prefill/decode 生命周期的状态跟踪，将新请求挂到未完成的 batch 上
- 与 Scheduler 协同以保持公平性和 QoS
- 需要 KV Cache 能以 block-level 分配才能不断扩容/收缩

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

### Related Concepts

- [PagedAttention](../concepts/pagedattention.md)
- [KV Cache](../concepts/kv-cache.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Scheduler](../concepts/scheduler.md)

### Backlinks

- [Concepts Index](../concepts.md)
