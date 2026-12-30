#!/usr/bin/env python3
"""
Generate a static about.html page summarizing the Python, Mathics3,
optional dependency, and build environment for Mathics3-Frontend-live.
"""

import argparse
import datetime as dt
import html
import importlib.metadata
import json
import os
import platform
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
    system_info: dict[str, Any] = {}

    try:
        from mathics import optional_software as m_opt  # type: ignore
        from mathics import version_info as m_ver  # type: ignore

        mathics_version_info = {str(k): str(v) for k, v in dict(m_ver).items()}
        optional_software = {str(x) for x in m_opt}
    except Exception:
        pass

    try:
        from mathics.core.definitions import Definitions  # type: ignore
        from mathics.system_info import mathics_system_info  # type: ignore

        defs = Definitions(add_builtin=False)
        system_info = dict(mathics_system_info(defs))
    except Exception:
        pass

    staged_wheels: list[str] = []
    if pypi_dir and pypi_dir.is_dir():
        staged_wheels = sorted(p.name for p in pypi_dir.glob("*.whl"))

    tz_name = dt.datetime.now().astimezone().tzname() or "UTC"
    utc_offset = dt.datetime.now().astimezone().utcoffset()
    offset_hours = (
        f"{utc_offset.total_seconds() / 3600:+.1f}h from UTC"
        if utc_offset is not None
        else tz_name
    )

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


def render_html(info: dict[str, Any], title: str) -> str:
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

    return f"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{title_esc}</title>
    <style>
      :root {{
        --primary-color: #16599c;
        --primary-light: #2171c7;
        --text-color: #333;
        --bg-color: #f5f7fa;
        --card-bg: #ffffff;
      }}
      *, *::before, *::after {{ box-sizing: border-box; }}
      body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        line-height: 1.6;
        color: var(--text-color);
        background: var(--bg-color);
        margin: 0;
      }}
      header {{
        background: var(--primary-color);
        padding: 1rem 1.5rem;
        margin-bottom: 2rem;
      }}
      header a {{
        color: #fff;
        text-decoration: none;
        font-weight: 600;
        margin-right: 1.25rem;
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
        background: var(--card-bg);
        border-radius: 8px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
      }}
      h1, h2 {{ color: var(--primary-color); margin-top: 0; }}
      ul {{ margin: 0; padding-left: 1.25rem; }}
      li + li {{ margin-top: 0.35rem; }}
      code {{ background: #f1f3f5; padding: 0.1rem 0.35rem; border-radius: 3px; }}
      a {{ color: var(--primary-color); text-decoration: none; }}
      a:hover {{ color: var(--primary-light); text-decoration: underline; }}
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
    <header>
      <a href="./index.html">Mathics3 Live Shell</a>
      <a href="./lab/">JupyterLab</a>
      <a href="https://github.com/Mathics3">GitHub</a>
    </header>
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

        <aside>
          <div class="card">
            <h2>Navigation</h2>
            <ul>
              <li><a href="./index.html">Live Shell</a></li>
              <li><a href="./lab/">JupyterLab Notebook</a></li>
              <li><a href="./lab/index.html?path=Mathics3-Live-Gallery.ipynb">Mathics3 Live Gallery</a></li>
              <li><a href="./about.html">About</a></li>
            </ul>
          </div>
        </aside>
      </div>
      <footer>
        <p>Copyright &copy; 2026 The Mathics3 Team.</p>
      </footer>
    </div>
  </body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("dist/info.html"),
        help="Output HTML path (default: dist/info.html)",
    )
    parser.add_argument(
        "--pypi-dir",
        type=Path,
        default=None,
        help="Optional directory containing staged .whl files to list",
    )
    parser.add_argument(
        "--title",
        default="Mathics3 Live Build Information",
        help="Page title",
    )
    args = parser.parse_args()

    repo_dir = Path(__file__).resolve().parent.parent
    info = collect_info(repo_dir, args.pypi_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render_html(info, args.title), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
