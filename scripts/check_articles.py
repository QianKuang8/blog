"""Check each generated article against its source record: figures, captions, video links and PDFs.

Reading Hugo's output instead of the Markdown means every syntax Hugo accepts is covered:
inline and reference links, raw HTML, code that only looks like a link.
"""

from __future__ import annotations

from datetime import datetime, timezone
import filecmp
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

from content_model import Post, Repository, archive_images, aware_datetime
from site_output import Site


PDF_REPOSITORY = "https://github.com/QianKuang8/blog-pdfs/blob/"
# Captions in sourced articles name the figure and how it was obtained (see BLOG_PROMPTS.md).
CAPTION_LABEL = re.compile(r"图 (\d+)：(?:原图|原页面图表截图|局部截取|重绘|本文绘制)[，。]")


def git(path: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "git command failed")
    return result.stdout.strip()


def recorded_images(record: dict) -> set[str]:
    """Paths listed in image_sources; check_content.py validates the entries themselves."""
    entries = record.get("image_sources")
    entries = entries if isinstance(entries, list) else []
    return {entry["path"] for entry in entries if isinstance(entry, dict) and isinstance(entry.get("path"), str)}


class ArticleChecker:
    """Each check_* method appends to failures, naming the source file to edit."""

    def __init__(self, site: Site, repo: Repository, failures: list[str]) -> None:
        self.site = site
        self.repo = repo
        self.failures = failures
        self.pdf_root = repo.root / "static/pdfs"
        self.pdf_git_error: str | None = None
        self.pdf_git_checked = False

    def fail(self, path: Path, message: str) -> None:
        self.failures.append(f"{path.relative_to(self.repo.root)}: {message}")

    def resolve(self, url: str, post: Post) -> str | None:
        try:
            return self.site.resolve(url, post.output)
        except ValueError:
            return None  # check_local_references reports malformed URLs

    def check(self, post: Post) -> None:
        if not self.site.exists(post.output):
            self.check_missing_page(post)
            return
        used = self.check_figures(post)
        if post.record_path is None:
            return
        self.check_captions(post)
        if not post.record:
            return
        if post.is_video:
            self.check_video(post)
        else:
            self.check_image_sources(post, used)

    def check_missing_page(self, post: Post) -> None:
        """Only drafts and future-dated posts may be absent from the build."""
        try:
            due = aware_datetime(post.metadata.get("date")) <= datetime.now(timezone.utc)
        except (ValueError, TypeError):
            return  # check_content.py reports the date
        if due and not post.is_draft:
            self.fail(post.path, f"was not generated at {post.output}")

    # Figures.

    def check_figures(self, post: Post) -> set[str]:
        """Every image has alt text and is a site image; returns the /images/... paths used."""
        used = set()
        for figure in self.site.page(post.output).figures:
            target = self.resolve(figure.source, post)
            local = target is not None and target.startswith("images/")
            name = f"/{target}" if local else figure.source
            if not figure.alt.strip():
                self.fail(post.path, f"image {name} needs descriptive alt text")
            if local:
                used.add(name)
            else:
                self.fail(post.path, f"image {name} must be stored under static/images/ and written as /images/...")
        return used

    def check_captions(self, post: Post) -> None:
        """Sourced articles caption every figure as 图 N：<label>, numbered in order."""
        for number, figure in enumerate(self.site.page(post.output).figures, 1):
            name = unquote(urlsplit(figure.source).path).rsplit("/", 1)[-1]
            if not figure.caption:
                self.fail(post.path, f"image {name} needs an italic caption paragraph right after it, stating what it shows and where it comes from")
            elif not (label := CAPTION_LABEL.match(figure.caption)):
                self.fail(post.path, f"caption of {name} must start with 图 N：followed by 原图, 原页面图表截图, 局部截取, 重绘 or 本文绘制")
            elif int(label[1]) != number:
                self.fail(post.path, f"caption of {name} should be numbered 图 {number} (figures are numbered in order)")

    def check_image_sources(self, post: Post, used: set[str]) -> None:
        """image_sources lists exactly the figures an article uses."""
        source = post.record_path
        own = recorded_images(post.record)
        recorded = set(own)
        related = post.record.get("related_sources")
        for name in related if isinstance(related, list) else []:
            try:
                recorded |= recorded_images(self.repo.read(source.parent / f"{name}.md")[0])
            except ValueError:
                continue  # reported by check_content.py
        for path in sorted(used - recorded):
            self.fail(post.path, f"image {path} is missing from image_sources in {source.relative_to(self.repo.root)}; for articles, record it in the private archive and run scripts/source_record.py")
        for path in sorted(own - used):
            self.fail(source, f"image_sources lists {path}, but the article does not use it")
        self.check_image_choice(post, used)

    def check_image_choice(self, post: Post, used: set[str]) -> None:
        """An article whose original has images uses some, or says in image_note why none; checked when the private archive is cloned."""
        archived = self.repo.root / "sources/archive/orig" / post.record_path.name
        if used or post.record.get("image_note") or post.is_book or not archived.is_file():
            return
        try:
            originals, placeholders = archive_images(self.repo.read(archived)[1])
        except ValueError:
            return  # reported by check_content.py
        if originals or placeholders:
            self.fail(post.path, f"the original has {len(originals) + placeholders} image(s) but the article uses none; add the useful ones with scripts/add_image.py, or record why none is used in image_note in {archived.relative_to(self.repo.root)} and run scripts/source_record.py")

    # Video notes and their PDFs.

    def check_video(self, post: Post) -> None:
        pdf_path = post.record.get("pdf_path")
        if not isinstance(pdf_path, str) or not (self.pdf_root / pdf_path).is_file():
            return  # reported by check_content.py
        links = self.site.page(post.output).body_links
        if not any(self.resolve(url, post) == f"pdfs/{pdf_path}" for url in links):
            self.fail(post.path, f"missing site PDF link: /pdfs/{pdf_path}")
        # Other PDF links may be useful further reading. Only this article's
        # PDF satisfies its publication contract and undergoes blob comparison.
        github_links = {
            url for url in links
            if url.startswith(PDF_REPOSITORY) and unquote(url[len(PDF_REPOSITORY):]).partition("/")[2].split("#")[0] == pdf_path
        }
        if not github_links:
            self.fail(post.path, f"missing fixed GitHub PDF link: {PDF_REPOSITORY}<commit>/{pdf_path}")
        source_url = post.record.get("source_url")
        if isinstance(source_url, str) and unquote(source_url) not in {unquote(url) for url in links}:
            self.fail(post.path, "missing original video link matching source_url")
        self.check_pdf_history(post, pdf_path, github_links)
        output = self.site.root / "pdfs" / pdf_path
        if not output.is_file() or not filecmp.cmp(self.pdf_root / pdf_path, output, shallow=False):
            self.fail(post.record_path, f"generated PDF is missing or differs from source bytes: pdfs/{pdf_path}")

    def check_pdf_history(self, post: Post, pdf_path: str, github_links: set[str]) -> None:
        """The PDF matches the submodule HEAD, and each pinned GitHub link resolves to the same bytes."""
        if not self.pdf_git_checked:
            self.pdf_git_checked = True
            try:
                entry = git(self.repo.root, "ls-files", "--stage", "static/pdfs")
                if not entry.startswith("160000 ") or Path(git(self.pdf_root, "rev-parse", "--show-toplevel")).resolve() != self.pdf_root.resolve():
                    raise ValueError("static/pdfs must be an initialized Git submodule")
            except ValueError as exc:
                self.pdf_git_error = str(exc)
                self.fail(post.record_path, self.pdf_git_error)
        if self.pdf_git_error:
            return
        try:
            actual_blob = git(self.pdf_root, "hash-object", "--", pdf_path)
            if git(self.pdf_root, "rev-parse", f"HEAD:{pdf_path}") != actual_blob:
                self.fail(post.record_path, "PDF bytes differ from the PDF submodule HEAD; commit the PDF repository first")
        except ValueError as exc:
            self.fail(post.record_path, str(exc))
            return
        for url in sorted(github_links):
            commit = url[len(PDF_REPOSITORY):].partition("/")[0]
            if not re.fullmatch(r"[0-9a-f]{7,40}", commit):
                self.fail(post.path, f"GitHub PDF link must pin a commit: {url}")
                continue
            try:
                git(self.pdf_root, "rev-parse", "--verify", f"{commit}^{{commit}}")
                if git(self.pdf_root, "rev-parse", f"{commit}:{pdf_path}") != actual_blob:
                    self.fail(post.path, f"GitHub PDF link points to different PDF bytes: {url}")
            except ValueError:
                self.fail(post.path, f"cannot resolve PDF commit/file locally: {commit}:{pdf_path}; if shallow, run git -C static/pdfs fetch --unshallow")


def check_articles(site: Site, repo: Repository, failures: list[str]) -> None:
    checker = ArticleChecker(site, repo, failures)
    for post in repo.posts:
        checker.check(post)
