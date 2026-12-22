#!/usr/bin/env python3
"""Check the source tree before Hugo runs: article fields, wording, source records and topics.

check_site.py checks what Hugo generates, including each article's figures and links.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import yaml

from content_model import PUBLISHED_DATE, Post, Repository, archive_images, aware_datetime, is_http_url, mentions_file


LEARNING_STATUSES = {"pending", "done"}
# Post frontmatter keys that the templates or Hugo read (compared case-insensitively). Author,
# table of contents and CJK handling are the same for every article and live in config.yaml.
POST_KEYS = {
    "date", "lastmod", "title", "summary", "tags", "categories",
    "learning_status", "takeaway", "draft", "slug", "aliases",
}


def site_prefix(base_url: str) -> str:
    return urlsplit(base_url).path.rstrip("/")


def without_code(body: str) -> str:
    """Drop comments, fenced and inline code so examples never count as links."""
    body = re.sub(r"<!--(?:.*?-->|.*\Z)", "", body, flags=re.S)
    body = re.sub(r"(?ms)^ {0,3}(`{3,}|~{3,}).*?^ {0,3}\1[^\n]*(?:\n|$)", "", body)
    body = re.sub(r"<(code|pre|script|style|template)\b[^>]*>.*?</\1\s*>", "", body, flags=re.I | re.S)
    return re.sub(r"(?<!`)(`+)(?!`)(.*?)\1(?!`)", "", body, flags=re.S)


# Wording ruled out by docs/writing-style.md ("避免的表达"): (pattern, allowed per post, reason).
# Code, blockquotes and link text are exempt, so quoted sources and titles keep their words;
# so are ordinary words that contain the phrase (直接成本, 交接成本, 连成一条线, 模块边界, 边界条件).
WORDING_LIMITS = (
    ("真正", re.compile(r"真正"), 0, "vague emphasis; state the concrete difference"),
    ("接成/接回/连成", re.compile(r"(?<![直交拼衔承迎对])接(?:成|回)|连成(?!一?条?线)"), 0, "vague metaphor; say who hands what to whom"),
    ("不是……而是", re.compile(r"不是[^。！？；\n]{0,40}?而是"), 1, "a contrast template"),
    ("边界", re.compile(r"(?<!模块|服务|进程|信任)边界(?!条件|情况)"), 3, "name the concrete condition or limit instead"),
)
TITLE_TEMPLATE = re.compile(r"把[^：:]{0,30}?(?:接成|接回|连成|连起来|变成)")
SELF_REFERENCE = re.compile(r"本文|这篇(?:文章|解读|笔记|博客)")
HEDGES = re.compile(r"不能|不等于|并不|未必|不代表|不意味着|边界")
HEDGES_PER_THOUSAND = 6


def prose_text(body: str) -> str:
    """Article prose without code, blockquotes, links, images, HTML tags or shortcodes."""
    body = without_code(body)
    body = re.sub(r"(?m)^ {0,3}>.*$", "", body)
    body = re.sub(r"\{\{[<%].*?[>%]\}\}", "", body, flags=re.S)
    body = re.sub(r"!?\[[^\]\n]*\]\([^)\n]*\)", "", body)
    return re.sub(r"<[^>]+>", "", body)


def wording_failures(metadata: dict, body: str) -> list[str]:
    fields = [metadata.get(key) for key in ("title", "summary", "description")]
    text = "\n".join([*(field for field in fields if isinstance(field, str)), prose_text(body)])
    failures = []
    for label, pattern, allowed, reason in WORDING_LIMITS:
        count = len(pattern.findall(text))
        if count > allowed:
            failures.append(f"uses “{label}” {count} times (allowed {allowed}): {reason}; see docs/writing-style.md 避免的表达")
    if isinstance(metadata.get("title"), str) and TITLE_TEMPLATE.search(metadata["title"]):
        failures.append("title follows the 把…接成/接回/连成/连起来/变成 template; name the subject and question instead")
    if isinstance(metadata.get("summary"), str) and SELF_REFERENCE.search(metadata["summary"]):
        failures.append("summary describes the article (本文, 这篇文章); state its conclusion instead")
    return failures


def same_title(first, second) -> bool:
    """Equal once spacing, punctuation and letter case are ignored."""
    def normalize(text):
        return re.sub(r"[\W_]+", "", text).casefold() if isinstance(text, str) else None
    return normalize(first) is not None and normalize(first) == normalize(second)


def hedge_density(body: str) -> float:
    """Hedging words per 1,000 CJK characters of prose."""
    text = prose_text(body)
    characters = len(re.findall(r"[\u4e00-\u9fff]", text))
    return len(HEDGES.findall(text)) * 1000 / characters if characters else 0.0


def style_warnings(repo: Repository) -> list[str]:
    """Non-blocking advice: articles whose limitations crowd out the explanation."""
    return [
        f"{post.path.relative_to(repo.root)}: {density:.1f} hedges per 1,000 characters "
        f"(above {HEDGES_PER_THOUSAND}); gather limitations in one place, see docs/writing-style.md 避免的表达"
        for post in repo.posts
        if not post.is_draft and (density := hedge_density(post.body)) > HEDGES_PER_THOUSAND
    ]


def hardcoded_links(body: str, prefix: str) -> list[str]:
    """Links and images whose address starts with the deployment path, in Markdown (inline or reference) or HTML."""
    if not prefix:
        return []
    before = r"""(?:\]\(\s*<?|^ {0,3}\[[^\]\n]+\]:\s*<?|(?:href|src)\s*=\s*["']?)"""
    return re.findall(before + rf"({re.escape(prefix)}(?:[/?#][^\s)>\"']*)?)(?=[\s)>\"']|$)", without_code(body), re.M)


def archived_text(root: Path, name: str) -> Path:
    """Where the private archive, cloned to sources/archive/, keeps an original's full text."""
    return root / "sources/archive/orig" / f"{name}.md"


class ContentChecker:
    """Publication checks over the source tree; each check_* method appends to failures."""

    def __init__(self, repo: Repository, base_url: str) -> None:
        self.repo = repo
        self.root = repo.root
        self.prefix = site_prefix(base_url)
        self.failures: list[str] = []
        groups = repo.tag_groups
        self.registered_tags = [*groups.get("other", [])]
        for group in groups.get("topics", []):
            self.registered_tags.extend([*group.get("tags", []), *group.get("details", [])])

    # Helpers shared by the checks.

    def fail(self, path: Path, message: str) -> None:
        self.failures.append(f"{path.relative_to(self.root)}: {message}")

    def read(self, path: Path) -> tuple[dict, str] | None:
        try:
            return self.repo.read(path)
        except ValueError as exc:
            self.fail(path, str(exc))
            return None

    def required_text(self, path: Path, data: dict, keys: tuple[str, ...]) -> None:
        for key in keys:
            if not isinstance(data.get(key), str) or not data[key].strip():
                self.fail(path, f"{key} must be a nonempty string")

    def date_field(self, path: Path, data: dict, key: str, label: str | None = None) -> datetime | None:
        try:
            return aware_datetime(data.get(key))
        except (ValueError, TypeError) as exc:
            self.fail(path, f"{label or key} must be an ISO 8601 datetime with a timezone ({exc})")
            return None

    def past_date(self, path: Path, data: dict, key: str, label: str | None = None) -> None:
        moment = self.date_field(path, data, key, label)
        if moment and moment > datetime.now(timezone.utc):
            self.fail(path, f"{label or key} must not be in the future")

    def check(self) -> list[str]:
        self.check_tag_registry()
        for path, message in self.repo.unreadable_posts.items():
            self.fail(path, message)
        for post in self.repo.posts:
            self.check_post(post)
        self.check_archived_texts()
        self.check_guides()
        self.check_reading_path_reasons()
        return self.failures

    # Settings.

    def check_tag_registry(self) -> None:
        if len(self.registered_tags) != len(set(self.registered_tags)):
            self.failures.append("data/tag_groups.json: a tag is registered in more than one group")

    # Articles.

    def check_post(self, post: Post) -> None:
        if "draft" in post.metadata and not isinstance(post.metadata["draft"], bool):
            self.fail(post.path, "draft must be a YAML boolean")
        self.check_folder(post)
        if post.is_draft:
            return
        self.check_post_fields(post)
        if post.category is None:
            self.fail(post.path, f"categories must be a list containing exactly one of {', '.join(self.repo.categories)}")
            return
        if not isinstance(post.slug, str) or not re.fullmatch(r"[^/\\.][^/\\]*", post.slug):
            self.fail(post.path, "slug must be a single nonempty path segment")
            return
        if post.record_path is not None:
            self.check_post_source(post)

    def check_post_fields(self, post: Post) -> None:
        """Frontmatter, wording and link style of a published post."""
        path, data, body = post.path, post.metadata, post.body
        unknown = sorted(key for key in data if str(key).lower() not in POST_KEYS)
        if unknown:
            self.fail(path, f"unknown frontmatter keys {unknown}; remove them, or add them to POST_KEYS in scripts/check_content.py when a template reads them")
        if "learning_status" in data and (
            not isinstance(data["learning_status"], str) or data["learning_status"] not in LEARNING_STATUSES
        ):
            self.fail(path, "learning_status must be pending or done")
        elif "learning_status" not in data and post.record_path is not None:
            self.fail(path, "learning_status is required for articles with a source: pending until the owner confirms having studied it, then done")
        if "takeaway" in data and not isinstance(data["takeaway"], str):
            self.fail(path, 'takeaway must be a string; leave it "" until the owner writes one')
        self.required_text(path, data, ("title", "summary"))
        for message in wording_failures(data, body):
            self.fail(path, message)
        if not body.strip():
            self.fail(path, "article body must not be empty")
        for destination in hardcoded_links(body, self.prefix):
            self.fail(path, f"link {destination} hardcodes the site path {self.prefix}; write it relative to the site root")
        published = self.date_field(path, data, "date")
        modified = self.date_field(path, data, "lastmod")
        if published and modified and modified < published:
            self.fail(path, "lastmod must not precede date")
        now = datetime.now(timezone.utc)
        if published and modified and published <= now < modified:
            self.fail(path, "lastmod must not be in the future")
        tags = data.get("tags")
        if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
            self.fail(path, "tags must be a YAML list of nonempty strings (an empty list is allowed)")
        else:
            if set(tags) - set(self.registered_tags):
                self.fail(path, f"register new tags in data/tag_groups.json: {sorted(set(tags) - set(self.registered_tags))}")

    # Source records.

    def check_post_source(self, post: Post) -> None:
        source = post.record_path
        if (result := self.read(source)) is None:
            return
        record, body = result
        self.check_record(source, record, body)
        if same_title(post.metadata.get("title"), record.get("title")):
            self.fail(post.path, f"title repeats the original title in {source.relative_to(self.root)}; write this post's own title, source first and then the point (docs/writing-style.md 标题)")
        for related_source in post.related_records:
            if (related_result := self.read(related_source)) is not None:
                self.check_record(related_source, *related_result)
        if post.is_video:
            self.check_video_record(source, record)
            return
        self.required_text(source, record, ("domain", "description", "extractor"))
        note = record.get("image_note")
        if "image_note" in record and (not isinstance(note, str) or not note.strip()):
            self.fail(source, "image_note must be a nonempty string; omit it when there is nothing to explain")
        self.check_archive_placeholders(post)

    def check_archive_placeholders(self, post: Post) -> None:
        """Archived articles keep every image's address; checked when the private archive is cloned."""
        archived = archived_text(self.root, post.slug)
        if post.is_book or not archived.is_file():
            return
        try:
            placeholders = archive_images(self.repo.read(archived)[1])[1]
        except ValueError:
            return  # reported by check_archived_texts
        if placeholders:
            self.fail(archived, f"{placeholders} image placeholder(s) have no address (such as 【2†Image†…】 or [图片]); take each image's src or data-src from the page and write ![title](URL) in its place")

    def check_record(self, source: Path, record: dict, body: str) -> None:
        self.required_text(source, record, ("title", "source_url"))
        self.past_date(source, record, "retrieved_at")
        if not is_http_url(record.get("source_url")):
            self.fail(source, "source_url must be an absolute HTTP(S) URL")
        # Shown under the article heading; null records that the source gives no date.
        published = record.get("published_at", "missing")
        if published == "missing":
            self.fail(source, "published_at is required: the source's own publication date, or null when it shows none")
        elif published is not None and not (isinstance(published, str) and PUBLISHED_DATE.fullmatch(published)):
            self.fail(source, 'published_at must be a quoted "YYYY-MM-DD" (or "YYYY-MM", "YYYY" when the source is that coarse), or null')
        if "author" in record and (not isinstance(record["author"], str) or not record["author"].strip()):
            self.fail(source, "author must be a nonempty string; omit it when unknown")
        if record.get("source_type") in {"book", "video"}:
            if not body.strip():
                self.fail(source, "source record body must not be empty")
        elif body.strip():
            self.fail(source, "keep only metadata here; store the article text in the private archive (sources/archive/orig/)")
        self.check_image_entries(source, record)

    def check_image_entries(self, source: Path, record: dict) -> None:
        """Provenance fields of image_sources; check_articles.py compares the list with the figures used."""
        entries = record.get("image_sources", [])
        if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
            self.fail(source, "image_sources must be a list of mappings")
            return
        for number, entry in enumerate(entries, 1):
            label = f"image_sources[{number}]"
            for key in ("title", "path", "method"):
                if not isinstance(entry.get(key), str) or not entry[key].strip():
                    self.fail(source, f"{label}.{key} must be a nonempty string")
            if not is_http_url(entry.get("source_url")):
                self.fail(source, f"{label}.source_url must be an absolute HTTP(S) URL")
            self.past_date(source, entry, "retrieved_at", f"{label}.retrieved_at")
            path = entry.get("path")
            if not isinstance(path, str) or not path.strip():
                continue
            if "/" in path:
                self.fail(source, f"{label}.path must be the name of a file in the article's folder")
            elif not (source.parent / path).is_file():
                self.fail(source, f"{label}.path does not exist: {path}")

    def check_video_record(self, source: Path, record: dict) -> None:
        self.required_text(source, record, ("channel", "duration", "pdf_path"))
        if record.get("source_type") != "video":
            self.fail(source, "source_type must be video")
        if not re.fullmatch(r"(?:\d+:)?\d{1,2}:[0-5]\d", str(record.get("duration", ""))):
            self.fail(source, "duration must use MM:SS or HH:MM:SS")
        pdf_path = record.get("pdf_path")
        if not isinstance(pdf_path, str) or not re.fullmatch(r"(?:standalone|stanford-mse435)/[a-z0-9][a-z0-9-]*\.pdf", pdf_path):
            self.fail(source, "pdf_path must be standalone/<slug>.pdf or stanford-mse435/<slug>.pdf")
            return
        pdf_root = self.root / "static/pdfs"
        pdf = pdf_root / pdf_path
        if not pdf.is_file() or not pdf.resolve().is_relative_to(pdf_root.resolve()):
            self.fail(source, f"PDF is missing from static/pdfs: {pdf_path}; initialize the PDF submodule")

    def check_folder(self, post: Post) -> None:
        """Everything in an article's folder belongs to it: a used image or a source record its category calls for."""
        records = {post.folder / "source.md", *post.related_records}
        text = post.path.read_text(encoding="utf-8")
        for file in sorted(post.folder.iterdir()):
            # Hidden files such as macOS .DS_Store are not published.
            if file == post.path or file.name.startswith("."):
                continue
            if file in records:
                if post.category is not None and post.record_path is None:
                    self.fail(file, "articles of this category have no source record; delete it or change the category")
            elif not file.is_file() or file.suffix == ".md":
                self.fail(file, "an article's folder holds index.md, source.md, source-<name>.md and images only")
            elif not mentions_file(text, file.name):
                self.fail(file, "the article does not use this image; delete it or add it to the text")

    def check_archived_texts(self) -> None:
        """Every external article has its full text in the private archive; checked when it is cloned."""
        if not archived_text(self.root, "x").parent.is_dir():
            return
        for post in self.repo.posts:
            if post.record_path is None or post.is_video or post.is_book:
                continue
            for name in (post.slug, *(record.stem.removeprefix("source-") for record in post.related_records)):
                archived = archived_text(self.root, name)
                if not archived.is_file():
                    self.fail(post.path, f"the private archive has no {archived.relative_to(self.root)}; archive the original's text there first")
                    continue
                try:
                    self.repo.read(archived)
                except ValueError as exc:
                    self.fail(archived, str(exc))

    # Topic and concept pages, reading paths.

    def check_guides(self) -> None:
        """Topic and concept pages are published prose too, and must not be dated in the future."""
        for page in sorted(page for section in ("topics", "concepts") for page in (self.root / "content" / section).glob("*.md")):
            if page.parent.name == "concepts" and page.name != "_index.md" and (result := self.read(page)) is not None:
                self.required_text(page, result[0], ("title", "summary"))
                self.date_field(page, result[0], "lastmod")
            if (result := self.read(page)) is not None:
                for message in wording_failures(*result):
                    self.fail(page, message)
                # Without a date, Hugo publishes a page at its lastmod; buildFuture is off, so a future one hides the page.
                for key in ("date", "lastmod"):
                    if key in result[0] and (moment := self.date_field(page, result[0], key)) and moment > datetime.now(timezone.utc):
                        self.fail(page, f"{key} is in the future, so Hugo would skip this page; use the current time")

    def check_reading_path_reasons(self) -> None:
        for reading_path in self.repo.reading_paths:
            for group in reading_path.get("groups", []):
                for entry in group.get("entries", []):
                    for message in wording_failures({}, entry.get("reason") or ""):
                        self.failures.append(f"data/reading_paths.json: reason for {entry.get('post')}: {message}")


def validate_content(repo: Repository | Path, base_url: str | None = None) -> list[str]:
    """Return actionable failures; never fetch remote data or modify the checkout.

    Valid YAML drafts (draft: true) may be incomplete. Every other post must
    satisfy publication requirements, including future-dated posts.
    """
    repo = repo if isinstance(repo, Repository) else Repository(repo)
    try:
        base_url = base_url or repo.config["baseURL"]
    except (OSError, KeyError, TypeError, yaml.YAMLError) as exc:
        return [f"config/_default/config.yaml: cannot read baseURL: {exc}"]
    try:
        repo.categories, repo.tag_groups, repo.reading_paths
    except (OSError, KeyError, TypeError, ValueError) as exc:
        return [f"data/: cannot read category, tag or reading path settings: {exc}"]
    if not repo.posts and not repo.unreadable_posts:
        return ["content/posts: no Markdown articles found"]
    return ContentChecker(repo, base_url).check()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", help="the baseURL the site is built with (default: config baseURL)")
    args = parser.parse_args()
    repo = Repository(Path(__file__).resolve().parents[1])
    failures = validate_content(repo, args.base_url)
    if failures:
        print("Content validation failed:\n" + "\n".join(f"- {failure}" for failure in failures))
        return 1
    for warning in style_warnings(repo):
        print(f"Style warning: {warning}")
    print("Content validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
