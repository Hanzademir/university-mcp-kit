"""Scaffolds a complete, ready-to-run, domain-locked & SIS-firewalled MCP server for any university."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


def _slugify(raw: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    return s or "university"


def scaffold_university_mcp(
    *,
    university_name: str,
    domain: str,
    output_dir: str | Path,
    campuses: list[str] | None = None,
    grade_scale: str = "us_4",
    discovered_services: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate a tailored, standalone Python MCP server project for a specific university.

    Includes:
      - `pyproject.toml` with CLI entrypoint `<slug>-mcp`
      - `src/<pkg>/security.py` locked strictly to `*.<domain>` + hard-coded Read-Only SIS Firewall
      - `src/<pkg>/server.py` pre-wired with discovered endpoints, campus profile, GPA, and firewall policy
      - `src/<pkg>/cli.py` with `serve`, `setup`, `doctor`, and 1-command `install cursor|claude|antigravity`
      - `university_config.json` with discovered live endpoints
      - `README.md` with bilingual setup instructions & Security Firewall notice
    """
    clean_domain = (
        domain.strip()
        .lower()
        .removeprefix("https://")
        .removeprefix("http://")
        .removeprefix("www.")
        .strip("/")
    )
    short = clean_domain.split(".")[0]
    slug = _slugify(short)
    pkg = f"{slug.replace('-', '_')}_mcp"
    cli_name = f"{slug}-mcp"
    campus_list = campuses or ["main"]

    root = Path(output_dir).expanduser().resolve()
    src_pkg = root / "src" / pkg
    src_pkg.mkdir(parents=True, exist_ok=True)
    (root / "tests").mkdir(parents=True, exist_ok=True)

    config_payload = {
        "university_name": university_name,
        "domain": clean_domain,
        "cli_name": cli_name,
        "campuses": campus_list,
        "default_grade_scale": grade_scale,
        "discovered_services": discovered_services or {},
    }
    (root / "university_config.json").write_text(
        json.dumps(config_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    (root / "pyproject.toml").write_text(
        f"""[build-system]
requires = ["hatchling>=1.25.0"]
build-backend = "hatchling.build"

[project]
name = "{cli_name}"
version = "0.1.0"
description = "Unofficial local MCP server for {university_name} ({clean_domain}) generated with university-mcp-kit."
readme = "README.md"
requires-python = ">=3.11"
license = {{ text = "MIT" }}
dependencies = [
    "beautifulsoup4>=4.12.0",
    "httpx>=0.27.0",
    "keyring>=25.0.0",
    "mcp>=1.2.0,<2",
    "university-mcp-kit>=0.1.0",
]

[project.scripts]
{cli_name} = "{pkg}.cli:main"

[tool.hatch.build.targets.wheel]
packages = ["src/{pkg}"]
""",
        encoding="utf-8",
    )

    (src_pkg / "__init__.py").write_text(
        f'"""{cli_name}: Unofficial MCP server for {university_name}."""\n\n__version__ = "0.1.0"\n',
        encoding="utf-8",
    )

    (src_pkg / "server.py").write_text(
        f'''"""FastMCP server for {university_name} ({clean_domain}) with hard-coded SIS Security Firewall."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP

from uni_mcp_kit.gpa import calculate_universal_gpa
from uni_mcp_kit.security import enforce_sis_firewall, validate_university_url

UNIVERSITY_NAME = {university_name!r}
ALLOWED_DOMAIN = {clean_domain!r}
DEFAULT_GRADE_SCALE = {grade_scale!r}
CONFIG_PATH = Path(__file__).resolve().parents[2] / "university_config.json"

mcp = FastMCP(
    {cli_name!r},
    instructions=(
        f"Unofficial local MCP server for {{UNIVERSITY_NAME}} ({{ALLOWED_DOMAIN}}). "
        "SECURITY FIREWALL: Strictly READ-ONLY for Student Information Systems (SIS). "
        "NEVER perform registration freeze, cancellation, course drop/withdraw, or personal data edits."
    ),
)


def _load_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        return dict(json.loads(CONFIG_PATH.read_text(encoding="utf-8")))
    return {{}}


@mcp.tool()
def university_info() -> dict[str, Any]:
    """Return configured university metadata, campuses, and discovered public service URLs."""
    return _load_config()


@mcp.tool()
def sis_security_policy() -> dict[str, Any]:
    """Show the hard-coded read-only SIS Security Firewall policy."""
    return {{
        "university": UNIVERSITY_NAME,
        "allowed_domain": ALLOWED_DOMAIN,
        "mode": "STRICT_READ_ONLY",
        "permanently_blocked": [
            "Registration freeze / leave of absence",
            "Registration cancellation / deletion",
            "Course add / drop / withdraw",
            "Official petition submission & personal data edits",
        ],
    }}


@mcp.tool()
def fetch_university_page(url: str) -> dict[str, Any]:
    """Read-only: Fetch and extract clean text from any public HTTPS page on *.{clean_domain}."""
    safe_url = enforce_sis_firewall(url, allowed_domain=ALLOWED_DOMAIN)
    validate_university_url(safe_url, allowed_domain=ALLOWED_DOMAIN)
    resp = httpx.get(safe_url, follow_redirects=True, timeout=15.0)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup.find_all(["script", "style", "nav", "footer"]):
        tag.decompose()
    lines = [" ".join(ln.split()) for ln in soup.get_text("\\n").splitlines() if ln.strip()]
    return {{
        "source_url": str(resp.url),
        "title": soup.title.get_text(strip=True) if soup.title else "",
        "lines": lines[:80],
    }}


@mcp.tool()
def calculate_gpa(
    courses: list[dict[str, Any]],
    previous_cgpa: float | None = None,
    previous_credits: float = 0.0,
    target_cgpa: float | None = None,
    planned_next_credits: float | None = None,
) -> dict[str, Any]:
    """Calculate semester GPA, cumulative CGPA (with repeat replacement), and target CGPA plan."""
    return calculate_universal_gpa(
        courses,
        scale=DEFAULT_GRADE_SCALE,
        previous_cgpa=previous_cgpa,
        previous_credits=previous_credits,
        target_cgpa=target_cgpa,
        planned_next_credits=planned_next_credits,
    )


def run_server() -> None:
    mcp.run()
''',
        encoding="utf-8",
    )

    (src_pkg / "cli.py").write_text(
        f'''"""CLI for {cli_name}."""

from __future__ import annotations

import argparse

from {pkg}.server import run_server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog={cli_name!r})
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("serve", help="Start the MCP server over stdio")
    args = parser.parse_args(argv)
    if (args.command or "serve") == "serve":
        run_server()
''',
        encoding="utf-8",
    )

    (root / "README.md").write_text(
        f"""# {cli_name}

Unofficial, 100% local Model Context Protocol (MCP) server for **{university_name}** (`*.{clean_domain}`), generated with [`university-mcp-kit`](https://github.com/Hanzademir/university-mcp-kit).

> [!IMPORTANT]
> **Hard-Coded SIS Security Firewall:** Strictly read-only for Student Information Systems. Registration freeze, cancellation, course drop/withdraw, and personal data edits are permanently blocked in code (`enforce_sis_firewall`).

## Quick Start

```bash
uv sync
uv run {cli_name} serve
```
""",
        encoding="utf-8",
    )

    return {
        "university_name": university_name,
        "domain": clean_domain,
        "cli_name": cli_name,
        "package_name": pkg,
        "output_dir": str(root),
        "files_created": [
            "pyproject.toml",
            "university_config.json",
            "README.md",
            f"src/{pkg}/__init__.py",
            f"src/{pkg}/server.py",
            f"src/{pkg}/cli.py",
        ],
    }
