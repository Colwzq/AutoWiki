# AIInfra Knowledge Base V2

这是一个更贴近 Karpathy 工作流的轻量知识库骨架，主线只有三层：

`raw/ -> wiki/ -> outputs/`

## 核心约定

- `raw/` 是唯一原料层
- 每个来源对应一个文件夹，例如 `raw/pagedattention-paper/`
- 每个来源文件夹里必须有一个 `source.md`
- 相关本地图片放在同级 `images/`
- `wiki/` 是编译结果，不建议手动大改
- `outputs/qa/` 放问答产物，默认不自动回填 `wiki/`

## 目录

- `raw/`: 原始来源，标准形态是 `raw/<source-slug>/source.md`
- `wiki/`: 编译后的来源页、概念页、主题页和索引页
- `outputs/qa/`: 问答与研究草稿
- `tools/kb.py`: 最小 CLI

## 命令

编译 wiki 的权威流程不是脚本，而是 agent。

把 subagent 启动到这个仓库后，只给它读 [tools/wiki_compile_prompt.md](tools/wiki_compile_prompt.md)，让它按 prompt 读取 `raw/` 并维护 `wiki/`。

`kb.py` 不再是知识分类和归档的权威来源，它只保留一些轻量辅助能力。

脚本入口：

```powershell
python tools/kb.py compile
```

上面的 `compile` 现在只会提示你使用 agent-first 流程，不再负责真正生成 wiki。

QA 也采用同样模式：

```powershell
python tools/kb.py ask --question "PagedAttention 为什么重要？"
```

上面的 `ask` 只会提示你启动 subagent，并让它读取 [tools/wiki_qa_prompt.md](tools/wiki_qa_prompt.md)。

实际使用时：

- 编译 wiki：让 subagent 读取 [tools/wiki_compile_prompt.md](tools/wiki_compile_prompt.md)
- 回答问题：让 subagent 读取 [tools/wiki_qa_prompt.md](tools/wiki_qa_prompt.md)

## Obsidian 用法

- 直接把整个 `D:\AIInfra` 打开为一个 vault
- 从 [wiki/index.md](wiki/index.md) 进入知识库
- 新来源直接放进 `raw/<source-slug>/source.md`

## 推荐来源结构

```text
raw/
  pagedattention-paper/
    source.md
    images/
      figure-1.png
      figure-2.png
```

`source.md` 可以保留 frontmatter，但只建议放最小字段：

```md
---
title: Efficient Memory Management for Large Language Model Serving with PagedAttention
source_url: https://arxiv.org/abs/2309.06180
source_type: paper
topic: inference-stack
tags: [pagedattention, kv-cache, serving-engine]
---
```

## 当前实现边界

- 这版仓库的权威编译逻辑在 [tools/wiki_compile_prompt.md](tools/wiki_compile_prompt.md)
- 这版仓库的权威 QA 逻辑在 [tools/wiki_qa_prompt.md](tools/wiki_qa_prompt.md)
- 真正的 wiki 分类、概念归纳、主题组织和复杂 QA 都应该由 agent 完成，而不是脚本穷举规则
