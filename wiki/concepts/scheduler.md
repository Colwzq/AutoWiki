# Scheduler

### Definition

Scheduler 负责决定每个推理请求何时进入 prefill 与 decode、放进哪个 batch、何时预留 KV Cache 资源。

### Why It Matters

LLM serving 的效率和公平性很大程度上由 Scheduler 决定；一个好的调度策略能显著提升 throughput，并防止低吞吐 / 高延迟的请求挤占资源。

### Key Mechanisms

- 结合用户优先级、batch fill 状态与 KV Cache 可用性动态调度
- 与 Continuous Batching 共同决定何时锁定 batch，何时让请求等待
- 需要对 cache 占用、 beam search 状态敏感，避免 memory blow-up

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

### Related Concepts

- [PagedAttention](../concepts/pagedattention.md)
- [KV Cache](../concepts/kv-cache.md)
- [Serving Engine](../concepts/serving-engine.md)
- [Continuous Batching](../concepts/continuous-batching.md)

### Backlinks

- [Concepts Index](../concepts.md)
