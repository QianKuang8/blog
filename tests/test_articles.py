"""Tests for the checks on rendered articles: Markdown goes through Hugo with the site's own render hooks."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from check_articles import check_articles
from content_model import Repository
from site_output import Site

PAGE = ('<!doctype html><link rel="canonical" href="{{ .Permalink }}"><a href="https://example.com/original">Source line</a>'
        '<div class="post-content prose">{{ .Content }}</div>')


@unittest.skipUnless(shutil.which("hugo"), "Hugo is required to render the articles")
class ArticleTests(unittest.TestCase):
    def setUp(self):
        # Isolate fixture repos from machine-level hooks and background tracers.
        git_environment = patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull})
        git_environment.start()
        self.addCleanup(git_environment.stop)
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name)
        for directory in ("content/posts", "sources/orig", "sources/video", "config/_default", "layouts/_default", "data", "static/images", "static/pdfs/standalone"):
            (self.repo / directory).mkdir(parents=True)
        shutil.copy(REPO / "data/categories.json", self.repo / "data")
        shutil.copytree(REPO / "layouts/_default/_markup", self.repo / "layouts/_default/_markup")
        config = yaml.safe_load((REPO / "config/_default/config.yaml").read_text(encoding="utf-8"))
        settings = {"baseURL": "https://example.com/blog/", "disableKinds": ["taxonomy", "term", "rss", "sitemap"],
                    "markup": config["markup"], "module": config["module"]}
        (self.repo / "config/_default/config.yaml").write_text(yaml.safe_dump(settings))
        for name in ("single", "list"):
            (self.repo / f"layouts/_default/{name}.html").write_text(PAGE)
        self.metadata = {"date": "2026-01-01T12:00:00+08:00", "title": "Example", "categories": ["原创文章"]}

    def write_markdown(self, path, metadata, body=""):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("---\n" + yaml.safe_dump(metadata, allow_unicode=True) + "---\n" + body, encoding="utf-8")

    def add_source(self, category="好文分享", directory="orig", **fields):
        self.metadata["categories"] = [category]
        self.source = self.repo / "sources" / directory / "example.md"
        self.record = {"title": "Original", "source_url": "https://example.com/original", **fields}
        self.write_markdown(self.source, self.record, "Evidence." if directory == "video" else "")

    def add_image(self, name="example/figure.svg", recorded=False):
        image = self.repo / "static/images" / name
        image.parent.mkdir(parents=True, exist_ok=True)
        image.write_bytes(b"<svg xmlns='http://www.w3.org/2000/svg'/>")
        if recorded:
            self.record.setdefault("image_sources", []).append({"path": f"/images/{name}"})
            self.write_markdown(self.source, self.record)
        return f"/images/{name}"

    def git(self, directory, *args):
        return subprocess.check_output(["git", "-C", str(directory), *args], text=True, stderr=subprocess.DEVNULL).strip()

    def commit_pdf(self, content):
        self.pdf.write_bytes(content)
        self.git(self.pdf_root, "add", "standalone/example.pdf")
        self.git(self.pdf_root, "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "Add fixture")
        return self.git(self.pdf_root, "rev-parse", "HEAD")

    def add_video(self):
        self.add_source("视频笔记", "video", pdf_path="standalone/example.pdf")
        self.pdf_root = self.repo / "static/pdfs"
        self.pdf = self.pdf_root / "standalone/example.pdf"
        for directory in (self.repo, self.pdf_root):
            self.git(directory, "init", "-q")
        commit = self.commit_pdf(b"%PDF-1.4\nFixture PDF bytes\n")
        self.git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{commit},static/pdfs")
        self.urls = [
            "https://example.com/original", "/pdfs/standalone/example.pdf",
            f"https://github.com/QianKuang8/blog-pdfs/blob/{commit[:7]}/standalone/example.pdf",
        ]
        self.body = "\n".join(f"[Link {number}]({url})" for number, url in enumerate(self.urls))

    def failures(self, bodies, after_build=None):
        """Render each body as its own article (all sharing one source record) and return failures per body."""
        shutil.rmtree(self.repo / "content/posts")
        shutil.rmtree(self.repo / "public", ignore_errors=True)
        for number, body in enumerate(bodies):
            self.write_markdown(self.repo / f"content/posts/case-{number}.md", self.metadata, body)
            if self.metadata["categories"] != ["原创文章"]:
                shutil.copy(self.source, self.source.with_name(f"case-{number}.md"))
        subprocess.run(["hugo", "--quiet", "--minify", "--source", str(self.repo)], check=True)
        if after_build:
            after_build()
        found = []
        check_articles(Site(self.repo / "public"), Repository(self.repo), found)
        return ["\n".join(line for line in found if f"/case-{number}.md:" in line) for number in range(len(bodies))]

    def assert_valid(self, *bodies):
        for body, failures in zip(bodies, self.failures(bodies)):
            with self.subTest(body=body):
                self.assertEqual(failures, "")

    def assert_failures(self, *cases):
        """cases: (body, expected messages...)"""
        for (body, *expected), failures in zip(cases, self.failures([body for body, *_ in cases])):
            for message in expected:
                with self.subTest(body=body, message=message):
                    self.assertIn(message, failures)

    def test_images_need_alt_text_in_every_syntax(self):
        path = self.add_image()
        message = f"image {path} needs descriptive alt text"
        self.assert_failures((f"![]({path})", message), (f"![][figure]\n\n[figure]: {path}", message),
                             (f"[![]({path})](https://example.com)", message),
                             (f'<img\n  src="/blog{path}">', message))
        self.assert_valid(f"![Figure]({path})", f"![Figure][figure]\n\n[figure]: {path}", f"`![]({path})`", f"    ![]({path})",
                          f"```html\n<img src=\"{path}\">\n```", f"<!-- ![]({path}) -->")

    def test_images_must_be_stored_on_the_site(self):
        message = "must be stored under static/images/"
        self.assert_failures(("![Figure](https://example.com/figure.png)", message), ("![Figure](figure.png)", message),
                             ('<img alt="Figure" src="https://example.com/figure.png">', message),
                             ("![Figure][figure]\n\n[figure]: https://example.com/figure.png", message))

    def test_only_sourced_articles_need_captions(self):
        path = self.add_image()
        self.assert_valid(f"![Figure]({path})\n\nPlain paragraph.")
        self.add_source()
        self.add_image(recorded=True)
        message = "image figure.svg needs an italic caption paragraph right after it"
        self.assert_failures(
            (f"![Figure]({path})\n\nPlain paragraph.", message), (f"![Figure]({path})\n\n**图 1：加粗不算图注。**", message),
            (f"![Figure]({path})\n\n## Heading\n\n*图 1：原图。*", message), (f"![Figure]({path})\n\n*图 1：原图。* 后面还有正文。", message),
            (f"![Figure][figure]\n\nPlain paragraph.\n\n[figure]: {path}", message))
        self.assert_valid(f"![Figure]({path})\n\n*图 1：原图，来源：[Original](https://example.com/original)。*",
                          f"![Figure]({path})\n\n_图 1：原图，含 `code` 与 **重点**。_")

    def test_captions_name_figure_number_and_label(self):
        self.add_source()
        path = self.add_image(recorded=True)
        figure = f"![Figure]({path})\n\n"
        label = "must start with 图 N："
        self.assert_failures((figure + "*图：重绘。*", label), (figure + "*图 1：原文配图，来源同上。*", label), (figure + "*根据原文整理。*", label),
                             (figure + "*图 2：原图。*", "should be numbered 图 1"),
                             (figure + "*图 1：原图。*\n\n" + figure + "*图 1：原图。*", "should be numbered 图 2"))
        self.assert_valid(*(figure + f"*图 1：{name}，来源同上。*" for name in ("原图", "原页面图表截图", "局部截取", "重绘", "本文绘制")))

    def test_figures_and_image_sources_must_match(self):
        self.add_source()
        path = self.add_image()
        inline, reference = f"![Figure]({path})\n\n*图 1：原图。*", f"![Figure][figure]\n\n*图 1：原图。*\n\n[figure]: {path}"
        message = f"image {path} is missing from image_sources in sources/orig/case-"
        self.assert_failures((inline, message), (reference, message))
        self.add_image(recorded=True)
        self.assert_valid(inline, reference)
        self.add_image("example/other.svg", recorded=True)
        self.assert_failures((inline, "image_sources lists /images/example/other.svg, but the article does not use it"))

    def test_related_records_may_cover_a_figure(self):
        self.add_source(related_sources=["part-two"])
        path = self.add_image()
        self.write_markdown(self.repo / "sources/orig/part-two.md", {"title": "Part two", "image_sources": [{"path": path}]})
        self.assert_valid(f"![Figure]({path})\n\n*图 1：原图。*")

    def test_original_images_need_a_choice_when_the_archive_is_cloned(self):
        self.add_source()
        archive = self.repo / "sources/archive/orig/case-0.md"
        image = "Text.\n\n![Architecture](https://example.com/architecture.png)\n"
        self.assert_valid("Text.")  # without the private archive there is nothing to compare
        for archived, expected in ((image + "\n<img src='https://example.com/b.png'>\n", "the original has 2 image(s) but the article uses none"),
                                   ("【2†Image†cdn.example.com】\n", "the original has 1 image(s) but the article uses none")):
            self.write_markdown(archive, self.record, archived)
            self.assert_failures(("Text.", expected))
        # Video embeds are not images.
        self.write_markdown(archive, self.record, "Text.\n\n![](https://www.youtube.com/watch?v=abc)\n")
        self.assert_valid("Text.")
        # Using a figure, or a note saying why none is used, settles it.
        self.write_markdown(archive, self.record, image)
        path = self.add_image(recorded=True)
        self.assert_valid(f"![Figure]({path})\n\n*图 1：原图。*")
        self.add_source(image_note="原文只有一张装饰性封面图，不选用。")
        self.assert_valid("Text.")

    def test_only_drafts_and_future_articles_may_be_missing(self):
        self.assertIn("was not generated", self.failures(["Text."], lambda: shutil.rmtree(self.repo / "public/posts"))[0])
        for changes in ({"draft": True}, {"date": "2999-01-01T12:00:00+08:00"}):
            with self.subTest(changes=changes):
                self.metadata.update(changes)
                self.assert_valid("Text.")

    # Video notes.

    def test_video_links_count_in_every_syntax(self):
        self.add_video()
        definitions = "\n".join(f"[ref{number}]: {url}" for number, url in enumerate(self.urls))
        self.assert_valid(
            self.body, "[Original][REF0]\n\n[ref1][]\n\n[ref2]\n\n" + definitions,
            "".join(f'<a href="{"/blog" if url.startswith("/") else ""}{url}">Link</a>' for url in self.urls),
            self.body + "\n[Further reading](https://github.com/QianKuang8/blog-pdfs/blob/main/standalone/other.pdf)")

    def test_code_comments_and_unused_definitions_are_not_links(self):
        self.add_video()
        missing = [f"missing {kind} link" for kind in ("site PDF", "fixed GitHub PDF", "original video")]
        definitions = "\n".join(f"[ref{number}]: {url}" for number, url in enumerate(self.urls))
        self.assert_failures(*((body, *missing) for body in (
            "\n".join(f"`{line}`" for line in self.body.splitlines()), f"<!--\n{self.body}\n-->", f"```markdown\n{self.body}\n```",
            "<pre><code>" + "".join(f'<a href="{url}">Link</a>' for url in self.urls) + "</code></pre>", "Article body.\n\n" + definitions)))

    def test_wrong_video_links_are_reported(self):
        self.add_video()
        site_pdf, pinned = self.urls[1:]
        self.assert_failures(
            (self.body.replace(f"({site_pdf})", "(/pdfs/standalone/wrong.pdf)"), "missing site PDF link"),
            (self.body.replace(f"({site_pdf})", f"(javascript:{site_pdf})"), "missing site PDF link"),
            (self.body.replace(pinned, pinned.replace(pinned.split("/")[-3], "main")), "GitHub PDF link must pin a commit"),
            (self.body.replace(pinned, pinned.replace(pinned.split("/")[-3], "0" * 40)), "cannot resolve PDF commit/file locally"),
            (self.body.replace(pinned, "https://github.com/QianKuang8/blog-pdfs/blob/main/standalone/other.pdf"), "missing fixed GitHub PDF link"))

    def test_fixed_link_must_match_current_pdf_bytes(self):
        self.add_video()
        self.commit_pdf(b"%PDF-1.4\nChanged PDF bytes\n")
        self.assert_failures((self.body, "GitHub PDF link points to different PDF bytes"))
        self.pdf.write_bytes(b"uncommitted")
        self.assert_failures((self.body, "PDF bytes differ from the PDF submodule HEAD"))

    def test_generated_pdf_bytes_are_compared(self):
        self.add_video()
        output = self.repo / "public/pdfs/standalone/example.pdf"
        self.assertIn("generated PDF is missing or differs", self.failures([self.body], lambda: output.write_bytes(b"corrupt"))[0])


if __name__ == "__main__":
    unittest.main()
