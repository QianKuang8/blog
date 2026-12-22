"""Regression tests for the source checks, using isolated repositories. test_articles.py covers rendered articles."""

from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

import yaml

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
from check_content import style_warnings, validate_content
from content_model import Repository


class ContentValidationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name)
        for directory in ("content/posts/example", "config/_default", "data", "static/pdfs/standalone"):
            (self.repo / directory).mkdir(parents=True)
        for name in ("categories.json", "tag_groups.json"):
            shutil.copy(REPO / "data" / name, self.repo / "data" / name)
        (self.repo / "config/_default/config.yaml").write_text("baseURL: https://example.com/blog/\n")
        self.post = self.repo / "content/posts/example/index.md"
        self.metadata = {
            "date": "2026-01-01T12:00:00+08:00", "lastmod": "2026-01-02T12:00:00+08:00",
            "title": "Example", "summary": "Summary",
            "tags": [], "categories": ["原创文章"],
        }
        self.write_post()

    def write_markdown(self, path, metadata, body="Article body.", flow=False):
        path.write_text("---\n" + yaml.safe_dump(metadata, allow_unicode=True, default_flow_style=flow) + "---\n" + body)

    def write_post(self, body="Article body.", flow=False):
        self.write_markdown(self.post, self.metadata, body, flow)

    def add_source(self, video=False):
        self.metadata["categories"] = ["视频笔记" if video else "好文分享"]
        self.metadata["learning_status"] = "pending"
        self.source = self.post.parent / "source.md"
        self.record = {
            "title": "Original", "source_url": "https://example.com/original",
            "retrieved_at": "2026-01-01T12:00:00+08:00", "description": "Original description",
            "domain": "example.com", "extractor": "defuddle", "published_at": "2026-01-01",
        }
        # Public article records hold metadata only; the article text stays private.
        self.write_markdown(self.source, self.record, "" if not video else "Chapters and evidence.")
        self.write_post()

    def add_video(self):
        self.add_source(video=True)
        self.pdf = self.repo / "static/pdfs/standalone/example.pdf"
        self.pdf.write_bytes(b"%PDF-1.4\n")
        self.record.update(source_type="video", channel="Example channel", duration="30:00", pdf_path="standalone/example.pdf")
        self.write_markdown(self.source, self.record, "Chapters and evidence.")

    def add_image(self, name="figure.svg"):
        (self.post.parent / name).write_bytes(b"<svg xmlns='http://www.w3.org/2000/svg'/>")
        return name

    def record_image(self, path, **changes):
        entry = {
            "title": "Figure 1", "path": path, "source_url": "https://example.com/figure.png",
            "method": "原图文件，未改动", "retrieved_at": "2026-01-01T12:00:00+08:00", **changes,
        }
        self.record.setdefault("image_sources", []).append(entry)
        self.write_markdown(self.source, self.record, "")

    def assert_failure(self, expected):
        self.assertIn(expected, "\n".join(validate_content(self.repo)))

    def test_yaml_block_and_flow_lists_are_supported(self):
        for flow in (False, True):
            with self.subTest(flow=flow):
                self.write_post(flow=flow)
                self.assertEqual(validate_content(self.repo), [])

    def test_unquoted_yaml_timestamp_is_supported(self):
        self.post.write_text(self.post.read_text().replace("'2026-01-01T12:00:00+08:00'", "2026-01-01T12:00:00+08:00"))
        self.assertEqual(validate_content(self.repo), [])

    def test_utc_z_timestamp_is_supported(self):
        self.metadata["date"] = "2026-01-01T04:00:00Z"
        self.write_post()
        self.assertEqual(validate_content(self.repo), [])

    def test_missing_timezone(self):
        self.metadata["date"] = "2026-01-01T12:00:00"
        self.write_post()
        self.assert_failure("date must be an ISO 8601 datetime with a timezone")

    def test_lastmod_before_publication(self):
        self.metadata["lastmod"] = "2025-01-01T12:00:00+08:00"
        self.write_post()
        self.assert_failure("lastmod must not precede date")

    def test_required_fields_and_single_category(self):
        self.metadata.update(title="", categories=["原创文章", "好文分享"])
        self.write_post()
        self.assert_failure("title must be a nonempty string")
        self.assert_failure("categories must be a list containing exactly one")

    def test_duplicate_yaml_keys_fail(self):
        self.post.write_text(self.post.read_text().replace("---\n", "---\ntitle: Duplicate\n", 1))
        self.assert_failure("duplicate YAML key: title")

    def test_published_articles_must_not_be_modified_in_the_future(self):
        self.metadata["lastmod"] = "2999-01-01T12:00:00+08:00"
        self.write_post()
        self.assert_failure("content/posts/example/index.md: lastmod must not be in the future")
        self.metadata["date"] = self.metadata["lastmod"]
        self.write_post()
        self.assertEqual(validate_content(self.repo), [], "a scheduled article may carry its future date")

    def test_incomplete_draft_is_allowed_but_string_draft_is_not(self):
        self.write_markdown(self.post, {"draft": True}, "")
        self.assertEqual(validate_content(self.repo), [])
        self.write_markdown(self.post, {"draft": "true"}, "")
        self.assert_failure("draft must be a YAML boolean")

    def test_learning_status_is_optional_and_accepts_pending_or_done(self):
        self.assertEqual(validate_content(self.repo), [])
        for status in ("pending", "done"):
            with self.subTest(status=status):
                self.metadata["learning_status"] = status
                self.write_post()
                self.assertEqual(validate_content(self.repo), [])

    def test_learning_status_rejects_empty_non_string_and_unknown_values(self):
        for status in (None, "", " ", True, False, 0, 1, [], {}, "unmarked", "Done", "reading"):
            with self.subTest(status=status):
                self.metadata["learning_status"] = status
                self.write_post()
                self.assertEqual(validate_content(self.repo), ["content/posts/example/index.md: learning_status must be pending or done"])

    def test_sourced_articles_need_a_learning_status(self):
        self.add_source()
        del self.metadata["learning_status"]
        self.write_post()
        self.assert_failure("learning_status is required for articles with a source")

    def test_takeaway_is_optional_text(self):
        for takeaway, valid in (("", True), ("一句收获", True), (None, False), (["x"], False)):
            with self.subTest(takeaway=takeaway):
                self.metadata["takeaway"] = takeaway
                self.write_post()
                failures = validate_content(self.repo)
                self.assertEqual(failures, []) if valid else self.assertIn("takeaway must be a string", "\n".join(failures))

    def test_learning_status_follows_explicit_draft_exemption(self):
        self.write_markdown(self.post, {"draft": True, "learning_status": "unfinished"}, "")
        self.assertEqual(validate_content(self.repo), [])
        self.metadata.update(draft=False, learning_status="unfinished")
        self.write_post()
        self.assert_failure("learning_status must be pending or done")

    def test_deleted_original_source(self):
        self.add_source()
        self.assertEqual(validate_content(self.repo), [])
        self.source.unlink()
        self.assert_failure("content/posts/example/source.md")

    def test_source_metadata_is_required(self):
        self.add_source()
        del self.record["retrieved_at"]
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("retrieved_at must be an ISO 8601 datetime")

    def test_article_record_must_not_contain_archived_text(self):
        self.add_source()
        self.write_markdown(self.source, self.record, "Full article text.")
        self.assert_failure("store the article text in the private archive")

    def test_book_and_video_records_need_their_evidence_body(self):
        self.add_source()
        self.record["source_type"] = "book"
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("source record body must not be empty")
        self.add_video()
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("source record body must not be empty")

    def test_related_records_are_checked_like_the_main_one(self):
        self.add_source()
        related = self.post.parent / "source-part-two.md"
        self.write_markdown(related, {**self.record, "title": "Part two"}, "")
        self.assertEqual(validate_content(self.repo), [])
        self.write_markdown(related, {**self.record, "title": ""}, "")
        self.assert_failure("content/posts/example/source-part-two.md: title must be a nonempty string")

    def test_an_articles_folder_holds_only_its_own_files(self):
        self.add_image("unused.svg")
        self.assert_failure("content/posts/example/unused.svg: the article does not use this image")
        self.write_post("![Other](very-unused.svg)")
        self.assert_failure("content/posts/example/unused.svg: the article does not use this image")
        for body in ("![Figure](unused.svg)", "![Figure][ref]\n\n[ref]: unused.svg", '<img alt="Figure" src="unused.svg">'):
            with self.subTest(body=body):
                self.write_post(body)
                self.assertEqual(validate_content(self.repo), [])
        self.add_image(".DS_Store")
        self.assertEqual(validate_content(self.repo), [], "hidden files are not published")
        (self.post.parent / "notes.md").write_text("Notes")
        self.assert_failure("content/posts/example/notes.md: an article's folder holds")
        (self.post.parent / "notes.md").unlink()
        self.write_markdown(self.post.parent / "source.md", {"title": "Original"}, "")
        self.assert_failure("content/posts/example/source.md: articles of this category have no source record")

    def test_an_article_outside_a_folder_is_reported(self):
        self.write_markdown(self.repo / "content/posts/loose.md", self.metadata)
        self.assert_failure("content/posts/loose.md: an article is a folder: move it to content/posts/loose/index.md")

    def test_fields_shared_by_every_article_stay_in_the_site_config(self):
        for key, value in (("author", "Qian"), ("showToc", True), ("description", "Same as the summary")):
            with self.subTest(key=key):
                self.write_markdown(self.post, {**self.metadata, key: value})
                self.assert_failure(f"unknown frontmatter keys ['{key}']")

    def test_unknown_frontmatter_key_fails(self):
        self.metadata["origStatus"] = "available"
        self.write_post()
        self.assert_failure("unknown frontmatter keys ['origStatus']")

    def test_tags_must_be_registered(self):
        self.metadata["tags"] = ["agent", "unregistered"]
        self.write_post()
        self.assert_failure("register new tags")

    def test_links_must_not_hardcode_the_site_path(self):
        self.add_image()
        for body in ("![Figure](/blog/images/example.svg)", '<a href="/blog/posts/other/">Other</a>', "[Home](/blog)",
                     "[Other][ref]\n\n[ref]: /blog/posts/other/", '<img\n  alt="Figure"\n  src="/blog/images/example.svg">'):
            with self.subTest(body=body):
                self.write_post(body)
                self.assert_failure("hardcodes the site path /blog")
        self.write_post("![Figure](figure.svg)\n\n`[code](/blog/x)` [Similar](/blogger/)")
        self.assertEqual(validate_content(self.repo), [])

    def test_source_records_state_their_publication_date(self):
        self.add_source()
        self.assertEqual(validate_content(self.repo), [])
        for value in ("2025", "2025-11", None):
            with self.subTest(value=value):
                self.record["published_at"] = value
                self.write_markdown(self.source, self.record, "")
                self.assertEqual(validate_content(self.repo), [])
        del self.record["published_at"]
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("published_at is required")
        for value in ("Nov 23, 2025", "2025-11-23T00:00:00+00:00", 20251123):
            with self.subTest(value=value):
                self.record["published_at"] = value
                self.write_markdown(self.source, self.record, "")
                self.assert_failure('published_at must be a quoted "YYYY-MM-DD"')
        self.record.update(published_at="2025-11-23", author=["Someone"])
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("author must be a nonempty string")

    def test_avoided_wording_is_rejected_outside_quotes_code_and_links(self):
        for body, expected in (
            ("这才是真正的问题。", "uses “真正” 1 times (allowed 0)"),
            ("把四类方法接成信息流。", "uses “接成/接回/连成” 1 times (allowed 0)"),
            ("不是 A，而是 B。不是 C，而是 D。", "uses “不是……而是” 2 times (allowed 1)"),
            ("适用边界、证据边界、责任边界和统计边界。", "uses “边界” 4 times (allowed 3)"),
        ):
            with self.subTest(body=body):
                self.write_post(body)
                self.assert_failure(expected)
        allowed = "\n\n".join((
            "> 原文：真正的问题在于接回上下文。",
            "`真正` 只是代码。",
            "参见[Agentic Coding 的边界](https://example.com/boundary)。",
            "直接成本、交接成本、拼接成本，不能直接回答；两条曲线连成一条线。",
            "模块边界、服务边界、边界条件和边界情况都是术语。不是 A，而是 B。",
        ))
        self.write_post(allowed)
        self.assertEqual(validate_content(self.repo), [])

    def test_summary_states_the_conclusion_instead_of_describing_the_article(self):
        for summary in ("本文介绍三种压缩做法。", "这篇文章比较三种压缩做法。"):
            with self.subTest(summary=summary):
                self.metadata["summary"] = summary
                self.write_post("正文。")
                self.assert_failure("summary describes the article")
        self.metadata["summary"] = "缓存复用的是完全相同的前缀。"
        self.write_post("本文依据保存的原文。")
        self.assertEqual(validate_content(self.repo), [])

    def test_topic_pages_and_reading_path_reasons_follow_the_wording_rules(self):
        topic = self.repo / "content/topics/example.md"
        topic.parent.mkdir(parents=True)
        self.write_markdown(topic, {"title": "Example path"}, "这才是真正的入口。")
        self.assert_failure("content/topics/example.md: uses “真正” 1 times")
        self.write_markdown(topic, {"title": "Example path"}, "从这里开始读。")
        reason = {"paths": [{"topic": "/topics/example", "groups": [{"title": "Start", "entries": [
            {"post": "/posts/example", "reason": "把两段工作接成一个循环。"}]}]}]}
        (self.repo / "data/reading_paths.json").write_text(json.dumps(reason, ensure_ascii=False), encoding="utf-8")
        self.assert_failure("data/reading_paths.json: reason for /posts/example: uses “接成/接回/连成” 1 times")

    def test_topic_page_dates_must_not_be_in_the_future(self):
        topic = self.repo / "content/topics/example.md"
        topic.parent.mkdir(parents=True)
        self.write_markdown(topic, {"title": "Example path", "lastmod": "2026-01-02T12:00:00+08:00"}, "从这里开始读。")
        self.assertEqual(validate_content(self.repo), [])
        for key in ("lastmod", "date"):
            with self.subTest(key=key):
                self.write_markdown(topic, {"title": "Example path", key: "2999-01-01T12:00:00+08:00"}, "从这里开始读。")
                self.assert_failure(f"content/topics/example.md: {key} is in the future, so Hugo would skip this page")
        self.write_markdown(topic, {"title": "Example path", "lastmod": "2026-01-02"}, "从这里开始读。")
        self.assert_failure("content/topics/example.md: lastmod must be an ISO 8601 datetime with a timezone")

    def test_concept_pages_need_a_summary_and_follow_the_wording_rules(self):
        concept = self.repo / "content/concepts/example.md"
        concept.parent.mkdir(parents=True)
        metadata = {"title": "Example", "summary": "Summary", "lastmod": "2026-01-02T12:00:00+08:00"}
        self.write_markdown(concept, metadata, "共识与分歧。")
        self.assertEqual(validate_content(self.repo), [])
        self.write_markdown(concept, {**metadata, "summary": ""}, "这才是真正的共识。")
        self.assert_failure("content/concepts/example.md: summary must be a nonempty string")
        self.assert_failure("content/concepts/example.md: uses “真正” 1 times")

    def test_every_original_has_its_text_archived_when_the_archive_is_cloned(self):
        self.add_source()
        self.write_markdown(self.post.parent / "source-part-two.md", self.record, "")
        self.assertEqual(validate_content(self.repo), [])
        archive = self.repo / "sources/archive/orig"
        archive.mkdir(parents=True)
        self.assert_failure("content/posts/example/index.md: the private archive has no sources/archive/orig/example.md")
        self.assert_failure("the private archive has no sources/archive/orig/part-two.md")
        for name in ("example", "part-two"):
            self.write_markdown(archive / f"{name}.md", {}, "Full archived text.")
        self.assertEqual(validate_content(self.repo), [])
        # Book records keep their evidence publicly and have no archived text.
        (archive / "example.md").unlink()
        self.write_markdown(self.source, {**self.record, "source_type": "book"}, "Chapter evidence.")
        self.assertEqual(validate_content(self.repo), [])

    def test_title_template_is_rejected(self):
        for title in ("CursorBench：把真实开发会话变成评测任务", "AI 研发度量：把规约与验收结果连起来"):
            with self.subTest(title=title):
                self.metadata["title"] = title
                self.write_post()
                self.assert_failure("title follows the 把…接成/接回/连成/连起来/变成 template")

    def test_dense_hedging_is_a_warning_not_a_failure(self):
        self.write_post("这不能说明问题，也不等于结论，并不意味着成立，未必如此。" * 3)
        self.assertEqual(validate_content(self.repo), [])
        self.assertIn("content/posts/example/index.md", "\n".join(style_warnings(Repository(self.repo))))
        self.write_post("这一段只解释机制，写出具体条件和结果。" * 3)
        self.assertEqual(style_warnings(Repository(self.repo)), [])

    def test_title_must_not_repeat_the_original_title(self):
        self.add_source()
        for title in ("Original", "original", "Original：", " Ori ginal"):
            with self.subTest(title=title):
                self.metadata["title"] = title
                self.write_post()
                self.assert_failure("content/posts/example/index.md: title repeats the original title in content/posts/example/source.md")
        self.metadata["title"] = "Example Team：the point of the original"
        self.write_post()
        self.assertEqual(validate_content(self.repo), [])

    def write_archive(self, body, **changes):
        """Archive the article's text privately and change its public record."""
        self.record.update(changes)
        self.write_markdown(self.source, self.record, "")
        archive = self.repo / "sources/archive/orig/example.md"
        archive.parent.mkdir(parents=True, exist_ok=True)
        self.write_markdown(archive, self.record, body)

    def test_empty_image_note_fails(self):
        self.add_source()
        self.write_archive("Text.", image_note="")
        self.assert_failure("content/posts/example/source.md: image_note must be a nonempty string")

    def test_image_placeholders_without_an_address_fail(self):
        self.add_source()
        for body in ("Text.\n\n【2†Image†simg.example.com】\n", "Text.\n\n[图片]\n", "Text.\n\n  [image]\n"):
            with self.subTest(body=body):
                self.write_archive(body, image_note="原文只有一张装饰性封面图，不选用。")
                self.assert_failure("sources/archive/orig/example.md: 1 image placeholder(s) have no address")
        self.write_archive("Text.\n\n![图片](https://example.com/a.png)\n\n见 [图片] 说明。\n", image_note="原文只有一张装饰性封面图，不选用。")
        self.assertEqual(validate_content(self.repo), [], "alt text and inline mentions are not placeholders")

    def test_image_sources_entries_are_validated(self):
        path = self.add_image()
        self.add_source()
        self.write_post(f"![Figure]({path})\n\n*图 1：原图。*")
        self.record_image(path, title="", source_url="figure.png", retrieved_at="2026-01-01T12:00:00")
        self.record_image("missing.png")
        self.record_image("/images/figure.png")
        for message in ("image_sources[1].title must be a nonempty string", "image_sources[1].source_url must be an absolute HTTP(S) URL",
                        "image_sources[1].retrieved_at must be an ISO 8601 datetime with a timezone",
                        "image_sources[2].path does not exist: missing.png", "image_sources[3].path must be the name of a file in the article's folder"):
            with self.subTest(message=message):
                self.assert_failure(message)
        self.record["image_sources"] = "figure.png"
        self.write_markdown(self.source, self.record, "")
        self.assert_failure("image_sources must be a list of mappings")

    def test_malformed_source_url_is_reported(self):
        self.add_source()
        self.record["source_url"] = "https://[broken"
        self.write_markdown(self.source, self.record)
        self.assert_failure("source_url must be an absolute HTTP(S) URL")

    def test_legacy_transcript_article_uses_its_category(self):
        self.add_source()
        self.write_post("This old article includes a video transcript.")
        self.assertEqual(validate_content(self.repo), [])

    def test_deleted_video_source(self):
        self.add_video()
        self.source.unlink()
        self.assert_failure("content/posts/example/source.md")

    def test_missing_pdf(self):
        self.add_video()
        self.assertEqual(validate_content(self.repo), [])
        self.pdf.unlink()
        self.assert_failure("PDF is missing from static/pdfs")

    def test_pdf_path_cannot_escape_submodule(self):
        self.add_video()
        self.record["pdf_path"] = "standalone/../../example.pdf"
        self.write_markdown(self.source, self.record)
        self.assert_failure("pdf_path must be standalone/<slug>.pdf")


if __name__ == "__main__":
    unittest.main()
