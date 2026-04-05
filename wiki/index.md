# AIInfra Wiki

这是 Obsidian 中的主入口。`raw/` 里是 agent 阅读的原始材料，`wiki/` 是 agent 编译后的知识层。

## Entry Points

- [Topics Index](topics.md)
- [Concepts Index](concepts.md)
- [Sources Index](sources.md)
- [QA Outputs](../outputs/qa/index.md)

## Recent Updates

- [Efficient Memory Management for Large Language Model Serving with PagedAttention](sources/pagedattention-paper.md) | `2026-04-04 17:42`

## Snapshot

- Sources: `1`
- Concepts: `5`
- Topics: `1`

## Notes

- 新材料直接放进 `raw/<slug>/source.md`，让 agent 重新编译 wiki。
- 上述 agent 读 `raw/`、已有 `wiki/`，按 [tools/wiki_compile_prompt.md](../tools/wiki_compile_prompt.md) 输出页面。
