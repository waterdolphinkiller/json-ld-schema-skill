#!/usr/bin/env python3
"""Comprehensive v2.0 regression & verification suite for json-ld-schema-skill (CanonLD)."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CLI = SKILL_DIR / "scripts" / "schema_seo.py"
PLAYGROUND = Path(__file__).resolve().parent.parent / "docs" / "index.html"

sys.path.insert(0, str(SKILL_DIR / "scripts"))
from schema_generator import extract_page_metadata
from schema_validator import validate_html_jsonld, validate_jsonld_block


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_01_skill_md_v2_hygiene() -> None:
    md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "\u2014" not in md and "\u2013" not in md, "Found em/en dash in SKILL.md"
    assert len(md.splitlines()) < 500
    for line in md.splitlines():
        if line.startswith("description:"):
            desc = line[len("description:") :].strip()
            assert 40 < len(desc) < 1024
    print("[PASS] 01 test_skill_md_v2_hygiene")


def test_02_indexing_gate_veto_cap() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_gate_"))
    try:
        (tmp / "CNAME").write_text("gate-test.dev\n", encoding="utf-8")
        (tmp / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        (tmp / "index.html").write_text(
            "<!doctype html><html><head><title>Gate Test</title>"
            "<link rel='canonical' href='https://gate-test.dev/' />"
            "<script type='application/ld+json'>{\"@context\":\"https://schema.org\",\"@type\":\"WebSite\",\"name\":\"Gate\",\"url\":\"https://gate-test.dev/\",\"description\":\"Desc\",\"publisher\":{\"@type\":\"Organization\",\"name\":\"Gate\"}}</script>"
            "</head><body><h1>Gate Test</h1></body></html>",
            encoding="utf-8",
        )
        p = run_cli("--project", str(tmp), "--json", "--ci")
        assert p.returncode == 1, "Expected --ci exit code 1 on INDEXING_BLOCKED"
        data = json.loads(p.stdout)
        assert data["indexing_gate"] == "INDEXING_BLOCKED"
        assert data["scores"]["overall"] <= 40, f"Score not capped: {data['scores']}"
        assert data["scores"]["raw_overall"] > 40
        print(f"[PASS] 02 test_indexing_gate_veto_cap (raw {data['scores']['raw_overall']} capped to {data['scores']['overall']})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_03_2026_schema_rules_and_graph_closure() -> None:
    # 1. Invalid currency + inverted dateModified < datePublished + HowTo deprecation
    bad_prod = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": "https://ex.dev/#prod",
                "name": "Widget",
                "offers": {"@type": "Offer", "price": "19", "priceCurrency": "$"},
            },
            {
                "@type": "BlogPosting",
                "@id": "https://ex.dev/#post",
                "headline": "Post",
                "author": {"@id": "https://ex.dev/#missing-author"},
                "datePublished": "2026-05-10",
                "dateModified": "2026-05-01",
            },
            {
                "@type": "HowTo",
                "name": "Legacy HowTo",
                "step": [{"@type": "HowToStep", "text": "Step 1"}],
            },
        ],
    })
    res = validate_jsonld_block(bad_prod, is_home=True)
    err_join = " ".join(res["errors"])
    assert "ISO-4217" in err_join, f"Missing ISO-4217 error: {res['errors']}"
    assert "earlier than datePublished" in err_join, f"Missing date order error: {res['errors']}"
    assert "https://ex.dev/#missing-author" in res["dangling_ids"], f"Missing dangling @id: {res}"
    assert any("HowTo" in n for n in res["notices"]), f"Missing 2026 HowTo notice: {res['notices']}"

    # 2. Hidden FAQ text must NOT satisfy visible parity
    hidden_faq_html = (
        "<html><head><script type='application/ld+json'>"
        '{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Secret hidden question text?","acceptedAnswer":{"@type":"Answer","text":"Hidden answer."}}]}'
        "</script></head><body><div aria-hidden='true'>Secret hidden question text?</div><p>Visible content only.</p></body></html>"
    )
    hres = validate_html_jsonld(hidden_faq_html)
    assert any("visible HTML" in w for w in hres["warnings"]), f"Hidden FAQ was falsely accepted: {hres['warnings']}"

    # 3. ProfilePage + Person generator
    p = run_cli("--generate-schema", "profile", "--author", "Alex Chen", "--url", "https://ex.dev/alex/", "--raw-json")
    assert p.returncode == 0
    prof = json.loads(p.stdout)
    assert prof["@type"] == "ProfilePage" and prof["mainEntity"]["@type"] == "Person"
    print("[PASS] 03 test_2026_schema_rules_and_graph_closure")


def test_04_generalized_faq_extraction() -> None:
    html = """<!doctype html><html><body>
      <details><summary>Question from details?</summary><p>Answer from details block.</p></details>
      <details hidden><summary>Hidden details question?</summary><p>Should be ignored.</p></details>
      <dl><dt>Question from dl list?</dt><dd>Answer from definition list.</dd></dl>
      <h2>Question from heading?</h2><p>Answer from adjacent paragraph.</p>
    </body></html>"""
    meta = extract_page_metadata(html)
    qs = [q for q, _ in meta["faqs"]]
    assert "Question from details?" in qs
    assert "Question from dl list?" in qs
    assert "Question from heading?" in qs
    assert "Hidden details question?" not in qs
    print(f"[PASS] 04 test_generalized_faq_extraction (extracted {len(qs)} visible FAQs, ignored hidden)")


def test_05_in_place_jsonld_repair_and_idempotency() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_repair_"))
    try:
        (tmp / "CNAME").write_text("repair.dev\n", encoding="utf-8")
        (tmp / "index.html").write_text(
            "<!doctype html><html><head><title>Repair Site</title>"
            "<meta name='description' content='Testing in-place JSON-LD repair.' />"
            "<link rel='canonical' href='/index.html' />"
            "<script type='application/ld+json'>{\"@context\":\"http://schema.org\",\"@type\":\"WebSite\",\"name\":\"Repair\",\"url\":\"/\",}</script>"
            "<script type='application/ld+json'>{\"@context\":\"https://schema.org\",\"@type\":\"Organization\",\"name\":\"Repair Org\",\"url\":\"https://repair.dev/\"}</script>"
            "</head><body><h1>Repair Site</h1></body></html>",
            encoding="utf-8",
        )
        p1 = run_cli("--project", str(tmp), "--fix", "--json")
        assert p1.returncode == 0
        r1 = json.loads(p1.stdout)
        assert r1["ok"] is True and r1["actions_count"] >= 3

        # Verify audit is now PASS
        pa = run_cli("--project", str(tmp), "--json")
        audit = json.loads(pa.stdout)
        assert audit["indexing_gate"] == "PASS", f"Still blocked: {audit['checks']}"
        assert audit["summary"]["blockers"] == 0, f"Remaining blockers: {audit['checks']}"

        # Strict idempotency: second --fix must do 0 actions
        p2 = run_cli("--project", str(tmp), "--fix", "--json")
        r2 = json.loads(p2.stdout)
        assert r2["actions_count"] == 0, f"Not idempotent! 2nd run actions: {r2['actions']}"
        print("[PASS] 05 test_in_place_jsonld_repair_and_idempotency")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_06_ssg_source_persistence_guard() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_ssg_guard_"))
    try:
        (tmp / "astro.config.mjs").write_text("export default { site: 'https://astro-guard.dev' };\n", encoding="utf-8")
        (tmp / "public").mkdir()
        (tmp / "dist").mkdir()
        orig_html = "<!doctype html><html><head><title>Astro</title></head><body><h1>Astro</h1></body></html>"
        (tmp / "dist" / "index.html").write_text(orig_html, encoding="utf-8")

        # Default --fix MUST guard ephemeral dist/ HTML while persisting public/robots.txt
        p = run_cli("--project", str(tmp), "--fix", "--json")
        assert p.returncode == 0
        res = json.loads(p.stdout)
        assert res["ssg_source_guard"] is True
        assert (tmp / "dist" / "index.html").read_text(encoding="utf-8") == orig_html
        assert (tmp / "public" / "robots.txt").is_file()

        # Explicit --patch-build-output patches dist/index.html
        p2 = run_cli("--project", str(tmp), "--fix", "--patch-build-output", "--json")
        res2 = json.loads(p2.stdout)
        assert res2["ssg_source_guard"] is False
        assert 'rel="canonical"' in (tmp / "dist" / "index.html").read_text(encoding="utf-8")
        print("[PASS] 06 test_ssg_source_persistence_guard")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_07_multisignal_sitemap_hreflang_pagination() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_multi_"))
    try:
        (tmp / "CNAME").write_text("multi.dev\n", encoding="utf-8")
        (tmp / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://multi.dev/sitemap.xml\n", encoding="utf-8")
        (tmp / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            '<url><loc>https://wrong-host.github.io/multi/</loc></url>'
            '</urlset>',
            encoding="utf-8",
        )
        (tmp / "index.html").write_text(
            "<!doctype html><html><head><title>Multi</title>"
            "<link rel='canonical' href='https://multi.dev/' />"
            "<link rel='alternate' hreflang='fr' href='http://multi.dev/fr/' />"
            "</head><body><h1>Multi</h1></body></html>",
            encoding="utf-8",
        )
        (tmp / "blog" / "page" / "2").mkdir(parents=True)
        (tmp / "blog" / "page" / "2" / "index.html").write_text(
            "<!doctype html><html><head><title>Page 2</title>"
            "<link rel='canonical' href='https://multi.dev/blog/' />"
            "</head><body><h1>Page 2</h1></body></html>",
            encoding="utf-8",
        )
        p = run_cli("--project", str(tmp), "--json")
        data = json.loads(p.stdout)
        checks_map = {c["id"]: c["status"] for c in data["checks"]}
        assert checks_map["CANONICAL_PAGINATION_SAFE"] == "GATE_BLOCKER"
        assert checks_map["SITEMAP_AND_HREFLANG_ALIGNMENT"] == "GATE_BLOCKER"
        assert data["indexing_gate"] == "INDEXING_BLOCKED"
        print("[PASS] 07 test_multisignal_sitemap_hreflang_pagination")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_08_badge_svg_generation() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_badge_"))
    try:
        (tmp / "CNAME").write_text("badge.dev\n", encoding="utf-8")
        (tmp / "index.html").write_text("<!doctype html><html><head><title>B</title></head><body><h1>B</h1></body></html>", encoding="utf-8")
        badge_path = tmp / "out" / "score.svg"
        p = run_cli("--project", str(tmp), "--badge", str(badge_path))
        assert p.returncode == 0
        svg = badge_path.read_text(encoding="utf-8")
        assert svg.startswith("<svg") and "Schema &amp; Canonical" in svg and "shields.io" not in svg
        print("[PASS] 08 test_badge_svg_generation")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_09_playground_dogfood_100_score() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="test_dogfood_"))
    base_url = "https://waterdolphinkiller.github.io/json-ld-schema-skill"
    try:
        shutil.copy(PLAYGROUND, tmp / "index.html")
        (tmp / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n", encoding="utf-8"
        )
        (tmp / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f'<url><loc>{base_url}/</loc></url></urlset>',
            encoding="utf-8",
        )
        p = run_cli("--project", str(tmp), "--base-url", base_url, "--json", "--ci")
        assert p.returncode == 0, f"Dogfood CI failed:\n{p.stdout}\n{p.stderr}"
        data = json.loads(p.stdout)
        assert data["indexing_gate"] == "PASS"
        assert data["scores"]["overall"] == 100, f"Dogfood not 100/100: {data['scores']} | checks: {[c for c in data['checks'] if c['status']!='PASS']}"
        assert data["summary"]["blockers"] == 0 and data["summary"]["warnings"] == 0
        print("[PASS] 09 test_playground_dogfood_100_score (100/100, 0 blockers, 0 warnings)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_10_demo_command() -> None:
    p = run_cli("--demo")
    assert p.returncode == 0, p.stderr
    assert "INDEXING_BLOCKED" in p.stdout and "Gate=PASS" in p.stdout
    assert "0 changes (0 = strictly idempotent)" in p.stdout
    print("[PASS] 10 test_demo_command")



def test_11_cli_aliases_and_dir_canonical() -> None:
    p1 = run_cli("--generate-schema", "SoftwareApplication", "--name", "CanonLD", "--url", "https://waterdolphinkiller.github.io/json-ld-schema-skill/", "--raw-json")
    assert p1.returncode == 0, p1.stderr
    d1 = json.loads(p1.stdout)
    assert d1["@type"] == "SoftwareApplication" and d1["name"] == "CanonLD"

    p2 = run_cli("--generate-schema", "FAQPage", "--name", "FAQ", "--url", "https://waterdolphinkiller.github.io/json-ld-schema-skill/faq/", "--raw-json")
    assert p2.returncode == 0, p2.stderr
    d2 = json.loads(p2.stdout)
    assert d2["@type"] == "FAQPage"

    p3 = run_cli("--check-canonical", str(Path(__file__).resolve().parent.parent / "docs"), "--base-url", "https://waterdolphinkiller.github.io/json-ld-schema-skill")
    assert p3.returncode == 0, p3.stderr
    d3 = json.loads(p3.stdout)
    assert d3["mode"] == "directory" and d3["pages_checked"] >= 1 and d3["issues_total"] == 0, f"Unexpected dir canonical: {d3}"
    print("[PASS] 11 test_cli_aliases_and_dir_canonical")


def test_12_live_http_redirect_chain_check() -> None:
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class RedirectHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass
        def do_GET(self):
            host = self.headers.get("Host", "127.0.0.1")
            if self.path == "/old":
                self.send_response(301)
                self.send_header("Location", f"http://{host}/mid")
                self.end_headers()
            elif self.path == "/mid":
                self.send_response(302)
                self.send_header("Location", f"http://{host}/final/")
                self.end_headers()
            else:
                body = (
                    f'<!doctype html><html><head><title>Live Test</title>'
                    f'<link rel="canonical" href="http://{host}/final/" />'
                    f'<meta property="og:url" content="http://{host}/final/" />'
                    f'<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","name":"Live Test","url":"http://{host}/final/"}}</script>'
                    f'</head><body><h1>Live Test</h1></body></html>'
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), RedirectHandler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        p = run_cli("--check-live", f"http://127.0.0.1:{port}/old")
        assert p.returncode == 0, p.stderr
        data = json.loads(p.stdout)
        chain = data.get("canonical", {}).get("redirect_chain", [])
        assert [c["status"] for c in chain] == [301, 302, 200], f"Bad chain: {data}"
        assert data.get("canonical", {}).get("final_url", "").endswith("/final/"), f"Bad final_url: {data}"
        assert data.get("jsonld", {}).get("block_count", 0) == 1 and data["jsonld"]["valid_json_all"], f"Schema not parsed: {data}"
        print(f"[PASS] 12 test_live_http_redirect_chain_check (301 -> 302 -> 200 on 127.0.0.1:{port})")
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    test_01_skill_md_v2_hygiene()
    test_02_indexing_gate_veto_cap()
    test_03_2026_schema_rules_and_graph_closure()
    test_04_generalized_faq_extraction()
    test_05_in_place_jsonld_repair_and_idempotency()
    test_06_ssg_source_persistence_guard()
    test_07_multisignal_sitemap_hreflang_pagination()
    test_08_badge_svg_generation()
    test_09_playground_dogfood_100_score()
    test_10_demo_command()
    test_11_cli_aliases_and_dir_canonical()
    test_12_live_http_redirect_chain_check()
    print("\nALL 12/12 VERIFICATION SUITES PASSED!")
