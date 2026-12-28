# university-mcp-kit

<p>
  <img alt="Version" src="https://img.shields.io/badge/version-0.2.0-111827">
  <img alt="Universal" src="https://img.shields.io/badge/universities-Any%20University-2563eb">
  <img alt="SIS Firewall" src="https://img.shields.io/badge/SIS-Hard--Coded%20Read--Only%20Firewall-16a34a">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-475569">
</p>

**English:** A universal Model Context Protocol (MCP) template, live service auto-discovery tool, and project scaffolder for **any university in the world** (Harvard, ITU, METU, Stanford, Boğaziçi, MIT, etc.). Give it a university domain — it discovers public LMS, library, calendar, dining, catalog, map, and announcement endpoints and generates a **100% local, domain-locked, SIS-firewalled MCP server** ready for Cursor, Claude, Antigravity, or Cherry Studio.

**Türkçe:** Dünyadaki **herhangi bir üniversite** (İTÜ, Harvard, ODTÜ, Boğaziçi, Bilkent, Stanford vb.) için evrensel MCP sunucusu şablonu, canlı servis keşif aracı ve proje üreticisi. Sadece üniversitenin alan adını verin (`itu.edu.tr`, `harvard.edu` vb.); kamuya açık LMS, kütüphane, akademik takvim, yemekhane, katalog, harita ve duyuru adreslerini otomatik bulur ve o üniversiteye özel, **alan adı kilitli ve SAIS/OBS güvenlik duvarlı** eksiksiz bir MCP sunucusu üretir.

![university-mcp-kit demo](docs/demo.gif)

[Full-resolution demo video (MP4)](docs/demo.mp4)

> [!IMPORTANT]
> **Hard-Coded Read-Only SIS Security Firewall / Sabit Salt-Okunur Güvenlik Duvarı:** Every generated university MCP server includes `enforce_sis_firewall()` in code. Registration freeze (kayıt dondurma), registration cancellation (kayıt silme/iptal), course add/drop/withdraw, petition submission, and personal data edits are permanently blocked before any network request can leave your machine. CAPTCHA bypass is strictly forbidden.

## How It Works (2 Commands)

### 1. Discover any university's live services
```bash
uv sync
uv run uni-mcp discover harvard.edu --name "Harvard University"
uv run uni-mcp discover itu.edu.tr --name "Istanbul Technical University"
```
Detects LMS platforms (`Moodle`, `Canvas`, `Blackboard`, `Sakai`, `Ninova`), Library catalogs, Academic Calendars, Dining/Cafeteria pages, Campus Maps/Shuttles, and Announcements.

### 2. Scaffold a tailored MCP server for that university
```bash
uv run uni-mcp scaffold --name "Harvard University" --domain harvard.edu --scale us_4 --out ./harvard-mcp
uv run uni-mcp scaffold --name "Istanbul Technical University" --domain itu.edu.tr --scale tr_4 --out ./itu-mcp
```

### 3. Or run with any Local / Uncensored LLM (Ollama, LM Studio, llama.cpp, vLLM)
```bash
uv run uni-mcp harness --model qwen2.5:7b --base-url http://127.0.0.1:11434/v1
uv run uni-mcp serve --transport streamable-http --host 127.0.0.1 --port 8765
uv run uni-mcp tools-schema
```

### 4. Or let your AI agent build it automatically (`SKILL.md` + MCP Server)
Connect `university-mcp-kit` (`uv run uni-mcp serve`) to Cursor, Claude, or Antigravity, or load [`skills/build-university-mcp/SKILL.md`](skills/build-university-mcp/SKILL.md). Then just ask:
> *"Discover Stanford's campus services and build a custom `stanford-mcp` server for me."*

## Included Building Blocks

- **HTTPS Domain Lock (`security.py`):** Credentials can only ever be sent to `*.<university_domain>` over HTTPS.
- **Read-Only SIS Firewall (`enforce_sis_firewall`):** Hard-coded allowlist + denylist blocking destructive student-record actions.
- **Polite Rate Limiter (`RateLimiter`):** Configurable via `UNI_MCP_RATE_LIMIT` so university servers are never overloaded.
- **Universal GPA Calculator (`gpa.py`):** Supports both `us_4` (`A/A-/B+...`) and `tr_4` (`AA/BA/BB...`) 4.00 scales, repeat replacement, and target CGPA planning.
- **Reference Implementation:** Battle-tested on [`metu-mcp`](https://github.com/Hanzademir/mcp-metu) (METU Ankara & NCC).

## Development

```bash
uv sync --extra dev
uv run ruff check .
uv run pytest
```

## License

MIT — see [LICENSE](LICENSE).
