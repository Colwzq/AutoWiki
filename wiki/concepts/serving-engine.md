# Serving Engine

### Definition

Serving Engine 是将大模型部署为在线服务的系统，它负责模型加载、请求分发、批处理管理、KV Cache 控制与 API 暴露。

### Why It Matters

它是承上启下的组件：一方面要直接面对请求特性，另一方面要驱动底层资源（memory / kv cache / GPU）做出高效策略。

### Key Mechanisms

- 结合 PagedAttention 和 KV Cache 管理，确保 GPU 显存开销可控
- 与 Scheduler 协同，决定请求何时 prefill、何时 decode
- 提供透明的指标（latency / throughput），便于工程化调优

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Related Topics

- [AIInfra 推理栈](../topics/inference-stack.md)

### Related Concepts

- [PagedAttention](../concepts/pagedattention.md)
- [KV Cache](../concepts/kv-cache.md)
- [Continuous Batching](../concepts/continuous-batching.md)
- [Scheduler](../concepts/scheduler.md)

### Backlinks

- [Concepts Index](../concepts.md)
