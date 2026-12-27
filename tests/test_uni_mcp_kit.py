"""Unit tests for university-mcp-kit: security firewall, auto-discovery, scaffolding, and universal GPA."""

from __future__ import annotations

import json

import httpx
import pytest

from uni_mcp_kit.discovery import detect_lms_platform, discover_university_services
from uni_mcp_kit.gpa import calculate_universal_gpa
from uni_mcp_kit.scaffold import scaffold_university_mcp
from uni_mcp_kit.security import (
    SecurityError,
    SisFirewallError,
    enforce_sis_firewall,
    validate_university_url,
)


def test_domain_lock_and_sis_firewall():
    assert validate_university_url(
        "https://library.harvard.edu/search", allowed_domain="harvard.edu"
    )
    with pytest.raises(SecurityError):
        validate_university_url("https://evil.com/login", allowed_domain="harvard.edu")
    with pytest.raises(SecurityError):
        validate_university_url("http://harvard.edu/", allowed_domain="harvard.edu")

    with pytest.raises(SisFirewallError):
        enforce_sis_firewall(
            "https://sis.harvard.edu/registration_cancel",
            allowed_domain="harvard.edu",
        )
    with pytest.raises(SisFirewallError):
        enforce_sis_firewall(
            "https://obs.itu.edu.tr/student",
            allowed_domain="itu.edu.tr",
            payload={"action": "kayit_dondur"},
        )


def test_discovery_engine_detects_lms_and_links():
    assert (
        detect_lms_platform("<html>Moodle theme/boost</html>", "https://lms.example.edu")
        == "moodle"
    )
    assert (
        detect_lms_platform("<html>Instructure Canvas</html>", "https://canvas.harvard.edu")
        == "canvas"
    )

    home_html = """
    <html><head><title>Example University</title></head><body>
      <a href="https://canvas.example.edu/">Canvas LMS</a>
      <a href="https://library.example.edu/">University Library</a>
      <a href="https://dining.example.edu/menu">Campus Dining Menu</a>
      <a href="https://registrar.example.edu/academic-calendar">Academic Calendar</a>
      <a href="https://outside.other.org/news">External Link</a>
    </body></html>
    """
    transport = httpx.MockTransport(lambda req: httpx.Response(200, text=home_html))
    res = discover_university_services(
        "example.edu",
        university_name="Example University",
        probe_subdomains=False,
        http_client=httpx.Client(transport=transport),
    )
    assert res["domain"] == "example.edu"
    assert "library" in res["discovered_services"]
    assert "dining" in res["discovered_services"]
    assert "calendar" in res["discovered_services"]
    assert all("other.org" not in str(v) for v in res["discovered_services"].values())


def test_scaffold_generates_complete_university_mcp_project(tmp_path):
    out = tmp_path / "harvard-mcp"
    res = scaffold_university_mcp(
        university_name="Harvard University",
        domain="harvard.edu",
        output_dir=out,
        grade_scale="us_4",
        discovered_services={
            "library": [{"title": "Harvard Library", "url": "https://library.harvard.edu/"}]
        },
    )
    assert res["cli_name"] == "harvard-mcp"
    assert (out / "pyproject.toml").exists()
    assert (out / "src" / "harvard_mcp" / "server.py").exists()
    cfg = json.loads((out / "university_config.json").read_text(encoding="utf-8"))
    assert cfg["domain"] == "harvard.edu"
    assert cfg["default_grade_scale"] == "us_4"


def test_universal_gpa_us_and_tr_scales():
    us = calculate_universal_gpa(
        [
            {"code": "CS50", "credits": 4, "grade": "A"},
            {"code": "MATH21A", "credits": 4, "grade": "A-"},
        ],
        scale="us_4",
    )
    assert us["semester_gpa"] == 3.85

    tr = calculate_universal_gpa(
        [
            {"code": "BLG 101", "credits": 3, "grade": "AA"},
            {"code": "MAT 103", "credits": 4, "grade": "BA"},
        ],
        scale="tr_4",
    )
    assert tr["semester_gpa"] == 3.71
