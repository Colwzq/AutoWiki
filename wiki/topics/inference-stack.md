# AIInfra 推理栈

### Scope

这个主题聚焦大语言模型在线服务的系统路径：从请求调度、KV Cache 管理到 serving framework 的批处理策略。

### Core Concepts

- [PagedAttention](../concepts/pagedattention.md)：分页式 KV Cache 管理
- [KV Cache](../concepts/kv-cache.md)：自回归推理的 key/value 缓存
- [Serving Engine](../concepts/serving-engine.md)：部署与批处理框架
- [Continuous Batching](../concepts/continuous-batching.md)：解码过程中的动态批化
- [Scheduler](../concepts/scheduler.md)：资源感知的请求调度

### Related Sources

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](../sources/pagedattention-paper.md)

### Core Questions

- 如何在 bounded memory 下同时保证高 throughput 与低 latency？
- 哪些调度策略能与 paging+batching 协同，避免 GPU memory blow-up？
- 现实 serving engine 里应当如何暴露 caching、scheduling 参数以平衡成本？

### Backlinks

- [Topics Index](../topics.md)
