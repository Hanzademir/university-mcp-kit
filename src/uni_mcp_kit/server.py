"""FastMCP server for university-mcp-kit: auto-discover & scaffold an MCP server for ANY university."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from uni_mcp_kit.discovery import discover_university_services
from uni_mcp_kit.gpa import calculate_universal_gpa
from uni_mcp_kit.scaffold import scaffold_university_mcp

mcp = FastMCP(
    "university-mcp-kit",
    instructions=(
        "Universal MCP builder for any university (ITU, Harvard, METU, Stanford, Boğaziçi, etc.). "
        "When a user asks to build an MCP server for a specific university: "
        "1) Call `discover_university_services(domain)` to probe public LMS, Library, Calendar, Dining, "
        "Catalog, Map, and Announcement endpoints on that university's domain. "
        "2) Call `scaffold_university_mcp(...)` to generate a domain-locked, SIS-firewalled project. "
        "3) NEVER bypass CAPTCHAs or implement destructive SIS actions (freeze, cancel, drop, withdraw)."
    ),
)


@mcp.tool()
def discover_university(
    domain: str,
    university_name: str | None = None,
    probe_subdomains: bool = True,
) -> dict[str, Any]:
    """Probe a university's public domain (e.g. 'itu.edu.tr', 'harvard.edu') to discover LMS, Library, Calendar, Dining, and Catalog endpoints."""
    return discover_university_services(
        domain,
        university_name=university_name,
        probe_subdomains=probe_subdomains,
    )


@mcp.tool()
def scaffold_university(
    university_name: str,
    domain: str,
    output_dir: str,
    campuses: list[str] | None = None,
    grade_scale: str = "us_4",
    run_discovery_first: bool = True,
) -> dict[str, Any]:
    """Generate a complete, standalone, domain-locked & SIS-firewalled MCP server project for any university."""
    discovered: dict[str, Any] = {}
    if run_discovery_first:
        info = discover_university_services(domain, university_name=university_name)
        discovered = info.get("discovered_services", {})
    return scaffold_university_mcp(
        university_name=university_name,
        domain=domain,
        output_dir=output_dir,
        campuses=campuses,
        grade_scale=grade_scale,
        discovered_services=discovered,
    )


@mcp.tool()
def calculate_gpa(
    courses: list[dict[str, Any]],
    scale: str = "us_4",
    previous_cgpa: float | None = None,
    previous_credits: float = 0.0,
    target_cgpa: float | None = None,
    planned_next_credits: float | None = None,
) -> dict[str, Any]:
    """Universal GPA/CGPA calculator supporting 'us_4' (A/A-/B+...) and 'tr_4' (AA/BA/BB...) scales."""
    return calculate_universal_gpa(
        courses,
        scale=scale,
        previous_cgpa=previous_cgpa,
        previous_credits=previous_credits,
        target_cgpa=target_cgpa,
        planned_next_credits=planned_next_credits,
    )


@mcp.prompt()
def design_university_mcp(university_name: str, domain: str) -> str:
    """Guide an AI agent to discover services and build a tailored MCP server for any university."""
    return (
        f"Build an unofficial, 100% local MCP server for {university_name} ({domain}) using university-mcp-kit.\n\n"
        f"1. Call `discover_university(domain='{domain}', university_name='{university_name}')` to detect live public endpoints "
        "(LMS platform like Moodle/Canvas/Ninova, Library catalog, Academic Calendar, Dining, Campus Map, RSS announcements).\n"
        "2. Call `scaffold_university(...)` to generate the domain-locked project with the hard-coded Read-Only SIS Security Firewall.\n"
        "3. Add clean BeautifulSoup/JSON parsers for the discovered endpoints, write unit tests with mocked HTTP, and NEVER bypass CAPTCHAs "
        "or expose destructive SIS actions (registration freeze, cancellation, course drop/withdraw, petitions)."
    )


def run_server(
    *,
    transport: str = "stdio",
    host: str = "127.0.0.1",
    port: int = 8765,
) -> None:
    if transport in {"sse", "streamable-http"}:
        mcp.settings.host = host
        mcp.settings.port = port
        mcp.run(transport=transport)  # type: ignore[arg-type]
        return
    mcp.run()
