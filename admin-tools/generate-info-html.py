#!/usr/bin/env python3
"""
Generate a static info.html page summarizing the Python, Mathics3,
optional dependency, and build environment for Mathics3-Frontend-live.
"""

import argparse
import datetime as dt
import html
import importlib.metadata
import platform
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


OPTIONAL_PACKAGES = (
    "scipy",
    "networkx",
    "nltk",
    "pyicu",
    "pal",
    "scikit-learn",
)

REQUIRED_PACKAGES = (
    "mpmath",
    "numpy",
    "sympy",
    "Pillow",
)

ACTIVE_NAV_GUARD_SCRIPT = """<script>
      document.addEventListener("DOMContentLoaded", function () {
        document.querySelectorAll('.site-nav a[aria-current="page"]').forEach(function (link) {
          link.removeAttribute("target");
          link.addEventListener("click", function (event) {
            event.preventDefault();
          });
        });
      });
    </script>"""


def pkg_version(dist_name: str) -> str:
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def git_revision(repo_dir: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=repo_dir,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "unknown"
    except Exception:
        return "unknown"


def collect_info(repo_dir: Path, pypi_dir: Path | None) -> dict[str, Any]:
    mathics_version_info: dict[str, str] = {}
    optional_software: set[str] = set()

    try:
        from mathics import optional_software as m_opt  # type: ignore
        from mathics import version_info as m_ver  # type: ignore

        mathics_version_info = {str(k): str(v) for k, v in dict(m_ver).items()}
        optional_software = {str(x) for x in m_opt}
    except Exception:
        pass

    staged_wheels: list[str] = []
    if pypi_dir and pypi_dir.is_dir():
        staged_wheels = sorted(p.name for p in pypi_dir.glob("*.whl"))

    return {
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        ),
        "git_commit": git_revision(repo_dir),
        "python_version": sys.version.replace("\n", " "),
        "python_implementation": platform.python_implementation(),
        "mathics3_version": mathics_version_info.get(
            "mathics", pkg_version("Mathics3")
        ),
        "mathics3_scanner_version": mathics_version_info.get(
            "Mathics3-scanner", pkg_version("Mathics3-scanner")
        ),
        "notebooks_version": pkg_version("Mathics3-Frontend-notebooks"),
        "required": {
            name: mathics_version_info.get(
                name.lower(),
                mathics_version_info.get(name, pkg_version(name)),
            )
            for name in REQUIRED_PACKAGES
        },
        "optional": {
            name: mathics_version_info.get(name, pkg_version(name))
            for name in OPTIONAL_PACKAGES
            if (name in optional_software or pkg_version(name) != "not installed")
        },
        "staged_wheels": staged_wheels,
    }


def render_kv_list(items: dict[str, Any], *, code_values: bool = False) -> str:
    rows = []
    for key, val in items.items():
        k_esc = html.escape(str(key))
        v_esc = html.escape(str(val))
        val_html = f"<code>{v_esc}</code>" if code_values else v_esc
        rows.append(f"          <li><strong>{k_esc}:</strong> {val_html}</li>")
    return "\n".join(rows)


def render_header(
    partials_dir: Path | None = None,
    active_nav: str = "info",
) -> str:
    """Return the site header HTML, preferring the shared partial if available."""
    if partials_dir is not None:
        for candidate in (
            partials_dir / "header.html",
        ):
            if candidate.is_file():
                header_html = candidate.read_text(encoding="utf-8")
                if active_nav:
                    pattern = rf'(<a\b[^>]*\bdata-nav="{re.escape(active_nav)}"[^>]*)(>)'
                    replacement = r'\1 aria-current="page"\2'
                    header_html, count = re.subn(pattern, replacement, header_html, count=1)
                    if count == 0:
                        header_html = re.sub(
                            r'(<a\b[^>]*\bhref="\./info\.html"[^>]*)(>)',
                            replacement,
                            header_html,
                            count=1,
                        )
                return header_html

    return """<header class="site-header">
      <a class="brand" href="https://mathics.org" target="_blank" rel="noopener noreferrer" aria-label="Mathics3">
        <span class="heptatom-box">
          <svg width="36" height="36" viewBox="0 0 256 256" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
            <defs>
              <radialGradient id="h_grad_info" cx="1729.18" cy="521.34" r="12.19" gradientTransform="matrix(10.49,0,0,10.49,-17867,-4878)" gradientUnits="userSpaceOnUse">
                <stop offset="0" style="stop-color:#000000;stop-opacity:0.6" />
                <stop offset="1" style="stop-color:#1e1e1e;stop-opacity:1" />
              </radialGradient>
            </defs>
            <g transform="translate(-155.16,-466.04)">
              <path style="fill:none; stroke:url(#h_grad_info); stroke-width:10.5;" d="m 282.6,636.1 c -374.6,0 266.1,-308.5 32.6,-15.5 C 81.6,913.5 239.6,220.0 322.9,585.4 406.3,950.7 -37.0,394.8 300.4,557.4 637.9,720.0 -72.6,720.3 264.8,557.8 602.3,395.2 159.2,950.0 242.6,584.7 325.9,219.4 485.1,549.3 251.5,256.3 -233.5,-36.6 405.6,270.7 31.0,270.7 Z M 164.6,557.4 c 14.0,-43.1 73.0,-86.1 118.5,-86.1 45.4,0 104.4,42.9 118.5,86.1 14.0,43.1 -8.5,112.6 -45.2,139.3 -36.7,26.6 -109.7,26.6 -146.4,0 -36.7,-26.6 -59.2,-96.1 -45.2,-139.3 z" />
            </g>
          </svg>
        </span>
        <svg width="156" height="56" viewBox="0 0 41.346001 14.768923" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <defs>
            <linearGradient id="m3_grad_info" x1="11.727519" y1="7.0216355" x2="13.798133" y2="-20.792307" gradientUnits="userSpaceOnUse" gradientTransform="matrix(0.85742597,0,0.10905561,1.1662814,0.35498423,-1.7059788)">
              <stop style="stop-color:#000000;stop-opacity:1;" offset="0" />
              <stop style="stop-color:#f4e3d7;stop-opacity:1" offset="1" />
            </linearGradient>
          </defs>
          <g transform="translate(-1.1178945,-1.4609905)">
            <text xml:space="preserve" style="font-size:10.5833px;font-family:'Times New Roman',serif;stroke-width:0.264583" x="1.1141716" y="8.8093557">
              <tspan x="1.1141716" y="8.8093557">Mathics3</tspan>
            </text>
            <text xml:space="preserve" style="font-size:9.08537px;font-family:'Times New Roman',serif;fill:url(#m3_grad_info);fill-opacity:1;stroke-width:0.227133" x="-3.6577182" y="-12.643151" transform="matrix(1.1676865,0,-0.41230535,-0.85639427,0,0)">
              <tspan x="-3.6577182" y="-12.643151">Mathics3</tspan>
            </text>
          </g>
        </svg>
      </a>

      <nav class="site-nav" aria-label="Primary">
        <a href="./lab/">JupyterLab</a>
        <a href="./lab/index.html?path=Mathics3-Live-Gallery.ipynb">Gallery</a>
        <a href="./about.html" target="_blank" rel="noopener noreferrer" data-nav="about">About</a>
        <a href="./info.html" target="_blank" rel="noopener noreferrer" data-nav="info" aria-current="page">Build Information</a>
        <a href="https://github.com/Mathics3" target="_blank" rel="noopener noreferrer">GitHub</a>
      </nav>
    </header>"""


def render_html(
    info: dict[str, Any],
    title: str,
    partials_dir: Path | None = None,
) -> str:
    title_esc = html.escape(title)
    wheels_section = ""
    if info["staged_wheels"]:
        wheel_items = "\n".join(
            f"          <li><code>{html.escape(w)}</code></li>"
            for w in info["staged_wheels"]
        )
        wheels_section = f"""
        <section class="card">
          <h2>Staged Wheels (<code>pypi/</code>)</h2>
          <ul>
{wheel_items}
          </ul>
        </section>"""

    header_html = render_header(partials_dir=partials_dir, active_nav="info")

    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title_esc}</title>
    <link rel="stylesheet" href="./header.css" />
    <style>
      *, *::before, *::after {{ box-sizing: border-box; }}
      body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        line-height: 1.6;
        color: var(--text-color, #333);
        background: var(--bg-color, #f5f7fa);
        margin: 0;
      }}
      .container {{
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 20px 2rem;
      }}
      .row {{
        display: flex;
        align-items: flex-start;
        gap: 2rem;
      }}
      main {{ flex: 1 1 auto; min-width: 0; }}
      aside {{ flex: 0 0 280px; min-width: 240px; }}
      .card {{
        background: var(--card-bg, #ffffff);
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
      }}
      h1, h2 {{ color: var(--primary-color, #16599c); margin-top: 0; }}
      ul {{ margin: 0; padding-left: 1.25rem; }}
      li + li {{ margin-top: 0.35rem; }}
      code {{ background: #f1f3f5; padding: 0.1rem 0.35rem; border-radius: 3px; }}
      a {{ color: var(--primary-color, #16599c); text-decoration: none; }}
      a:hover {{ color: var(--primary-light, #2171c7); text-decoration: underline; }}
      footer {{
        border-top: 1px solid #ddd;
        padding: 1.5rem 0;
        text-align: center;
        color: #666;
      }}
      @media (max-width: 768px) {{
        .row {{ flex-direction: column; }}
        aside {{ flex: none; width: 100%; min-width: 0; }}
      }}
    </style>
  </head>
  <body>
    {header_html}
    <div class="container">
      <div class="row">
        <main>
          <section class="card">
            <h1>{title_esc}</h1>
            <p><strong>Generated:</strong> {html.escape(info["generated_utc"])}</p>
            <p><strong>Git Commit:</strong> <code>{html.escape(info["git_commit"])}</code></p>
          </section>

          <section class="card">
            <h2>Python</h2>
            <ul>
              <li><strong>Version:</strong> {html.escape(info["python_version"])}</li>
              <li><strong>Implementation:</strong> {html.escape(info["python_implementation"])}</li>
            </ul>
          </section>

          <section class="card">
            <h2>Mathics3 Software</h2>
            <ul>
              <li><strong>Mathics3:</strong> {html.escape(info["mathics3_version"])}</li>
              <li><strong>Mathics3-scanner:</strong> {html.escape(info["mathics3_scanner_version"])}</li>
              <li><strong>Mathics3-Frontend-notebooks:</strong> {html.escape(info["notebooks_version"])}</li>
            </ul>
          </section>

          <section class="card">
            <h2>Required Software</h2>
            <ul>
{render_kv_list(info["required"])}
            </ul>
          </section>

          <section class="card">
            <h2>Optional Software</h2>
            <ul>
{render_kv_list(info["optional"])}
            </ul>
          </section>
{wheels_section}
        </main>
      </div>
      <footer>
        <p>Copyright &copy; 2026 The Mathics3 Team.</p>
      </footer>
    </div>
    {ACTIVE_NAV_GUARD_SCRIPT}
  </body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("pyodide-files/info.html"),
        help="Output HTML path (default: pyodide-files/info.html)",
    )
    parser.add_argument(
        "--pypi-dir",
        type=Path,
        default=None,
        help="Optional directory containing staged .whl files to list",
    )
    parser.add_argument(
        "--partials-dir",
        type=Path,
        default=None,
        help="Optional directory containing shared header.html",
    )
    parser.add_argument(
        "--title",
        default="Mathics3 Live Build Information",
        help="Page title",
    )
    args = parser.parse_args()

    repo_dir = Path(__file__).resolve().parent.parent
    partials_dir = args.partials_dir
    if partials_dir is None:
        default_partials = repo_dir / "static-html" / "partials"
        if default_partials.is_dir():
            partials_dir = default_partials

    info = collect_info(repo_dir, args.pypi_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        render_html(info, args.title, partials_dir=partials_dir),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
