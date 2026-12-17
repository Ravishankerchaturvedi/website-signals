from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import inspect_html, inspect_site


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Observe capabilities published in a site's public HTML")
    parser.add_argument("url")
    parser.add_argument("--json", action="store_true", help="print one JSON report")
    args = parser.parse_args(argv)
    local_file = Path(args.url)
    if local_file.is_file() and local_file.suffix.lower() in {".html", ".htm"}:
        result = inspect_html(local_file.read_text(encoding="utf-8"), input_url=args.url)
    else:
        result = inspect_site(args.url)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"{result['status']}: {result.get('url', args.url)}")
        if result["status"] == "ok":
            obs = result["observations"]
            print("present: " + ", ".join(obs["present"]))
            print("missing: " + ", ".join(obs["missing"]))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    sys.exit(main())
