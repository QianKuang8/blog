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


def mentions_file(text: str, file: str) -> bool:
    """Whether Markdown text names a file of its folder, in any syntax."""
    return any(re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-]|\.\w)", text) for name in {file, quote(file)})


@dataclass(frozen=True)
class Post:
    """One article: the folder content/posts/<slug>/ with index.md, its figures and its source record."""

    # The article itself, content/posts/<slug>/index.md.
    path: Path
    metadata: dict
    body: str
    # Settings from data/categories.json, or None unless the post has exactly one registered category.
    category: dict | None
    # source.md beside the article; None for categories without a source record.
    record_path: Path | None
    # The record's frontmatter; empty when there is none or it cannot be read.
    record: dict = field(default_factory=dict)

    @property
    def slug(self):
        return self.metadata.get("slug") or self.folder.name

    @property
    def folder(self) -> Path:
        return self.path.parent

    @property
    def related_records(self) -> list[Path]:
        """Records of further originals the article draws on: source-<name>.md."""
        return sorted(self.folder.glob("source-*.md"))

    @property
    def output(self) -> str:
        return f"posts/{self.slug}/index.html"

    @property
    def is_draft(self) -> bool:
        return self.metadata.get("draft") is True

    @property
    def is_video(self) -> bool:
        return self.category is not None and self.category.get("source") == "video"

    @property
    def is_book(self) -> bool:
        return self.record.get("source_type") == "book"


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
        for path in sorted((self.root / "content/posts").glob("*.md")):
            if path.name != "_index.md":
                unreadable[path] = f"an article is a folder: move it to content/posts/{path.stem}/index.md"
        for path in sorted((self.root / "content/posts").glob("*/index.md")):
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
                record_path = path.parent / "source.md"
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
