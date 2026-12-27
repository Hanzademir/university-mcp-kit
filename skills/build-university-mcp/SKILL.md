---
name: build-university-mcp
description: Discover any university's public services (LMS, Library, Calendar, Dining, Catalog, Map, Announcements) and scaffold a domain-locked, SIS-firewalled MCP server tailored to that university.
---

# Build a Custom University MCP Server

Use this skill whenever a user asks:
- "Build an MCP server for ITU / Harvard / Stanford / Boğaziçi / <any university>"
- "Connect Claude / Cursor / Antigravity to my university's LMS, calendar, dining, and library"

## Workflow

1. **Discover Live Services (Read-Only):**
   Run `discover_university(domain="<uni-domain>", university_name="<Uni Name>")` (or CLI `uv run uni-mcp discover <uni-domain>`).
   This probes public HTTPS pages and detects:
   - LMS platform (`moodle`, `canvas`, `blackboard`, `sakai`, `ninova`, or `custom`)
   - Library catalog & open thesis repository
   - Academic calendar, dining/cafeteria, campus map/shuttle, and announcements RSS.
2. **Scaffold the Tailored Project:**
   Run `scaffold_university(university_name=..., domain=..., output_dir=..., grade_scale="us_4"|"tr_4")`.
3. **Implement University-Specific Parsers:**
   Add clean BeautifulSoup/JSON parsers for the discovered endpoints, always citing `source_url` and last-checked timestamp.
4. **Non-Negotiable Safety Rules:**
   - **Domain Lock:** Keep `validate_university_url(url, allowed_domain=...)` on every authenticated call.
   - **Hard-Coded Read-Only SIS Firewall:** NEVER expose registration freeze, cancellation, course add/drop/withdraw, petition submission, or personal data modification.
   - **No CAPTCHA Bypass:** Never attempt to solve or bypass reCAPTCHA/hCaptcha/Turnstile gates.
   - **Local Credentials Only:** Store passwords/tokens strictly in OS Keyring (`keyring`).
