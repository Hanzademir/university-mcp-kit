"""Live university service auto-discovery engine (LMS, Library, Calendar, Dining, Catalog, Map, RSS)."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from uni_mcp_kit.security import RateLimiter

_SPACE_RE = re.compile(r"\s+")

# Common university subdomain patterns probed safely with read-only GET
_SUBDOMAIN_PROBES: dict[str, tuple[str, ...]] = {
    "lms": ("moodle", "lms", "canvas", "learn", "ninova", "odtuclass", "blackboard", "elearning"),
    "library": ("library", "lib", "kutuphane", "catalog", "librarycatalog", "hollis", "open"),
    "catalog": ("catalog", "courses", "curriculum", "obs", "sis", "my"),
    "dining": ("dining", "kafeterya", "yemekhane", "menu", "food"),
    "calendar": ("calendar", "registrar", "oidb", "akademik"),
    "map_transit": ("map", "maps", "ring", "shuttle", "transit"),
    "mail": ("mail", "webmail"),
}

_HOMEPAGE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "lms": ("moodle", "canvas", "blackboard", "ninova", "odtuclass", "courseware", "lms"),
    "library": ("library", "kütüphane", "kutuphane", "hollis", "catalog", "open"),
    "calendar": ("academic calendar", "akademik takvim", "calendar", "registrar"),
    "dining": ("dining", "cafeteria", "yemek", "kafeterya", "menu"),
    "catalog": ("course catalog", "courses", "akademik katalog", "ders kataloğu"),
    "map_transit": ("campus map", "shuttle", "ring", "harita", "ulaşım", "transit"),
    "announcements": ("news", "announcements", "duyuru", "haber", "rss", "events"),
    "health": ("health", "medical", "mediko", "sağlık", "clinic"),
}


def _clean(text: str) -> str:
    return _SPACE_RE.sub(" ", text.replace("\xa0", " ")).strip()


def detect_lms_platform(html: str, url: str) -> str:
    """Detect whether a discovered LMS endpoint runs Moodle, Canvas, Blackboard, Sakai, or Custom."""
    low = f"{url} {html[:8000]}".lower()
    if "moodle" in low or "odtuclass" in low or "theme/boost" in low:
        return "moodle"
    if "instructure" in low or "canvas" in low:
        return "canvas"
    if "blackboard" in low or "bbcswebdav" in low:
        return "blackboard"
    if "sakai" in low:
        return "sakai"
    if "ninova" in low:
        return "ninova"
    return "custom"


def discover_university_services(
    domain: str,
    *,
    university_name: str | None = None,
    probe_subdomains: bool = True,
    http_client: httpx.Client | None = None,
) -> dict[str, Any]:
    """Probe a university's public domain and homepage to discover live student services.

    Strictly read-only GET requests; never attempts login or CAPTCHA bypass.
    """
    clean_domain = (
        domain.strip().lower().removeprefix("https://").removeprefix("http://").strip("/")
    )
    clean_domain = clean_domain.removeprefix("www.")
    if not clean_domain or "." not in clean_domain:
        raise ValueError(
            f"Invalid university domain: {domain!r} (example: 'itu.edu.tr' or 'harvard.edu')."
        )

    client = http_client or httpx.Client(
        timeout=8.0,
        follow_redirects=True,
        headers={"User-Agent": "university-mcp-kit/0.1.0"},
    )
    owns = http_client is None
    limiter = RateLimiter(requests_per_second=6.0)

    discovered: dict[str, list[dict[str, str]]] = {k: [] for k in _HOMEPAGE_KEYWORDS}
    detected_lms: str | None = None
    homepage_title = ""
    homepage_url = f"https://www.{clean_domain}/"

    def _add(cat: str, title: str, url: str, source: str) -> None:
        if any(item["url"] == url for item in discovered[cat]):
            return
        if len(discovered[cat]) < 8:
            discovered[cat].append({"title": title[:90], "url": url, "source": source})

    try:
        # 1) Inspect main university homepage links
        for candidate in (f"https://www.{clean_domain}/", f"https://{clean_domain}/"):
            try:
                limiter.wait()
                resp = client.get(candidate)
                if resp.status_code == 200:
                    homepage_url = str(resp.url)
                    soup = BeautifulSoup(resp.text, "html.parser")
                    if soup.title:
                        homepage_title = _clean(soup.title.get_text(" ", strip=True))
                    for a in soup.find_all("a", href=True):
                        href = urljoin(homepage_url, str(a["href"]).strip())
                        host = (urlparse(href).hostname or "").lower()
                        if not (host == clean_domain or host.endswith(f".{clean_domain}")):
                            continue
                        txt = _clean(a.get_text(" ", strip=True))
                        hay = f"{href} {txt}".lower()
                        for cat, kws in _HOMEPAGE_KEYWORDS.items():
                            if any(kw in hay for kw in kws):
                                _add(cat, txt or host, href, "homepage")
                    break
            except httpx.HTTPError:
                continue

        # 2) Probe common subdomains (fast, read-only)
        if probe_subdomains:
            for cat, subs in _SUBDOMAIN_PROBES.items():
                for sub in subs:
                    probe_url = f"https://{sub}.{clean_domain}/"
                    try:
                        limiter.wait()
                        r = client.get(probe_url)
                        if r.status_code < 400:
                            s = BeautifulSoup(r.text, "html.parser")
                            title = _clean(s.title.get_text(" ", strip=True)) if s.title else sub
                            if cat == "lms" and detected_lms is None:
                                detected_lms = detect_lms_platform(r.text, str(r.url))
                            target_cat = cat if cat in discovered else "announcements"
                            _add(target_cat, title or sub, str(r.url), f"subdomain:{sub}")
                    except httpx.HTTPError:
                        continue

        # Build recommended adapter blueprint
        recommended_adapters = [
            "security_firewall",
            "academic_calendar_ics",
            "universal_gpa",
            "unslop_study_pdf",
        ]
        if discovered["lms"]:
            recommended_adapters.append(f"lms_{detected_lms or 'custom'}")
        if discovered["library"]:
            recommended_adapters.append("library_and_citations")
        if discovered["dining"]:
            recommended_adapters.append("campus_dining")
        if discovered["map_transit"]:
            recommended_adapters.append("campus_map_transit")
        if discovered["announcements"]:
            recommended_adapters.append("announcements_feed")

        return {
            "university_name": university_name or homepage_title or clean_domain,
            "domain": clean_domain,
            "homepage_url": homepage_url,
            "detected_lms": detected_lms or "unknown",
            "discovered_services": {k: v for k, v in discovered.items() if v},
            "recommended_adapters": recommended_adapters,
            "next_step": (
                f'Run `uni-mcp scaffold --name "{university_name or clean_domain}" '
                f"--domain {clean_domain} --out ./{clean_domain.split('.')[0]}-mcp` to generate "
                "a complete, domain-locked MCP server project with these endpoints."
            ),
        }
    finally:
        if owns:
            client.close()
