---
name: website-signals
description: Observe what a public business website has and lacks from its HTML. Use when an agent needs evidence-shaped site signals without collecting contact values or making business verdicts.
---

# website-signals

Run `website-signals <domain-or-url> --json` for one machine-readable observation report. It reads the public HTML returned for the URL, reports present and missing page features, and never extracts email addresses, phone numbers, names, prices or lead records.

The report describes only the fetched page. Treat missing signals as “not observed in this response”, not as proof that the business lacks the capability. Use the exact `url` in the result as the page provenance.

```bash
hermes skills install https://raw.githubusercontent.com/Ravishankerchaturvedi/website-signals/main/skills/website-signals/SKILL.md
website-signals example.org --json
```
