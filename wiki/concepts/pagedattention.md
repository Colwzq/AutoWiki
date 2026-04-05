# PagedAttention

### Definition

PagedAttention 是一种关注 KV Cache 管理的 attention 变体，它把每个请求的 key/value 缓存拆成固定大小的 blocks，和操作系统的分页机制类似。

### Why It Matters

通过允许 KV Cache 的 blocks 在物理显存中不连续分布，它极大缓解了 internal fragmentation 和 external fragmentation，直接扩大了 batch 大小并提升吞吐。

### Key Mechanisms

- 按固定 block 分配 KV Cache，避免申请整块连续内存
- 允许不同请求共享 blocks，从而减少冗余和冻结的 cache 状态
- 与调度、预填、continuous batching 等机制配合，保持 GPU 资源高利用

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

### Related Concepts

- [KV Cache](../concepts/kv-cache.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Continuous Batching](../concepts/continuous-batching.md)
- [Scheduler](../concepts/scheduler.md)

### Backlinks

- [Concepts Index](../concepts.md)
