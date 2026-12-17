# website-signals

[![tests](https://github.com/Ravishankerchaturvedi/website-signals/actions/workflows/tests.yml/badge.svg)](https://github.com/Ravishankerchaturvedi/website-signals/actions/workflows/tests.yml) ![python](https://img.shields.io/badge/python-3.10%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

**Observe what a public business website has and lacks, without turning the page into a lead list.**

## Problem

An agent often needs a small, citable description of a public site before asking a better question: is a pricing page visible, is there a search control, or is a mobile viewport declared? A crawler that extracts every person and contact value creates privacy and review problems. `website-signals` reports page features and counts only; it does not collect contact values, names, prices or lead records.

## Install

```bash
pip install git+https://github.com/Ravishankerchaturvedi/website-signals
```

Use it as a Hermes Agent skill:

```bash
hermes skills install https://raw.githubusercontent.com/Ravishankerchaturvedi/website-signals/main/skills/website-signals/SKILL.md
```

## Quickstart

```bash
website-signals examples/example-page.html --json
website-signals example.org --json
```

The first command is an offline fixture for a repeatable smoke test. Real public output from the second command, run on 2026-12-17 (the domain is an intentionally public documentation domain):

```json
{
  "input": "example.org",
  "observations": {
    "description_present": false,
    "heading_count": 0,
    "language": "en",
    "missing": ["about_page", "blog_page", "call_to_action", "contact_page", "description", "form", "headings", "navigation", "open_graph", "pricing_page", "search", "social_links", "structured_data"],
    "navigation_link_count": 1,
    "present": ["favicon", "mobile_viewport", "title"],
    "social_link_count": 0,
    "title": "Example Domain"
  },
  "status": "ok",
  "url": "https://example.org"
}
```

The CLI exits `0` for an HTML observation and `2` when the page is unreachable or is not HTML. See the full reports from three real public runs in [`examples/`](examples/).

## How it works

- Normalises a domain to HTTPS and fetches one public HTML response with the standard library.
- Records present and not-observed signals for titles, descriptions, headings, navigation, common page links, social links, forms, search, calls to action, mobile metadata, Open Graph, JSON-LD and favicons.
- Counts links and headings but never emits their text as a dataset. It intentionally has no email, phone, address, person, price or lead extractor.
- Reports the final response URL so an agent can cite what it actually inspected.

## Use it with AI agents

Call `website-signals <url> --json`, pass the JSON to the next step, and describe `missing` as “not observed in this response”—never as a verdict about the business. Exit code `0` means the observation was made; exit code `2` means the URL could not produce an HTML observation. The package API is also available:

```python
from website_signals import inspect_site

report = inspect_site("example.org")
if report["status"] == "ok":
    print(report["observations"]["present"])
```

## Limits

- Only the returned HTML is inspected; JavaScript is not executed and linked pages are not crawled.
- A missing signal means it was not observed in this response, not that the site lacks it.
- Feature detection is deliberately pattern-based and can miss unusual labels or markup.
- The fetcher does not bypass access controls, CAPTCHA, login walls or rate limits. Check the site's rules before automating requests.

## About

Built by Ravi Shanker Chaturvedi at RAD Media, Mumbai. website-signals comes from turning public site checks into evidence-shaped observations before business research; we build AI systems for growing businesses. Questions, bugs or a custom build: open an issue.
