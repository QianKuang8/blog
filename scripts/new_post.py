#!/usr/bin/env python3
"""Start an article on an external post: archive its text privately, write the public record and a draft.

Runs defuddle on the original URL or a verified alternative, or reads a
saved extraction or browser clipping. Writes
sources/archive/orig/<slug>.md with the full text, sources/orig/<slug>.md with
the same frontmatter only, and a draft content/posts/<slug>.md whose opening
comment lists the steps left before publishing, including the original's
images. Commits nothing: commit the private archive first, then this repository.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

from yaml import YAMLError

from check_content import PUBLISHED_DATE, archive_images, public_record, read_markdown


REPO = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")
# Posts and records carry Beijing time, as elsewhere on the site.
LOCAL = timezone(timedelta(hours=8))
DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y", "%Y/%m/%d", "%Y.%m.%d")


def run_defuddle(url: str) -> dict:
    command = ["npx", "--yes", "defuddle", "parse", url, "--json", "--md"]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"defuddle failed: {result.stderr.strip() or result.returncode}")
    return json.loads(result.stdout)


def page_address(url: str) -> tuple[str | None, str, str]:
    """Keep identity-bearing query strings, except on Zhihu's path-based column links."""
    parts = urlsplit(url)
    query = "" if parts.hostname == "zhuanlan.zhihu.com" and re.fullmatch(r"/p/\d+/?", parts.path) else parts.query
    return parts.hostname, parts.path.rstrip("/"), query


def read_clipping(path: Path, url: str) -> dict:
    """Read Markdown exported from the original article by a browser clipper."""
    try:
        metadata, body = read_markdown(path)
    except YAMLError as exc:
        raise ValueError(f"invalid clipping frontmatter in {path}") from exc
    source = metadata.get("source") or metadata.get("source_url") or metadata.get("url")
    if not isinstance(source, str) or page_address(source) != page_address(url):
        raise ValueError("the clipping's frontmatter must identify the original article (source, source_url or url)")
    author = metadata.get("author")
    if isinstance(author, list):
        author = ", ".join(name.strip("[] ") for name in author if isinstance(name, str) and name.strip("[] "))
    elif isinstance(author, str):
        author = author.strip("[] ")
    return {
        "title": metadata.get("title"),
        "content": body,
        "author": author,
        "description": metadata.get("description"),
        "published": metadata.get("published_at") or metadata.get("published"),
    }


def published_date(value) -> str | None:
    """The page's own publication date as YYYY-MM-DD, or None when defuddle found none."""
    text = str(value or "").strip()
    if PUBLISHED_DATE.fullmatch(text):
        return text
    if match := re.match(r"\d{4}-\d{2}-\d{2}", text):
        return match[0]
    for pattern in DATE_FORMATS:
        try:
            return datetime.strptime(text, pattern).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def author_name(data: dict) -> str | None:
    """defuddle's author, else the page's author meta tag or schema.org author."""
    if isinstance(data.get("author"), str) and data["author"].strip():
        return data["author"].strip()
    for tag in data.get("metaTags") or []:
        if (tag.get("name") or tag.get("property")) in {"author", "article:author", "parsely-author", "dc.creator"}:
            content = (tag.get("content") or "").strip()
            if content and not content.startswith(("http://", "https://")):
                return content
    for item in data.get("schemaOrgData") or []:
        authors = item.get("author") if isinstance(item, dict) else None
        authors = authors if isinstance(authors, list) else [authors]
        names = [entry.get("name") if isinstance(entry, dict) else entry for entry in authors]
        names = [name.strip() for name in names if isinstance(name, str) and name.strip()]
        if names:
            return ", ".join(names)
    return None


def frontmatter(fields: dict) -> str:
    """YAML frontmatter with double-quoted strings, matching the existing records."""
    lines = []
    for key, value in fields.items():
        lines.append(f"{key}: {'null' if value is None else json.dumps(value, ensure_ascii=False)}")
    return "---\n" + "\n".join(lines) + "\n---\n"


def create_post(repo: Path, slug: str, url: str, data: dict, now: datetime,
                published: str | None = None, author: str | None = None, *,
                archived_from: str | None = None, extractor: str = "defuddle") -> list[str]:
    """Write the archive, public record and draft; return notes on fields to check by hand."""
    if not SLUG.fullmatch(slug):
        raise ValueError("slug must use lowercase letters, digits and hyphens")
    archive_dir = repo / "sources/archive/orig"
    if not archive_dir.is_dir():
        raise ValueError("sources/archive/orig is missing; clone blog-sources first: git clone https://github.com/QianKuang8/blog-sources.git sources/archive")
    targets = [archive_dir / f"{slug}.md", repo / "sources/orig" / f"{slug}.md", repo / "content/posts" / f"{slug}.md"]
    if existing := [str(path.relative_to(repo)) for path in targets if path.exists()]:
        raise ValueError(f"already exists: {', '.join(existing)}")
    raw_title = data.get("title")
    title = raw_title.strip() if isinstance(raw_title, str) else ""
    body = (data.get("content") or "").strip()
    if not title or not body:
        raise ValueError("extraction returned no title or no text; record the URL in sources/failed/failed-sources.md")
    if page_address(url)[0] == "zhuanlan.zhihu.com" and body.lstrip("# \t").startswith(
        ("知乎，让每一次点击都充满意义", "你似乎来到了没有知识存在的荒原")
    ):
        raise ValueError("Zhihu returned a verification or error page")
    notes = []
    if archived_from:
        notes.append("verify the alternative against the original and record the evidence and any omissions in extraction_note")
    else:
        published = published or published_date(data.get("published"))
    if published is None:
        notes.append("published_at is null: check the original for its publication date, then pass --published YYYY-MM-DD if confirmed")
    elif not PUBLISHED_DATE.fullmatch(published):
        raise ValueError('--published must be "YYYY-MM-DD", "YYYY-MM" or "YYYY"')
    if not archived_from:
        author = author or author_name(data)
    if author is None:
        notes.append("author is unknown: add the author or publisher to the archive, then rerun scripts/source_record.py")
    raw_description = data.get("description")
    description = raw_description.strip() if isinstance(raw_description, str) else ""
    if not description:
        notes.append("description is empty: summarise the original in the archive frontmatter before publishing")
    images, placeholders = archive_images(body)
    if images:
        image_source = "the alternative" if archived_from else "the original"
        notes.append(f"{image_source} has {len(images)} image(s), listed in the draft: add the useful ones with scripts/add_image.py, or record image_note")
    if placeholders:
        notes.append(f"{placeholders} image placeholder(s) have no address: take each image's src from the page and write ![title](URL) in the archive")
    domain = "" if archived_from else (data.get("domain") or "").strip()
    domain = domain or urlsplit(url).netloc.removeprefix("www.")
    record = {"title": title, "source_url": url, "domain": domain}
    if author:
        record["author"] = author
    record.update(
        published_at=published, description=description,
        retrieved_at=now.isoformat(timespec="seconds"), extractor=extractor,
    )
    alternative_link = ""
    if archived_from:
        record.update(
            archived_from=archived_from,
            extraction_note="使用指定的替代页面提取正文，待核对与原文的一致性及完整性。",
        )
        alternative_link = f"- [本次归档使用的替代来源]({archived_from})\n"
    archived = frontmatter(record) + "\n" + body + "\n"
    stamp = now.isoformat(timespec="seconds")
    listing = "".join(f"\n   - {image}" for image in images) or "\n   - 提取结果里没有图片；对照原页面，确认没有漏掉图表"
    draft = (
        f"---\ndate: '{stamp}'\nlastmod: '{stamp}'\ndraft: true\n"
        f"title: {json.dumps(title, ensure_ascii=False)}\n"
        'summary: ""\ndescription: ""\ntags: []\ncategories: ["好文分享"]\n'
        'author: "Qian"\nisCJKLanguage: true\nshowToc: true\n---\n\n'
        f"<!-- 依据 sources/archive/orig/{slug}.md 写解读，标准见 BLOG_PROMPTS.md。发布前完成：\n"
        "1. 标题：按 BLOG_PROMPTS.md“标题”改写，来源在前、冒号后写要点；不沿用原题，原题是中文也要改。\n"
        f"2. 配图：先逐张看原文图片，合适的用 scripts/add_image.py 保存；原图不合适或原文没图而正文适合画图时，可以重绘或本文绘制（BLOG_PROMPTS.md“配图要求”）；原文有图而一张不用时，在归档 frontmatter 写 image_note。{listing}\n"
        "3. 删去这段注释和 draft。 -->\n\n"
        f"## 原文\n\n- [{title}{f' — {author}' if author else ''}]({url})\n"
        f"{alternative_link}"
    )
    for path, text in zip(targets, (archived, public_record(archived), draft)):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slug", help="article slug, shared by the post, record and archive")
    parser.add_argument("url", help="original article URL")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--from-json", type=Path, help="read saved `defuddle parse --json --md` output instead of running defuddle")
    inputs.add_argument("--from-markdown", type=Path, help="import a browser clipping of the original with title and source frontmatter")
    parser.add_argument("--via", help="use a verified alternative URL while keeping the original URL in the source record")
    parser.add_argument("--published", help="the page's own publication date when defuddle misses it (YYYY-MM-DD, YYYY-MM or YYYY)")
    parser.add_argument("--author", help="author or publisher when defuddle misses it")
    args = parser.parse_args()
    if args.via and args.from_markdown:
        parser.error("--from-markdown expects a clipping of the original; use --via with a URL or --from-json")
    direct_zhihu = False
    try:
        original = page_address(args.url)
        direct_zhihu = original[0] == "zhuanlan.zhihu.com" and not (args.via or args.from_json or args.from_markdown)
        if args.via:
            alternative = urlsplit(args.via)
            if alternative.scheme not in {"http", "https"} or not alternative.hostname or page_address(args.via) == original:
                raise ValueError("--via must be a different HTTP(S) article URL")
        if args.from_markdown:
            data = read_clipping(args.from_markdown, args.url)
        elif args.from_json:
            data = json.loads(args.from_json.read_text(encoding="utf-8"))
        else:
            data = run_defuddle(args.via or args.url)
        notes = create_post(
            REPO, args.slug, args.url, data, datetime.now(LOCAL), args.published, args.author,
            archived_from=args.via, extractor="manual-local-markdown" if args.from_markdown else "defuddle",
        )
    except (OSError, ValueError) as exc:
        print(f"new_post: {exc}", file=sys.stderr)
        if direct_zhihu:
            print("知乎原页提取失败。可以用 --from-markdown 导入原文剪藏，或用 --via 指定已核对的同文转载。", file=sys.stderr)
        return 1
    for path in (f"sources/archive/orig/{args.slug}.md", f"sources/orig/{args.slug}.md", f"content/posts/{args.slug}.md"):
        print(f"wrote {path}")
    for note in notes:
        print(f"check: {note}")
    print(f"next: follow the checklist at the top of content/posts/{args.slug}.md (own title, images), run scripts/build_site.py, "
          f"then commit sources/archive (orig/{args.slug}.md) before this repository")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
