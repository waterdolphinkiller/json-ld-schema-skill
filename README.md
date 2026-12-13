# CanonLD — Free JSON-LD Schema Generator for SEO, Canonical Tag Checker & Robots.txt Studio

![CanonLD Dogfood SEO & Canonical Score](./assets/seo-score.svg)

**CanonLD v4.1** is a zero-dependency **JSON-LD schema generator for SEO**, **FAQPage JSON-LD schema generator**, **canonical tag checker**, and **free robots.txt generator** built for **GitHub Pages**, **Lovable**, **Cursor**, and **Claude Code** builders shipping static sites without WordPress plugins.

### 1. Install as an AI Agent Skill (Claude Code · Cursor · Codex · Gemini CLI)

```bash
npx skills add waterdolphinkiller/json-ld-schema-skill
```

### 2. Online Studio & Repository

- **Live Browser Studio**: https://waterdolphinkiller.github.io/json-ld-schema-skill/
- **Repository**: https://github.com/waterdolphinkiller/json-ld-schema-skill
- **License**: MIT · **Runtime**: Python 3.8+ (standard library only, Windows / macOS / Linux)

| Capability | **CanonLD v4.1 (Free · Local)** | Paid Tools (Yoast / Cloud SaaS) | Manual Config |
| :--- | :--- | :--- | :--- |
| **GitHub Pages, Lovable, Cursor & Claude Code** | Native local CLI + browser studio | WordPress-only or post-deploy crawl | Error-prone copy-paste |
| **Closed `@graph` & `FAQPage` JSON-LD** | Auto-validated `@id` graph + 5 exporters | Paid tiers / outdated 2022 templates | Silent dangling `@id` bugs |
| **Canonical Tag & Redirect Integrity** | Unified diff + `sitemap.xml` alignment | `$49–$199/mo` cloud crawlers | Missed UTM & `/repo/` leaks |
| **2026 AI Crawlers (`robots.txt` + `llms.txt`)** | Built-in 4-file radar + `Content-Signal` | Enterprise add-on | Accidental AI bot lockouts |

![CanonLD 2026 AI Readiness PR Scorecard](./assets/pr-scorecard.svg)

## The Silent $0-Traffic Launch (Why Fast Static Sites Vanish)

You ship a clean Astro, Next.js, Lovable, or GitHub Pages site on a Friday night. Lighthouse reads 100. Core Web Vitals are green. Then Monday arrives: Google Search Console quietly flags duplicate canonicals, and when a buyer in Austin or San Francisco asks ChatGPT Search or Perplexity what your product costs, the model cites a stale README—or invents a `$49/mo` paywall that does not exist.

Most modern static sites do not fail because of slow JavaScript. They fail silently in the `<head>`. CanonLD is the local-first antidote: zero API keys, zero cloud uploads, and a strict Two-Tier Indexing Gate you can run in your browser or CI pipeline before every `git push`.

> **CanonLD Architecture Principle (December 2026):** Static-site visibility is no longer a WordPress plugin problem—it is a data-integrity problem. A page with a dangling `@id`, a leaking `?utm_source` canonical, or a contradictory `robots.txt` does not just lose rankings; it teaches AI search engines to hallucinate your product.

## Fix "Duplicate, Google Chose Different Canonical Than User" & Canonical Link-Equity Leaks

**Symptom**: GitHub Pages `/repo/` subpaths, `.github.io` vs. custom domain splits, trailing-slash drift, or unstripped `?utm_source=` campaign links fracture backlink authority across 4–6 duplicate URLs.

- **What CanonLD Catches**: Missing/duplicate `<link rel="canonical">`, relative paths (`/docs`), `og:url` mismatches, `noindex` + canonical conflicts, pagination collapse (`/page/2/ → /page/1/`), and `sitemap.xml` host splits.
- **Instant Fix**: Run `python scripts/schema_seo.py --check-canonical docs --base-url https://yourdomain.com --check-live https://yourdomain.com` or paste `<head>` HTML into the browser Canonical Chaos Checker for a 1-click unified diff.

## Fix Dangling JSON-LD `@id` & Broken `@graph` Schema Without WordPress

**Symptom**: Copy-pasted JSON-LD snippets from Cursor, Lovable, or generic generators leave broken `"publisher": {"@id": "#org"}` references, unescaped `</script>` tags, or invalid ISO-4217 currencies—preventing Google and LLM retrievers from linking your `SoftwareApplication` or `Article` back to your `Organization`.

- **What CanonLD Catches**: Unclosed `@graph` edges, missing required/recommended 2026 Schema.org properties, and `dateModified < datePublished` inconsistencies.
- **Instant Fix**: Generate closed `@graph` bundles (`Organization → WebSite → WebPage → SoftwareApplication → FAQPage`) for HTML, Astro, Next.js, Vite, and Hugo via CLI or the draggable SVG `@graph` canvas.

## Fix May 2026 `FAQPage` Rich Result Warnings & Retired `HowTo` Markup

**Symptom**: Outdated SEO plugins and tutorials still push deprecated `HowTo` schema (retired 2023) or promise Google FAQ SERP dropdowns (removed across all sites in May 2026), while hidden `aria-hidden="true"` accordions trigger invisible-schema penalties.

- **What CanonLD Catches**: Retired rich-result claims, hidden DOM Q&As mismatched against JSON-LD, and unbacked marketing claims that cause AI answer hallucinations.
- **Instant Fix**: Extract only visible DOM Q&A pairs into clean `FAQPage` JSON-LD strictly for 2026 AI citation grounding (ChatGPT Search, Perplexity, Claude, Google AI Mode), with zero false SERP promises.

## Fix `robots.txt` Blocking `OAI-SearchBot`, `PerplexityBot` & `Claude-SearchBot` (4-File Contradiction)

**Symptom**: A copy-pasted `robots.txt` accidentally ships `Disallow: /` or blocks live AI search bots while `sitemap.xml` and `llms.txt` advertise those exact routes—making your docs invisible to AI search or leaking content into bulk model training without consent.

- **What CanonLD Catches**: Cross-file contradictions across `robots.txt`, `sitemap.xml`, `llms.txt`, and page canonicals, UTF-8 BOM corruption, and accidental `Disallow: /` lockouts.
- **Instant Fix**: Use the 4-File Consistency Radar to allow live citation bots (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`), separately govern training bots (`GPTBot`, `ClaudeBot`, `Google-Extended`), and emit 2026 `Content-Signal: search=yes, ai-input=yes, ai-train=no` headers.

## Quick Start (Zero Dependencies · Python 3.8+)

```bash
# 1. Run the instant Before -> After demo (verifies strict idempotency)
python scripts/schema_seo.py --demo

# 2. Audit your static site (19 checks + Two-Tier Indexing Gate + self-hosted SVG badge)
python scripts/schema_seo.py --root docs --base-url https://yourdomain.com --ci --badge assets/seo-score.svg

# 3. Generate closed JSON-LD (accepts short aliases or full Schema.org names)
python scripts/schema_seo.py --generate-schema SoftwareApplication --name "CanonLD" --url "https://yourdomain.com/"

# 4. Check canonical tags across a file or entire directory (+ live redirect chain)
python scripts/schema_seo.py --check-canonical docs --base-url https://yourdomain.com --check-live https://yourdomain.com

# 5. Preview and apply deterministic in-place fixes
python scripts/schema_seo.py --root docs --base-url https://yourdomain.com --fix --dry-run
python scripts/schema_seo.py --root docs --base-url https://yourdomain.com --fix

# 6. Run all 12 automated regression suites (including local 301 -> 302 -> 200 redirect test)
python tests/test_v2_all.py
```

## 1-Minute Deployment: GitHub Pages + Custom Domain

This repository includes `.github/workflows/deploy-pages.yml` (`actions/upload-pages-artifact@v4`), `docs/.nojekyll`, `docs/index.html`, `docs/robots.txt`, `docs/sitemap.xml`, `docs/llms.txt`, and self-hosted SVG assets.

1. **Push to GitHub**:
   ```bash
   git init && git add . && git commit -m "Launch CanonLD v4.1"
   git branch -M main && git remote add origin https://github.com/waterdolphinkiller/json-ld-schema-skill.git
   git push -u origin main
   ```
2. **Enable GitHub Pages**: Go to **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. **Attach Your Custom Domain (Optional)**: Add your domain in **Settings → Pages → Custom domain** (or commit `docs/CNAME`), enable **Enforce HTTPS**, point apex `@` `A` records to GitHub Pages (`185.199.108.153`–`185.199.111.153`) or `www` `CNAME` to `waterdolphinkiller.github.io`, and submit `https://yourdomain.com/sitemap.xml` in Google Search Console.

## Frequently Asked Questions

**Does CanonLD require WordPress or any backend API key?**
No. Both the interactive browser workbench (`docs/index.html`) and the Python 3.8+ CLI run 100% locally with zero third-party packages and zero cloud uploads.

**Why keep `FAQPage` JSON-LD in December 2026 if Google removed FAQ SERP dropdowns?**
Google removed FAQ rich result dropdowns across all sites in May 2026, so never add `FAQPage` expecting Google accordion snippets. Visible `FAQPage` entities still improve factual extraction and citation accuracy in ChatGPT Search, Perplexity, Claude, and Google AI Mode.

**Should my `robots.txt` allow `OAI-SearchBot`, `Claude-SearchBot`, and `PerplexityBot`?**
Yes, if you want AI search engines to cite your product accurately. In 2026, best practice is to allow live search-citation bots while using separate `Disallow` rules and `Content-Signal` directives to govern bulk model-training crawlers (`GPTBot`, `ClaudeBot`, `Google-Extended`).

## Static-Site & Vibe-Coding SEO/GEO Suite (5-Step Lifecycle)

These five local-first tools cover the complete lifecycle from source code to Google & AI search indexing:

| Step | Lifecycle Layer | Skill Repository | Live Browser Workbench | Install Single Skill |
| :--- | :--- | :--- | :--- | :--- |
| **01** | **Code & SPA Layer** (Lovable / Bolt / v0 / Vite) | [vibe-coding-seo-skill](https://github.com/waterdolphinkiller/vibe-coding-seo-skill) | [Open X-Ray Tool](https://waterdolphinkiller.github.io/vibe-coding-seo-skill/) | `npx skills add waterdolphinkiller/vibe-coding-seo-skill` |
| **02** | **Hosting Layer** (GitHub Pages / `.nojekyll` / `/repo/`) | [github-pages-seo-skill](https://github.com/waterdolphinkiller/github-pages-seo-skill) | [Open CLI Builder](https://waterdolphinkiller.github.io/github-pages-seo-skill/) | `npx skills add waterdolphinkiller/github-pages-seo-skill` |
| **03** | **Schema & Canonical Layer** (JSON-LD `@graph` / `robots.txt`) | **[json-ld-schema-skill](https://github.com/waterdolphinkiller/json-ld-schema-skill) (You are here)** | [Open CanonLD Studio](https://waterdolphinkiller.github.io/json-ld-schema-skill/) | `npx skills add waterdolphinkiller/json-ld-schema-skill` |
| **04** | **AI Discovery Layer** (`llms.txt` v2.1 / GEO / WAF) | [llms-txt-geo-skill](https://github.com/waterdolphinkiller/llms-txt-geo-skill) | [Open GEO Workbench](https://waterdolphinkiller.github.io/llms-txt-geo-skill/) | `npx skills add waterdolphinkiller/llms-txt-geo-skill` |
| **05** | **Search Console & CI Gate** (GSC `Table.csv` / BOM / `action.yml`) | [gsc-indexing-fix-skill](https://github.com/waterdolphinkiller/gsc-indexing-fix-skill) | [Open GSC Doctor](https://waterdolphinkiller.github.io/gsc-indexing-fix-skill/) | `npx skills add waterdolphinkiller/gsc-indexing-fix-skill` |

**Install All 5 Skills at Once (Hub & Claude Code Marketplace):**

```bash
npx skills add waterdolphinkiller/seo-geo-skills --all -g
```

Explore more local-first open-source developer tools by **[waterdolphinkiller](https://github.com/waterdolphinkiller)** at **[waterdolphinkiller.github.io](https://waterdolphinkiller.github.io/)**.

## License

MIT License — see [LICENSE](./LICENSE).
