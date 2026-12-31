#!/usr/bin/env python3
"""Inject shared header and footer partials into static HTML pages."""

import argparse
import re
from pathlib import Path


def render_header(header_html: str, active_nav: str | None) -> str:
    def repl(match: re.Match[str]) -> str:
        tag = match.group(0)
        nav_match = re.search(r'data-nav="([^"]+)"', tag)
        if active_nav and nav_match and nav_match.group(1) == active_nav:
            if 'aria-current=' not in tag:
                tag = tag[:-1] + ' aria-current="page">'
        return tag

    return re.sub(r"<a\b[^>]*>", repl, header_html)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--partials-dir", type=Path, default=Path("static/partials"))
    parser.add_argument("--active-nav", default=None)
    args = parser.parse_args()

    header = render_header(
        (args.partials_dir / "header.html").read_text(encoding="utf-8").strip(),
        args.active_nav,
    )
    footer = (args.partials_dir / "footer.html").read_text(encoding="utf-8").strip()

    content = args.input.read_text(encoding="utf-8")
    if "<!-- HEADER_PARTIAL -->" not in content:
        raise ValueError(f"Missing header partial markers in {args.input}")

    if "<!-- FOOTER_PARTIAL -->" not in content:
        raise ValueError(f"Missing footer partial markers in {args.input}")

    for partial, template in (
        ("<!-- HEADER_PARTIAL -->", header),
        ("<!-- FOOTER_PARTIAL -->", footer)
        ):
        content = content.replace(partial, template)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
