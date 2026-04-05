from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "raw"
WIKI_DIR = ROOT / "wiki"
WIKI_SOURCES_DIR = WIKI_DIR / "sources"
WIKI_CONCEPTS_DIR = WIKI_DIR / "concepts"
WIKI_TOPICS_DIR = WIKI_DIR / "topics"
OUTPUTS_QA_DIR = ROOT / "outputs" / "qa"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
SPECIAL_LABELS = {
    "pagedattention": "PagedAttention",
    "vllm": "vLLM",
    "sglang": "SGLang",
    "kv-cache": "KV Cache",
    "qa": "QA",
    "llm": "LLM",
    "gpu": "GPU",
    "api": "API",
}


@dataclass
class SourceRecord:
    slug: str
    title: str
    topic_slug: str
    topic_title: str
    tags: list[str]
    raw_dir: Path
    source_path: Path
    image_paths: list[Path]
    source_url: str
    source_type: str
    summary: str
    body: str
    headings: list[str]
    highlights: list[str]
    updated_at: dt.datetime


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_text(path: Path) -> str:
    encodings = ("utf-8", "utf-8-sig", "gb18030", "latin-1")
    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---"):
        return {}, text

    lines = text.splitlines()
    if len(lines) < 3:
        return {}, text

    end_index = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_index = i
            break
    if end_index is None:
        return {}, text

    metadata: dict[str, Any] = {}
    for line in lines[1:end_index]:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            items = [item.strip().strip("'\"") for item in value[1:-1].split(",") if item.strip()]
            metadata[key] = items
        else:
            metadata[key] = value.strip("'\"")

    body = "\n".join(lines[end_index + 1 :]).strip()
    return metadata, body


def slugify(value: str) -> str:
    lowered = value.lower().strip()
    lowered = re.sub(r"[^\w\s-]", "", lowered)
    lowered = re.sub(r"[\s_]+", "-", lowered)
    return lowered.strip("-") or "untitled"


def title_from_body(body: str, fallback: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return fallback


def first_paragraph(text: str) -> str:
    current: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if current:
                break
            continue
        if stripped.startswith("#"):
            continue
        if stripped.startswith("- ") or stripped.startswith("* "):
            if current:
                break
            continue
        current.append(stripped)
    return " ".join(current).strip()


def truncate(text: str, max_length: int = 220) -> str:
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) <= max_length:
        return compact
    return compact[: max_length - 3].rstrip() + "..."


def unique_preserve(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result


def parse_string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            stripped = stripped[1:-1]
        return [part.strip().strip("'\"") for part in stripped.split(",") if part.strip()]
    return []


def section_text(markdown_text: str, section_names: list[str]) -> str:
    for section_name in section_names:
        pattern = re.compile(
            rf"^##\s+{re.escape(section_name)}\s*$([\s\S]*?)(?=^##\s+|\Z)",
            re.MULTILINE,
        )
        match = pattern.search(markdown_text)
        if match:
            return match.group(1).strip()
    return ""


def extract_headings(body: str, max_items: int = 8) -> list[str]:
    headings: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("##"):
            headings.append(stripped.lstrip("#").strip())
    return unique_preserve(headings)[:max_items]


def extract_highlights(body: str, max_items: int = 6) -> list[str]:
    highlights: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("- ") or stripped.startswith("* "):
            highlights.append(stripped[2:].strip())
    if not highlights:
        for heading_name in ["Core Claims", "Why It Matters", "Key Excerpts", "Notes For This Knowledge Base"]:
            section = section_text(body, [heading_name])
            if section:
                paragraph = first_paragraph(section)
                if paragraph:
                    highlights.append(paragraph)
    return unique_preserve([truncate(item, 180) for item in highlights])[:max_items]


def humanize_slug(slug: str) -> str:
    if slug in SPECIAL_LABELS:
        return SPECIAL_LABELS[slug]
    parts = slug.split("-")
    humanized: list[str] = []
    for part in parts:
        if part in SPECIAL_LABELS:
            humanized.append(SPECIAL_LABELS[part])
        else:
            humanized.append(part.capitalize())
    return " ".join(humanized)


def infer_source_type(source_url: str, title: str) -> str:
    lowered_url = source_url.lower()
    lowered_title = title.lower()
    if "arxiv.org" in lowered_url or "paper" in lowered_title:
        return "paper"
    if "github.com" in lowered_url or "gitlab.com" in lowered_url:
        return "repo"
    if lowered_url:
        return "article"
    return "note"


def extract_summary(metadata: dict[str, Any], body: str) -> str:
    for key in ["summary", "summary_short", "abstract"]:
        value = str(metadata.get(key, "")).strip()
        if value:
            return truncate(value)

    preferred_sections = [
        "Summary",
        "Abstract",
        "Paper Positioning",
        "Why It Matters",
        "Overview",
        "TLDR",
    ]
    section = section_text(body, preferred_sections)
    if section:
        paragraph = first_paragraph(section)
        if paragraph:
            return truncate(paragraph)

    paragraph = first_paragraph(body)
    if paragraph:
        return truncate(paragraph)

    return "待补充摘要。"


def relative_link(from_path: Path, to_path: Path) -> str:
    return os.path.relpath(to_path, start=from_path.parent).replace("\\", "/")


def format_timestamp(timestamp: dt.datetime) -> str:
    return timestamp.strftime("%Y-%m-%d %H:%M")


def source_updated_at(source_path: Path, image_paths: list[Path]) -> dt.datetime:
    timestamps = [source_path.stat().st_mtime]
    timestamps.extend(path.stat().st_mtime for path in image_paths)
    return dt.datetime.fromtimestamp(max(timestamps))


def load_sources() -> list[SourceRecord]:
    sources: list[SourceRecord] = []
    if not RAW_DIR.exists():
        return sources

    for source_path in sorted(RAW_DIR.glob("*/source.md")):
        raw_dir = source_path.parent
        raw_text = read_text(source_path)
        metadata, body = parse_frontmatter(raw_text)
        slug = raw_dir.name
        title = str(metadata.get("title") or title_from_body(body, humanize_slug(slug))).strip()
        topic_raw = str(metadata.get("topic") or "general").strip()
        topic_slug = slugify(topic_raw)
        topic_title = str(metadata.get("topic_title") or humanize_slug(topic_slug)).strip()
        tags = unique_preserve([slugify(tag) for tag in parse_string_list(metadata.get("tags"))])
        image_dir = raw_dir / "images"
        image_paths = sorted(
            [path for path in image_dir.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS]
        ) if image_dir.exists() else []
        source_url = str(metadata.get("source_url", "")).strip()
        source_type = str(metadata.get("source_type", "")).strip() or infer_source_type(source_url, title)
        summary = extract_summary(metadata, body)
        headings = extract_headings(body)
        highlights = extract_highlights(body)
        updated_at = source_updated_at(source_path, image_paths)

        sources.append(
            SourceRecord(
                slug=slug,
                title=title,
                topic_slug=topic_slug,
                topic_title=topic_title,
                tags=tags,
                raw_dir=raw_dir,
                source_path=source_path,
                image_paths=image_paths,
                source_url=source_url,
                source_type=source_type,
                summary=summary,
                body=body,
                headings=headings,
                highlights=highlights,
                updated_at=updated_at,
            )
        )
    return sources


def page_title(page_path: Path) -> str:
    if not page_path.exists():
        return page_path.stem
    text = read_text(page_path)
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return page_path.stem


def extract_manual_notes(page_path: Path) -> str:
    if not page_path.exists():
        return ""
    return section_text(read_text(page_path), ["Manual Notes"])


def clear_generated_wiki() -> None:
    ensure_dir(WIKI_DIR)
    ensure_dir(WIKI_SOURCES_DIR)
    ensure_dir(WIKI_CONCEPTS_DIR)
    ensure_dir(WIKI_TOPICS_DIR)

    for directory in [WIKI_SOURCES_DIR, WIKI_CONCEPTS_DIR, WIKI_TOPICS_DIR]:
        for path in directory.glob("*.md"):
            try:
                path.unlink()
            except OSError:
                pass

    for path in [WIKI_DIR / "index.md", WIKI_DIR / "sources.md", WIKI_DIR / "concepts.md", WIKI_DIR / "topics.md"]:
        if path.exists():
            try:
                path.unlink()
            except OSError:
                pass


def build_source_pages(sources: list[SourceRecord]) -> None:
    for source in sources:
        page_path = WIKI_SOURCES_DIR / f"{source.slug}.md"
        raw_link = relative_link(page_path, source.source_path)
        topic_page = WIKI_TOPICS_DIR / f"{source.topic_slug}.md"
        manual_notes = extract_manual_notes(page_path)

        lines = [
            f"# {source.title}",
            "",
            f"- Raw Source: [{source.source_path.name}]({raw_link})",
            f"- Source Type: `{source.source_type}`",
            f"- Topic: [{source.topic_title}]({relative_link(page_path, topic_page)})",
            f"- Last Updated: `{format_timestamp(source.updated_at)}`",
        ]
        if source.source_url:
            lines.append(f"- Source URL: {source.source_url}")
        if source.image_paths:
            lines.append(f"- Images: `{len(source.image_paths)}`")

        lines.extend(["", "## Summary", "", source.summary, "", "## Related Concepts", ""])
        if source.tags:
            for tag in source.tags:
                concept_page = WIKI_CONCEPTS_DIR / f"{tag}.md"
                lines.append(f"- [{humanize_slug(tag)}]({relative_link(page_path, concept_page)})")
        else:
            lines.append("- 暂无显式概念标签。")

        lines.extend(["", "## Related Topics", "", f"- [{source.topic_title}]({relative_link(page_path, topic_page)})"])

        lines.extend(["", "## Backlinks", ""])
        lines.append(f"- [{source.topic_title}]({relative_link(page_path, topic_page)})")
        for tag in source.tags:
            concept_page = WIKI_CONCEPTS_DIR / f"{tag}.md"
            lines.append(f"- [{humanize_slug(tag)}]({relative_link(page_path, concept_page)})")

        lines.extend(["", "## Highlights", ""])
        if source.highlights:
            lines.extend([f"- {item}" for item in source.highlights])
        else:
            lines.append("- 待补充高亮。")

        lines.extend(["", "## Source Outline", ""])
        if source.headings:
            lines.extend([f"- {heading}" for heading in source.headings])
        else:
            lines.append("- 原始材料暂时没有二级标题。")

        if source.image_paths:
            lines.extend(["", "## Local Images", ""])
            for image_path in source.image_paths:
                lines.append(f"- [{image_path.name}]({relative_link(page_path, image_path)})")

        if manual_notes:
            lines.extend(["", "## Manual Notes", "", manual_notes])

        page_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def build_concept_pages(concept_to_sources: dict[str, list[SourceRecord]]) -> None:
    for concept_slug, related_sources in sorted(concept_to_sources.items()):
        page_path = WIKI_CONCEPTS_DIR / f"{concept_slug}.md"
        manual_notes = extract_manual_notes(page_path)
        related_topics = unique_preserve([source.topic_slug for source in related_sources])
        cooccurring = unique_preserve(
            tag
            for source in related_sources
            for tag in source.tags
            if tag != concept_slug
        )
        lines = [
            f"# {humanize_slug(concept_slug)}",
            "",
            f"这个概念目前出现在 `{len(related_sources)}` 份来源里，下面这些来源和主题可以作为继续阅读它的入口。",
            "",
            "## Related Sources",
            "",
        ]
        for source in sorted(related_sources, key=lambda item: item.updated_at, reverse=True):
            source_page = WIKI_SOURCES_DIR / f"{source.slug}.md"
            lines.append(f"- [{source.title}]({relative_link(page_path, source_page)})")

        lines.extend(["", "## Related Topics", ""])
        for topic_slug in related_topics:
            topic_page = WIKI_TOPICS_DIR / f"{topic_slug}.md"
            lines.append(f"- [{humanize_slug(topic_slug)}]({relative_link(page_path, topic_page)})")

        lines.extend(["", "## Related Concepts", ""])
        if cooccurring:
            for tag in cooccurring:
                related_page = WIKI_CONCEPTS_DIR / f"{tag}.md"
                lines.append(f"- [{humanize_slug(tag)}]({relative_link(page_path, related_page)})")
        else:
            lines.append("- 当前没有更多共现概念。")

        lines.extend(["", "## Backlinks", "", f"- [Concepts Index]({relative_link(page_path, WIKI_DIR / 'concepts.md')})"])

        if manual_notes:
            lines.extend(["", "## Manual Notes", "", manual_notes])

        page_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def build_topic_pages(topic_to_sources: dict[str, list[SourceRecord]], topic_labels: dict[str, str]) -> None:
    for topic_slug, related_sources in sorted(topic_to_sources.items()):
        page_path = WIKI_TOPICS_DIR / f"{topic_slug}.md"
        manual_notes = extract_manual_notes(page_path)
        related_concepts = unique_preserve(tag for source in related_sources for tag in source.tags)
        lines = [
            f"# {topic_labels.get(topic_slug, humanize_slug(topic_slug))}",
            "",
            f"这个主题目前收录了 `{len(related_sources)}` 份来源，适合作为这一组原料的总览入口。",
            "",
            "## Related Sources",
            "",
        ]
        for source in sorted(related_sources, key=lambda item: item.updated_at, reverse=True):
            source_page = WIKI_SOURCES_DIR / f"{source.slug}.md"
            lines.append(f"- [{source.title}]({relative_link(page_path, source_page)})")

        lines.extend(["", "## Related Concepts", ""])
        if related_concepts:
            for tag in related_concepts:
                concept_page = WIKI_CONCEPTS_DIR / f"{tag}.md"
                lines.append(f"- [{humanize_slug(tag)}]({relative_link(page_path, concept_page)})")
        else:
            lines.append("- 当前主题还没有显式概念标签。")

        lines.extend(["", "## Backlinks", "", f"- [Topics Index]({relative_link(page_path, WIKI_DIR / 'topics.md')})"])

        if manual_notes:
            lines.extend(["", "## Manual Notes", "", manual_notes])

        page_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def write_index_pages(
    sources: list[SourceRecord],
    concept_to_sources: dict[str, list[SourceRecord]],
    topic_to_sources: dict[str, list[SourceRecord]],
    topic_labels: dict[str, str],
) -> None:
    sources_index = WIKI_DIR / "sources.md"
    concepts_index = WIKI_DIR / "concepts.md"
    topics_index = WIKI_DIR / "topics.md"
    root_index = WIKI_DIR / "index.md"
    qa_index = OUTPUTS_QA_DIR / "index.md"

    source_lines = ["# Sources Index", ""]
    for source in sorted(sources, key=lambda item: item.updated_at, reverse=True):
        page = WIKI_SOURCES_DIR / f"{source.slug}.md"
        source_lines.append(
            f"- [{source.title}]({relative_link(sources_index, page)}) | `{source.source_type}` | `{source.topic_slug}`"
        )
    sources_index.write_text("\n".join(source_lines).strip() + "\n", encoding="utf-8")

    concept_lines = ["# Concepts Index", ""]
    for concept_slug, related_sources in sorted(concept_to_sources.items()):
        page = WIKI_CONCEPTS_DIR / f"{concept_slug}.md"
        concept_lines.append(
            f"- [{humanize_slug(concept_slug)}]({relative_link(concepts_index, page)}) | `{len(related_sources)}` source(s)"
        )
    if len(concept_lines) == 2:
        concept_lines.append("- 暂无概念页。")
    concepts_index.write_text("\n".join(concept_lines).strip() + "\n", encoding="utf-8")

    topic_lines = ["# Topics Index", ""]
    for topic_slug, related_sources in sorted(topic_to_sources.items()):
        page = WIKI_TOPICS_DIR / f"{topic_slug}.md"
        topic_lines.append(
            f"- [{topic_labels.get(topic_slug, humanize_slug(topic_slug))}]({relative_link(topics_index, page)}) | `{len(related_sources)}` source(s)"
        )
    topics_index.write_text("\n".join(topic_lines).strip() + "\n", encoding="utf-8")

    recent_sources = sorted(sources, key=lambda item: item.updated_at, reverse=True)[:5]
    root_lines = [
        "# AIInfra Wiki",
        "",
        "这是当前知识库的主入口页。原始材料放在 `raw/`，这里存放由编译过程维护的摘要、概念、主题和索引。",
        "",
        "## Entry Points",
        "",
        f"- [Topics Index]({relative_link(root_index, topics_index)})",
        f"- [Concepts Index]({relative_link(root_index, concepts_index)})",
        f"- [Sources Index]({relative_link(root_index, sources_index)})",
        f"- [QA Outputs]({relative_link(root_index, qa_index)})",
        "",
        "## Recent Updates",
        "",
    ]
    for source in recent_sources:
        page = WIKI_SOURCES_DIR / f"{source.slug}.md"
        root_lines.append(
            f"- [{source.title}]({relative_link(root_index, page)}) | `{format_timestamp(source.updated_at)}`"
        )
    if not recent_sources:
        root_lines.append("- 暂无来源。")

    root_lines.extend(
        [
            "",
            "## Snapshot",
            "",
            f"- Sources: `{len(sources)}`",
            f"- Concepts: `{len(concept_to_sources)}`",
            f"- Topics: `{len(topic_to_sources)}`",
            "",
            "## Notes",
            "",
            "- 先把新的来源文件夹放进 `raw/`，再运行 `python tools/kb.py compile`。",
            "- QA agent 默认先读这个 `wiki/`，证据不足时再回看 `raw/`。",
        ]
    )
    root_index.write_text("\n".join(root_lines).strip() + "\n", encoding="utf-8")


def tokenize(text: str) -> list[str]:
    terms: list[str] = []
    lowered = text.lower()
    terms.extend(re.findall(r"[a-z0-9-]+", lowered))
    chinese_chunks = re.findall(r"[\u4e00-\u9fff]{2,}", text)
    for chunk in chinese_chunks:
        terms.append(chunk)
        if len(chunk) > 2:
            terms.extend(chunk[i : i + 2] for i in range(len(chunk) - 1))
    return unique_preserve([term for term in terms if term.strip()])


def score_text(text: str, terms: list[str]) -> int:
    lowered = text.lower()
    score = 0
    for term in terms:
        score += lowered.count(term.lower())
    return score


def summarize_markdown(path: Path) -> str:
    text = read_text(path)
    _, body = parse_frontmatter(text)
    content = body or text
    for section_name in ["Summary", "Why It Matters", "Highlights", "Related Sources", "Notes"]:
        section = section_text(content, [section_name])
        if section:
            paragraph = first_paragraph(section)
            if paragraph:
                return truncate(paragraph)
    paragraph = first_paragraph(content)
    if paragraph:
        return truncate(paragraph)
    return "待补充摘要。"


def write_qa_index() -> None:
    ensure_dir(OUTPUTS_QA_DIR)
    qa_files = sorted(
        [path for path in OUTPUTS_QA_DIR.glob("*.md") if path.name != "index.md"],
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )
    index_path = OUTPUTS_QA_DIR / "index.md"
    lines = [
        "# QA Outputs",
        "",
        "这里存放基于 `wiki/` 生成的问答和研究草稿。默认先写到这里，再由你决定是否回填到主知识库。",
        "",
        "## Notes",
        "",
        f"- [Back to Wiki Index]({relative_link(index_path, WIKI_DIR / 'index.md')})",
        "",
        "## Entries",
        "",
    ]
    if qa_files:
        for qa_file in qa_files:
            lines.append(f"- [{page_title(qa_file)}]({qa_file.name})")
    else:
        lines.append("- 暂无 QA 输出。")
    index_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def compile_wiki(args: argparse.Namespace) -> int:
    prompt_path = ROOT / "tools" / "wiki_compile_prompt.md"
    print("Wiki compilation is agent-first in this repository.")
    print(f"Start a subagent and let it read: {prompt_path}")
    print("The subagent should read raw/ and maintain wiki/ directly.")
    print("Do not use kb.py to classify or generate wiki pages.")
    return 0


def ask_question(args: argparse.Namespace) -> int:
    question = args.question.strip()
    if not question:
        print("Question cannot be empty.", file=sys.stderr)
        return 1

    prompt_path = ROOT / "tools" / "wiki_qa_prompt.md"
    print("QA is agent-first in this repository.")
    print(f"Start a subagent and let it read: {prompt_path}")
    print(f"Pass this question to the subagent: {question}")
    print("The subagent should read wiki/ first, then raw/ if needed, and write outputs/qa/*.md directly.")
    print("Do not use kb.py to answer research questions.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AIInfra knowledge base helper")
    subparsers = parser.add_subparsers(dest="command", required=True)

    compile_parser = subparsers.add_parser("compile", help="Show the canonical agent-first wiki compile flow")
    compile_parser.set_defaults(func=compile_wiki)

    ask_parser = subparsers.add_parser("ask", help="Show the canonical agent-first QA flow")
    ask_parser.add_argument("--question", required=True, help="Research question")
    ask_parser.set_defaults(func=ask_question)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
