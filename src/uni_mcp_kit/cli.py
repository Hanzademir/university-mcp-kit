"""CLI for university-mcp-kit: discover, scaffold, and serve."""

from __future__ import annotations

import argparse
import json

from uni_mcp_kit import __version__
from uni_mcp_kit.discovery import discover_university_services
from uni_mcp_kit.scaffold import scaffold_university_mcp
from uni_mcp_kit.server import run_server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="uni-mcp",
        description="Universal MCP server auto-discovery & scaffold kit for any university.",
    )
    parser.add_argument("--version", action="version", version=f"university-mcp-kit {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("serve", help="Start the university-mcp-kit MCP server over stdio")

    disc = sub.add_parser(
        "discover", help="Auto-discover public student services on a university domain"
    )
    disc.add_argument(
        "domain", help="University domain (e.g. itu.edu.tr, harvard.edu, metu.edu.tr)"
    )
    disc.add_argument("--name", default=None, help="Optional display name of the university")
    disc.add_argument("--no-subdomains", action="store_true", help="Only inspect homepage links")

    scaf = sub.add_parser(
        "scaffold", help="Generate a standalone MCP server project for a university"
    )
    scaf.add_argument("--name", required=True, help="University name (e.g. 'Harvard University')")
    scaf.add_argument("--domain", required=True, help="University domain (e.g. 'harvard.edu')")
    scaf.add_argument("--out", required=True, help="Target directory for the generated project")
    scaf.add_argument("--scale", default="us_4", choices=["us_4", "tr_4"], help="Default GPA scale")
    scaf.add_argument("--skip-discovery", action="store_true", help="Skip live endpoint discovery")

    args = parser.parse_args(argv)
    cmd = args.command or "serve"

    if cmd == "serve":
        run_server()
        return

    if cmd == "discover":
        res = discover_university_services(
            args.domain,
            university_name=args.name,
            probe_subdomains=not args.no_subdomains,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if cmd == "scaffold":
        discovered = {}
        if not args.skip_discovery:
            info = discover_university_services(args.domain, university_name=args.name)
            discovered = info.get("discovered_services", {})
        res = scaffold_university_mcp(
            university_name=args.name,
            domain=args.domain,
            output_dir=args.out,
            grade_scale=args.scale,
            discovered_services=discovered,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
