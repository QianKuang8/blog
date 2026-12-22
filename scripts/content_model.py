"""Read articles, source records and site settings; shared by the checks and the writing tools."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from functools import cached_property
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

import yaml


FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)(.*)\Z", re.S)
PUBLISHED_DATE = re.compile(r"\d{4}(?:-\d{2}(?:-\d{2})?)?")
# Images in an archived article, Markdown or HTML; defuddle also writes video embeds as images.
ARCHIVE_IMAGE = re.compile(r"!\[[^\]\n]*\]\(\s*<?([^\s)>]+)|<img\b[^>]*?\bsrc\s*=\s*[\"']([^\"']+)", re.I)
VIDEO_HOSTS = ("youtube.com", "youtu.be", "vimeo.com", "bilibili.com")
# What page-reading tools leave when they drop an image's address, such as 【2†Image†simg.baai.ac.cn】 or a bare [图片] line.
IMAGE_PLACEHOLDER = re.compile(r"†Image†|^[ \t]*\[(?:图片|image)\][ \t]*$", re.I | re.M)


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate keys rather than silently accepting the last value."""


def unique_mapping(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ValueError(f"duplicate YAML key: {key}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping)


def read_markdown(path: Path) -> tuple[dict, str]:
    """Frontmatter and body; ValueError for a file that is missing or malformed."""
    try:
        match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
        if not match:
            raise ValueError("missing YAML frontmatter")
        metadata = yaml.load(match[1], Loader=UniqueKeyLoader)
    except (OSError, TypeError, yaml.YAMLError) as exc:
        raise ValueError(str(exc)) from exc
    if not isinstance(metadata, dict):
        raise ValueError("frontmatter must be a YAML mapping")
    return metadata, match[2]


def public_record(text: str) -> str:
    """The public source record: the archived article's frontmatter, without its text."""
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError("missing YAML frontmatter")
    return f"---\n{match[1]}\n---\n"


def archive_images(body: str) -> tuple[list[str], int]:
    """Image addresses in an archived article (video embeds excluded), and placeholders left without one."""
    addresses = [markdown or html for markdown, html in ARCHIVE_IMAGE.findall(body)]
    images = [url for url in addresses if not any(host in urlsplit(url).netloc for host in VIDEO_HOSTS)]
    return images, len(IMAGE_PLACEHOLDER.findall(body))


def aware_datetime(value) -> datetime:
    parsed = value if isinstance(value, datetime) else datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("must include a timezone")
    return parsed


def is_http_url(value) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme in {"https", "http"} and bool(parsed.netloc)
    except ValueError:
        return False


def mentions_image(text: str, image: str) -> bool:
    """Whether Markdown text names a /images/... path, in any syntax."""
    return any(name in text and re.search(re.escape(name) + r"(?![\w-]|\.\w)", text) for name in {image, quote(image)})


def pages_using(root: Path, image: str) -> list[Path]:
    """Content files, drafts included, that mention an image."""
    return [page for page in sorted((root / "content").rglob("*.md")) if mentions_image(page.read_text(encoding="utf-8"), image)]


@dataclass(frozen=True)
class Post:
    """One article with its category settings and source record."""

    path: Path
    metadata: dict
    body: str
    # Settings from data/categories.json, or None unless the post has exactly one registered category.
    category: dict | None
    # Where the category keeps this post's source record; None for categories without one.
    record_path: Path | None
    # The record's frontmatter; empty when there is none or it cannot be read.
    record: dict = field(default_factory=dict)

    @property
    def slug(self):
        return post_slug(self.path, self.metadata)

    @property
    def output(self) -> str:
        return f"posts/{self.slug}/index.html"

    @property
    def is_draft(self) -> bool:
        return self.metadata.get("draft") is True

    @property
    def is_video(self) -> bool:
        return self.record_path is not None and self.record_path.parent.name == "video"

    @property
    def is_book(self) -> bool:
        return self.record.get("source_type") == "book"


def post_slug(path: Path, metadata: dict):
    return metadata.get("slug") or (path.parent.name if path.stem == "index" else path.stem)


class Repository:
    """The source tree. Every file is read once, so use a new instance after changing files."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self._documents: dict[Path, tuple[dict, str]] = {}

    def read(self, path: Path) -> tuple[dict, str]:
        if path not in self._documents:
            self._documents[path] = read_markdown(path)
        return self._documents[path]

    def _json(self, name: str) -> dict:
        return json.loads((self.root / "data" / name).read_text(encoding="utf-8"))

    @cached_property
    def config(self) -> dict:
        return yaml.safe_load((self.root / "config/_default/config.yaml").read_text(encoding="utf-8"))

    @cached_property
    def categories(self) -> dict[str, dict]:
        """Ordered category settings; display labels come from each category's _index.md title."""
        categories = {}
        for entry in self._json("categories.json")["categories"]:
            index = self.root / "content/categories" / entry["term"] / "_index.md"
            label = self.read(index)[0].get("title") if index.is_file() else None
            categories[entry["term"]] = {**entry, "label": label or entry["term"]}
        return categories

    @cached_property
    def tag_groups(self) -> dict:
        return self._json("tag_groups.json")

    @cached_property
    def reading_paths(self) -> list[dict]:
        return self._json("reading_paths.json").get("paths", []) if (self.root / "data/reading_paths.json").is_file() else []

    @cached_property
    def _loaded_posts(self) -> tuple[list[Post], dict[Path, str]]:
        posts, unreadable = [], {}
        for path in sorted((self.root / "content/posts").rglob("*.md")):
            if path.name == "_index.md":
                continue
            try:
                metadata, body = self.read(path)
            except ValueError as exc:
                unreadable[path] = str(exc)
                continue
            terms = metadata.get("categories")
            term = terms[0] if isinstance(terms, list) and len(terms) == 1 and isinstance(terms[0], str) else None
            category = self.categories.get(term)
            record_path, record = None, {}
            if category and category.get("source"):
                record_path = self.root / "sources" / category["source"] / f"{post_slug(path, metadata)}.md"
                try:
                    record = self.read(record_path)[0]
                except ValueError:
                    pass  # check_content.py reports it
            posts.append(Post(path, metadata, body, category, record_path, record))
        return posts, unreadable

    @property
    def posts(self) -> list[Post]:
        return self._loaded_posts[0]

    @property
    def unreadable_posts(self) -> dict[Path, str]:
        return self._loaded_posts[1]
