#!/usr/bin/env python3
"""Validate generated Hugo output: articles, links, canonical URLs, search index and navigation data."""

from __future__ import annotations

import argparse
from datetime import date, timedelta
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from check_articles import check_articles
from content_model import Post, Repository, aware_datetime
from site_output import Site


REPO = Path(__file__).resolve().parents[1]
REQUIRED_OUTPUTS = (
    "index.html", "404.html", "archives/index.html", "categories/index.html", "search/index.html",
    "tags/index.html", "topics/index.html", "learning/index.html", "posts/index.html", "concepts/index.html", "sources/index.html", "robots.txt", "sitemap.xml", "index.json",
)
LEARNING_GROUPS = ("pending", "done")
# Sections besides articles that search covers, with the label a result shows.
GUIDE_SECTIONS = {"topics": "专题", "concepts": "概念"}


def generated_posts(site: Site, repo: Repository, failures: list[str]) -> list[Post]:
    """The posts in this build (drafts, future and expired posts may be absent)."""
    failures.extend(f"{path.relative_to(repo.root)}: {message}" for path, message in repo.unreadable_posts.items())
    posts = [post for post in repo.posts if site.exists(post.output)]
    if not posts:
        failures.append("posts: no article pages were generated")
    return posts


def check_required_outputs(site: Site, repo: Repository, failures: list[str]) -> None:
    for path in (*REQUIRED_OUTPUTS, *(f"categories/{term}/index.html" for term in repo.categories)):
        if not site.exists(path):
            failures.append(f"{path}: should be generated")


def check_canonicals(site: Site, failures: list[str]) -> None:
    """Every page names one canonical URL; real pages (pagers included) name themselves."""
    for path in site.html_paths():
        page = site.page(path)
        if len(page.canonical_urls) != 1:
            failures.append(f"{path}: should have exactly one canonical URL")
            continue
        # Redirects name their replacement.
        if page.is_redirect:
            continue
        if not site.same_url(page.canonical_url, site.url_of(path)):
            failures.append(f"{path}: canonical URL should be {site.url_of(path)}")


def check_languages(site: Site, language: str | None, failures: list[str]) -> None:
    """Every page, redirects included, declares the configured languageCode."""
    for path in site.html_paths():
        if site.page(path).lang != language:
            failures.append(f"{path}: <html lang> should be {language} (languageCode in config/_default/config.yaml)")


def check_page_titles(site: Site, failures: list[str]) -> None:
    for path in site.html_paths():
        page = site.page(path)
        if not page.is_redirect and page.h1_count != 1:
            failures.append(f"{path}: should have exactly one h1, found {page.h1_count}")


def check_local_references(site: Site, failures: list[str]) -> None:
    home = urlsplit(site.home_url)
    root = site.root.resolve()
    for path in site.html_paths():
        for tag, attribute, reference in site.page(path).references:
            try:
                raw = urlsplit(reference)
                resolved = urlsplit(urljoin(site.url_of(path), reference))
            except ValueError:
                failures.append(f"{path}: invalid {tag}[{attribute}] URL: {reference}")
                continue
            if (raw.scheme and raw.scheme not in {"http", "https"}) or not raw.path:
                continue
            if (resolved.scheme, resolved.netloc) != (home.scheme, home.netloc):
                continue
            target = site.resolve(reference, path)
            if target is None:
                # Absolute URLs may name other sites on this origin; relative ones must keep the base path.
                if not raw.netloc:
                    failures.append(f"{path}: {tag}[{attribute}] is outside the site path {site.base_path}: {reference}")
                continue
            file = root / target
            if file.is_dir():
                file /= "index.html"
            if not (file.resolve().is_relative_to(root) and file.is_file()):
                failures.append(f"{path}: {tag}[{attribute}] target does not exist: {reference}")


def check_sitemap(site: Site, failures: list[str]) -> None:
    try:
        sitemap = ElementTree.fromstring(site.read("sitemap.xml"))
    except ElementTree.ParseError as error:
        failures.append(f"sitemap.xml: invalid XML: {error}")
        return
    for element in sitemap.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc":
            continue
        url = (element.text or "").strip()
        target = site.resolve(url)
        if target is None or not site.exists(target):
            failures.append(f"sitemap.xml: {url} is not a generated page")
        elif target.endswith(".html") and (site.page(target).is_noindex or site.page(target).is_redirect):
            failures.append(f"sitemap.xml: {url} is noindex or a redirect; exclude it with sitemap.disable")


def check_structured_data(site: Site, posts: list[Post], failures: list[str]) -> None:
    articles_pages = {post.output for post in posts}
    for path in site.html_paths():
        items = []
        for script in site.page(path).json_ld:
            try:
                items.append(json.loads(script))
            except json.JSONDecodeError as error:
                failures.append(f"{path}: invalid JSON-LD: {error}")
        articles = [item for item in items if isinstance(item, dict) and item.get("@type") == "BlogPosting"]
        if path not in articles_pages:
            if articles:
                failures.append(f"{path}: only article pages should describe a BlogPosting")
            continue
        if len(articles) != 1:
            failures.append(f"{path}: should contain exactly one BlogPosting")
            continue
        try:
            published = aware_datetime(articles[0].get("datePublished"))
            modified = aware_datetime(articles[0].get("dateModified"))
            if published.year == 1 or modified < published:
                raise ValueError("zero or reversed dates")
        except (ValueError, TypeError):
            failures.append(f"{path}: BlogPosting needs real datePublished <= dateModified with timezones")


def check_search_index(site: Site, posts: list[Post], failures: list[str]) -> None:
    try:
        index = json.loads(site.read("index.json"))
    except json.JSONDecodeError as error:
        failures.append(f"index.json: invalid JSON: {error}")
        return
    if not isinstance(index, list):
        failures.append("index.json: should contain a list")
        return
    expected = {unquote(site.url_of(post.output)): post.category["label"] for post in posts if post.category}
    # Search also matches the original's title, so each article carries its source record's title.
    sources = {unquote(site.url_of(post.output)): post.record.get("title") or "" for post in posts}
    seen = []
    for number, item in enumerate(index):
        fields = ("title", "content", "summary", "permalink", "category", "date")
        if (
            not isinstance(item, dict)
            or not all(isinstance(item.get(field), str) for field in fields)
            or not isinstance(item.get("tags"), list)
            or not all(isinstance(tag, str) and tag.strip() for tag in item["tags"])
        ):
            failures.append(f"index.json item {number}: needs string {', '.join(fields)} and a list of tags")
            continue
        url = unquote(item["permalink"])
        seen.append(url)
        if url in expected:
            if item["category"] != expected[url]:
                failures.append(f"index.json item {number}: category should be {expected[url]}")
            try:
                date.fromisoformat(item["date"])
            except ValueError:
                failures.append(f"index.json item {number}: should include the publication date")
            if item.get("source_title", "") != sources.get(url, ""):
                failures.append(f"index.json item {number}: source_title should be {sources.get(url) or 'empty'}, as in its source record")
        elif not any(item["category"] == label and f"/{section}/" in urlsplit(url).path for section, label in GUIDE_SECTIONS.items()):
            failures.append(f"index.json item {number}: should be an article, a topic or a concept")
    if len(seen) != len(set(seen)):
        failures.append("index.json: should not repeat URLs")
    for url in sorted(set(expected) - set(seen)):
        failures.append(f"index.json: missing article {url}")


def check_article_types(site: Site, posts: list[Post], failures: list[str]) -> None:
    """Article type labels derive from data/categories.json and book source records."""
    for post in posts:
        if post.category is None:
            failures.append(f"{post.output}: needs exactly one registered category")
            continue
        term = post.category["term"]
        label = post.category.get("articleType") or post.category["label"]
        if post.is_book and post.category.get("bookType"):
            label = post.category["bookType"]
        links = [
            (attrs, text) for attrs, text in site.page(post.output).links
            if "article-type" in (attrs.get("class") or "").split()
        ]
        if len(links) != 1 or links[0][0].get("data-category-term") != term or links[0][1] != label:
            failures.append(f"{post.output}: should show one article type {label} for category {term}")
        elif site.resolve(links[0][0].get("href") or "", post.output) != f"categories/{term}/index.html":
            failures.append(f"{post.output}: article type should link to categories/{term}/")


def check_source_lines(site: Site, posts: list[Post], failures: list[str]) -> None:
    """A post with a source record links it once in the margin and appears once on /sources/; other posts do neither."""
    listed = [site.resolve(attrs.get("href") or "", "sources/index.html") for attrs, _ in site.page("sources/index.html").links_with("data-source-item")]
    if sorted(map(str, listed)) != sorted(post.output for post in posts if post.record.get("source_url")):
        failures.append("sources/index.html: should list every article with a source record exactly once")
    for post in posts:
        url = post.record.get("source_url")
        links = [unquote(attrs.get("href") or "") for attrs, _ in site.page(post.output).links_with("data-source-link")]
        if links != ([unquote(url)] if url else []):
            failures.append(f"{post.output}: source line should link {url} once" if url else f"{post.output}: should not show a source line")


def check_copy_buttons(site: Site, posts: list[Post], failures: list[str]) -> None:
    """Each post copies "title URL" of itself, and of its original when it has a source record."""
    for post in posts:
        expected = [f"{post.metadata.get('title')} {unquote(site.url_of(post.output))}"]
        if url := post.record.get("source_url"):
            expected.append(f"{post.record.get('title')} {url}")
        actual = [unquote(text) for text in site.page(post.output).copy_texts]
        if sorted(actual) != sorted(unquote(text) for text in expected):
            failures.append(f"{post.output}: copy buttons should copy {expected}, found {actual}")


def check_reading_paths(site: Site, repo: Repository, failures: list[str]) -> None:
    """Topic directories, backlinks, previous and next reads follow data/reading_paths.json."""
    memberships: dict[str, list[str]] = {}
    for definition in repo.reading_paths:
        topic = definition["topic"].strip("/")
        topic_slug = topic.rsplit("/", 1)[-1]
        posts = [entry["post"].strip("/") for group in definition["groups"] for entry in group["entries"]]
        directory = [attrs.get("data-reading-path-post") for attrs, _ in site.page(f"{topic}/index.html").links_with("data-reading-path-post")]
        if directory != [post.rsplit("/", 1)[-1] for post in posts]:
            failures.append(f"{topic}: directory should list its posts in reading order")
        for index, post in enumerate(posts):
            memberships.setdefault(post, []).append(topic_slug)
            page_path = f"{post}/index.html"
            page = site.page(page_path)
            homes = [attrs for attrs, _ in page.links if attrs.get("data-reading-path-home") == topic_slug]
            nexts = [attrs for attrs, _ in page.links if attrs.get("data-reading-path-next") == topic_slug]
            prevs = [attrs for attrs, _ in page.links if attrs.get("data-reading-path-prev") == topic_slug]
            if len(homes) != 1 or site.resolve(homes[0].get("href") or "", page_path) != f"{topic}/index.html":
                failures.append(f"{post}: should link back to {topic} once")
            following = [f"{posts[index + 1]}/index.html"] if index + 1 < len(posts) else []
            if [site.resolve(attrs.get("href") or "", page_path) for attrs in nexts] != following:
                failures.append(f"{post}: next read in {topic} should be {following[0] if following else 'absent'}")
            preceding = [f"{posts[index - 1]}/index.html"] if index else []
            if [site.resolve(attrs.get("href") or "", page_path) for attrs in prevs] != preceding:
                failures.append(f"{post}: previous read in {topic} should be {preceding[0] if preceding else 'absent'}")
    for path in sorted(site.root.glob("posts/*/index.html")):
        post = path.parent.relative_to(site.root).as_posix()
        actual = [attrs["data-reading-path-home"] for attrs, _ in site.page(f"{post}/index.html").links_with("data-reading-path-home")]
        if sorted(actual) != sorted(memberships.get(post, [])):
            failures.append(f"{post}: reading navigation should match its topic memberships")


def check_related_posts(site: Site, posts: list[Post], failures: list[str]) -> None:
    """Related posts share a tag, skip next reads, and appear whenever a candidate exists."""
    topics = {post.output: set(post.metadata.get("tags") or []) for post in posts}
    for post in posts:
        page = site.page(post.output)
        nexts = {site.resolve(attrs.get("href") or "", post.output) for attrs, _ in page.links_with("data-reading-path-next")}
        related = [site.resolve(attrs.get("href") or "", post.output) for attrs, _ in page.links_with("data-related-post")]
        candidates = {output for output, tags in topics.items() if tags & topics[post.output]} - {post.output} - nexts
        if len(related) > 3 or len(related) != len(set(related)):
            failures.append(f"{post.output}: related posts should list at most three distinct articles")
        for target in related:
            if target not in candidates:
                failures.append(f"{post.output}: related post {target} should be another article sharing a tag, not a next read")
        if candidates and not related:
            failures.append(f"{post.output}: related posts are missing although other articles share its tags")


def check_concepts(site: Site, failures: list[str]) -> None:
    """A concept lists every article its text draws on as evidence, and each of those names the concept."""
    concepts = {path.parent.relative_to(site.root).as_posix() + "/index.html" for path in site.root.glob("concepts/*/index.html")}
    named_by: dict[str, set[str]] = {}
    for concept in sorted(concepts):
        page = site.page(concept)
        if len(page.links_with("data-preview")) < len(page.links_with("data-evidence")):
            failures.append(f"{concept}: links to articles in the text should carry a preview")
        used = {target for link in page.body_links if (target := site.resolve(link, concept)) and re.fullmatch(r"posts/[^/]+/index\.html", target)}
        listed = [site.resolve(attrs.get("href") or "", concept) for attrs, _ in page.links_with("data-evidence")]
        if not used:
            failures.append(f"{concept}: should link the articles it draws on")
        if sorted(map(str, listed)) != sorted(used):
            failures.append(f"{concept}: evidence should list each article linked in the text once")
        for post in used:
            named_by.setdefault(post, set()).add(concept)
    for path in site.root.glob("posts/*/index.html"):
        post = path.relative_to(site.root).as_posix()
        names = {site.resolve(attrs.get("href") or "", post) for attrs, _ in site.page(post).links_with("data-concept-link")}
        if names != named_by.get(post, set()):
            failures.append(f"{post}: related concepts should be {sorted(named_by.get(post, set())) or 'absent'}")


def check_post_neighbours(site: Site, posts: list[Post], failures: list[str]) -> None:
    """Each article links the closest older and newer articles; articles sharing its date may sit on either side."""
    date_of = {}
    for post in posts:
        try:
            date_of[post.output] = aware_datetime(post.metadata.get("date"))
        except (ValueError, TypeError):
            continue  # check_content.py reports dates without a timezone.
    for output, date in date_of.items():
        page = site.page(output)
        for attribute, side, sign in (("data-post-older", "older", -1), ("data-post-newer", "newer", 1)):
            # How far each other article lies on this side; 0 for one sharing the date.
            ahead = {other: (when - date) * sign for other, when in date_of.items() if other != output and (when - date) * sign >= timedelta(0)}
            links = [site.resolve(attrs.get("href") or "", output) for attrs, _ in page.links_with(attribute)]
            if not links:
                if any(distance > timedelta(0) for distance in ahead.values()):
                    failures.append(f"{output}: should link the {side} article")
            elif len(links) > 1 or links[0] not in ahead:
                failures.append(f"{output}: should link one {side} article, not {', '.join(map(str, links))}")
            elif any(timedelta(0) < distance < ahead[links[0]] for distance in ahead.values()):
                failures.append(f"{output}: {side} article should be the closest in time, not {links[0]}")


def check_learning_list(site: Site, repo: Repository, posts: list[Post], failures: list[str]) -> None:
    """Learning state comes from source metadata; article pages stay free of it."""
    edit_base = repo.config["params"]["contentEditURL"].rstrip("/")
    tracked = [post for post in posts if "learning_status" in post.metadata]
    status_of = {post.slug: post.metadata["learning_status"] for post in tracked}
    page = site.page("learning/index.html")
    groups = [group["attrs"].get("data-learning-group") for group in page.learning_groups]
    if sorted(groups) != sorted(LEARNING_GROUPS):
        failures.append("learning/index.html: should have one pending and one done group")
    entries = [attrs.get("data-learning-post") for attrs, _ in page.links_with("data-learning-post")]
    if sorted(entries) != sorted(status_of):
        failures.append("learning/index.html: should list every article with a learning_status exactly once")
    grouped = 0
    for group in page.learning_groups:
        status = group["attrs"].get("data-learning-group")
        for attrs, title in group["links"]:
            slug = attrs.get("data-learning-post")
            if slug is None:
                continue
            grouped += 1
            if slug in status_of and (status_of[slug] != status or attrs.get("data-learning-status") != status):
                failures.append(f"learning/index.html: {slug} belongs in the {status_of[slug]} group")
            href = attrs.get("href") or ""
            if not title or urlsplit(href).query or site.resolve(href, "learning/index.html") != f"posts/{slug}/index.html":
                failures.append(f"learning/index.html: {slug} should link to its ordinary article URL")
    if grouped != len(entries):
        failures.append("learning/index.html: every article should sit inside one learning group")
    edits: dict[str, list[str]] = {}
    for attrs, _ in page.links_with("data-learning-edit"):
        edits.setdefault(attrs["data-learning-edit"] or "", []).append(unquote(attrs.get("href") or ""))
    for post in tracked:
        expected = f"{edit_base}/{post.path.relative_to(repo.root / 'content').as_posix()}"
        if edits.get(post.slug) != [expected]:
            failures.append(f"learning/index.html: {post.slug} needs one GitHub edit link to {expected}")
    for post in posts:
        if site.page(post.output).learning_controls:
            failures.append(f"{post.output}: article pages should not contain learning controls or status")
    pending = str(sum(status == "pending" for status in status_of.values()))
    nav = site.page("index.html").links_with("data-learning-nav")
    if len(nav) != 1 or nav[0][0].get("data-pending-count") != pending or site.resolve(nav[0][0].get("href") or "", "index.html") != "learning/index.html":
        failures.append(f"index.html: navigation should link to the learning list with pending count {pending}")


def check_site(site_dir: Path, repo: Repository | None = None, base_url: str | None = None) -> list[str]:
    failures: list[str] = []
    site = Site(site_dir)
    repo = repo or Repository(REPO)
    expected_home = base_url or repo.config["baseURL"]
    if site.home_url.rstrip("/") != expected_home.rstrip("/"):
        return [f"index.html: canonical URL should be the site base URL {expected_home}"]
    posts = generated_posts(site, repo, failures)
    check_articles(site, repo, failures)
    check_required_outputs(site, repo, failures)
    check_canonicals(site, failures)
    check_languages(site, repo.config.get("languageCode"), failures)
    check_page_titles(site, failures)
    check_local_references(site, failures)
    check_sitemap(site, failures)
    check_structured_data(site, posts, failures)
    check_search_index(site, posts, failures)
    check_article_types(site, posts, failures)
    check_source_lines(site, posts, failures)
    check_copy_buttons(site, posts, failures)
    check_reading_paths(site, repo, failures)
    check_related_posts(site, posts, failures)
    check_concepts(site, failures)
    check_post_neighbours(site, posts, failures)
    check_learning_list(site, repo, posts, failures)
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site_dir", nargs="?", type=Path, default=Path("public"))
    parser.add_argument("--base-url", help="the baseURL the site was built with (default: config baseURL)")
    args = parser.parse_args(argv)
    failures = check_site(args.site_dir, base_url=args.base_url)
    if failures:
        print("Site validation failed:")
        print("\n".join(f"- {failure}" for failure in failures))
        return 1
    print("Site validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
