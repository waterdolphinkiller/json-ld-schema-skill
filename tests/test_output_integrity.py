import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from canonical_checker import check_html_canonical, expected_canonical_for_file, fix_html_canonical
from schema_seo import apply_fixes

BASE = "https://example.org"


class CanonicalIntegrityTests(unittest.TestCase):
    def test_file_paths(self):
        expected = expected_canonical_for_file
        self.assertEqual(expected("buy #1.html", BASE), BASE + "/buy%20%231.html")
        base = BASE + "/repo/"
        self.assertEqual(expected("a%20b.html", base), base + "a%2520b.html")
        self.assertEqual(expected("中文/index.html", base), base + "%E4%B8%AD%E6%96%87/")
        self.assertEqual(expected("d #/index.html", base, "never"), base + "d%20%23")
        self.assertEqual(expected("a?.html", base, "always"), base + "a%3F/")
        self.assertEqual(expected("a?.html", base, "never"), base + "a%3F")

    def test_canonical_repair_is_stable(self):
        url = BASE + "/buy%20%231.html"
        for tag in ("<link rel=canonical href=/old>", "<LINK HREF='/old' REL='CANONICAL'>",
                    '<link rel="alternate Canonical" href="/old"/>', ""):
            with self.subTest(tag=tag):
                html = f"<head>{tag}</head>"
                fixed = fix_html_canonical(html, url)
                self.assertNotIn("/old", fixed)
                self.assertEqual(fixed.count(url), 1)
                self.assertEqual(fix_html_canonical(fixed, url), fixed)

    def test_cli_skips_missing_head(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            valid = f"<head><link href='{BASE}/' rel='canonical'></head>"
            (root / "index.html").write_text(valid, encoding="utf-8")
            (root / "fragment.html").write_text("<body>Example</body>", encoding="utf-8")
            for dry_run in (True, False):
                result = apply_fixes(root, root, BASE, dry_run=dry_run)
                self.assertFalse(any(a["action"] == "fix_canonical" for a in result["actions"]))
                self.assertEqual(result["skipped_canonicals"], ["fragment.html"])
            self.assertIn(f"<link href='{BASE}/' rel='canonical'>", (root / "index.html").read_text())
            self.assertNotIn("canonical", (root / "fragment.html").read_text())

    def test_implicit_document_head(self):
        html = "<html><title>site</title><link rel=canonical href=/old><body>body"
        self.assertEqual(check_html_canonical(html)["canonical"], "/old")
        fixed = fix_html_canonical(html, BASE)
        self.assertNotIn("/old", fixed)
        self.assertTrue(fixed.endswith("<body>body"))
        self.assertEqual(check_html_canonical(fixed)["canonical"], BASE)
        self.assertEqual(fix_html_canonical(fixed, BASE), fixed)
        for fragment in ("<div>text", "<html><main>text", "<html>body text", "<body>"):
            sample = fragment + "<link rel=canonical href=/example>"
            self.assertEqual(fix_html_canonical(sample, BASE), sample)
            self.assertEqual(check_html_canonical(sample)["canonical_count"], 0)

    def test_head_insertion_skips_examples(self):
        sample = "<link rel=canonical href=/example>"
        fragment = f"<body><code><head>{sample}</head></code></body>"
        self.assertEqual(fix_html_canonical(fragment, BASE), fragment)
        before = f"<head><title>{sample}</title><script>let text = '</head>';</script>"
        fixed = fix_html_canonical(before + "</head>", BASE)
        self.assertTrue(fixed.startswith(before))
        self.assertEqual(check_html_canonical(fixed)["canonical"], BASE)
        self.assertEqual(fix_html_canonical(fixed, BASE), fixed)

    def test_only_head_links_change(self):
        url = BASE + '/?a=1&b="test"'
        sample = "<link rel='canonical' href='/example'>"
        script = f'<script type="application/ld+json">{{"example":"{sample}</head>"}}</script>'
        body = f"<body><pre><code>{sample}</code></pre>{sample}</body>"
        before = f"<html><HEAD>\r\n<!-- {sample} -->{script}\r\n"
        after = f"</HEAD>{body}</html>"
        links = "<link href=/a rel=canonical><LINK rel='canonical' href='/b'>"
        fixed = fix_html_canonical(before + links + after, url)
        self.assertTrue(fixed.startswith(before))
        self.assertTrue(fixed.endswith(after))
        self.assertIn('href="https://example.org/?a=1&amp;b=&quot;test&quot;"', fixed)
        report = check_html_canonical(fixed, url)
        self.assertEqual(report["canonical_count"], 1)
        self.assertEqual(report["canonical"], url)
        self.assertEqual(fix_html_canonical(fixed, url), fixed)
