"""CLI for university-mcp-kit: discover, scaffold, serve (stdio/http/sse), harness, tools-schema."""

from __future__ import annotations

import argparse
import json
import sys

from uni_mcp_kit import __version__
from uni_mcp_kit.discovery import discover_university_services
from uni_mcp_kit.harness import (
    DEFAULT_LOCAL_BASE_URL,
    DEFAULT_LOCAL_MODEL,
    LocalLLMHarness,
    build_openai_tool_schemas,
)
from uni_mcp_kit.scaffold import scaffold_university_mcp
from uni_mcp_kit.server import mcp as mcp_server
from uni_mcp_kit.server import run_server


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="uni-mcp",
        description="Universal MCP server auto-discovery, scaffold, and local LLM harness for any university.",
    )
    parser.add_argument("--version", action="version", version=f"university-mcp-kit {__version__}")
    sub = parser.add_subparsers(dest="command")

    srv = sub.add_parser("serve", help="Start the MCP server (stdio, sse, or streamable-http)")
    srv.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio")
    srv.add_argument("--host", default="127.0.0.1")
    srv.add_argument("--port", type=int, default=8765)

    har = sub.add_parser(
        "harness",
        help="Run any local OpenAI-compatible LLM (Ollama, LM Studio, llama.cpp, vLLM) with uni-mcp tools",
    )
    har.add_argument("--model", default=DEFAULT_LOCAL_MODEL)
    har.add_argument("--base-url", default=DEFAULT_LOCAL_BASE_URL)
    har.add_argument("--api-key", default=None)
    har.add_argument("-p", "--prompt", default=None, help="Run a single prompt and exit")

    sub.add_parser("tools-schema", help="Export OpenAI-compatible JSON tool schemas")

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
        run_server(
            transport=getattr(args, "transport", "stdio"),
            host=getattr(args, "host", "127.0.0.1"),
            port=getattr(args, "port", 8765),
        )
        return

    if cmd == "tools-schema":
        print(json.dumps(build_openai_tool_schemas(mcp_server), indent=2, ensure_ascii=False))
        return

    if cmd == "harness":
        harness = LocalLLMHarness(
            mcp_server,
            base_url=args.base_url,
            model=args.model,
            api_key=args.api_key,
        )
        try:
            if args.prompt:
                print(harness.ask(args.prompt))
                return
            print(f"university-mcp-kit Local LLM Harness ({harness.model} @ {harness.base_url})")
            while True:
                try:
                    msg = input("You > ").strip()
                except (EOFError, KeyboardInterrupt):
                    print()
                    break
                if not msg or msg.lower() in {"exit", "quit"}:
                    break
                try:
                    print(f"\nAssistant > {harness.ask(msg)}\n")
                except Exception as exc:
                    print(f"Error: {exc}", file=sys.stderr)
        finally:
            harness.close()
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
