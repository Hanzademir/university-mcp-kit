"""Generate a 1280x720 Turkish developer Reddit promo video (docs/reddit_demo.mp4)
showcasing university-mcp-kit and linking to metu-mcp as a live reference implementation.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
FPS = 30
W, H = 1280, 720

# Quiet graphite ramp + cobalt (kit) & METU crimson (reference showcase)
BG = (16, 18, 22)
WINDOW_BG = (24, 27, 33)
SURFACE = (32, 36, 44)
BORDER = (48, 54, 66)
TEXT_PRI = (238, 241, 246)
TEXT_SEC = (164, 173, 188)
TEXT_MUTED = (108, 117, 132)
BLUE = (59, 130, 246)
CRIMSON = (196, 43, 51)
GREEN = (52, 168, 108)
GREEN_SOFT = (24, 54, 38)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for p in (
        Path(r"C:\Windows\Fonts") / name,
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ):
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


F_HERO = _font("segoeuib.ttf", 52)
F_SUB = _font("segoeui.ttf", 23)
F_TITLE = _font("segoeuib.ttf", 20)
F_BODY = _font("segoeui.ttf", 19)
F_BODY_B = _font("segoeuib.ttf", 19)
F_SMALL = _font("segoeui.ttf", 15)
F_MONO = _font("consola.ttf", 16)
F_MONO_B = _font("consolab.ttf", 18)


def _blend(
    c1: tuple[int, int, int], c2: tuple[int, int, int], alpha: float
) -> tuple[int, int, int]:
    a = max(0.0, min(1.0, alpha))
    return (
        int(c1[0] * (1 - a) + c2[0] * a),
        int(c1[1] * (1 - a) + c2[1] * a),
        int(c1[2] * (1 - a) + c2[2] * a),
    )


def _ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def draw_chrome(draw: ImageDraw.ImageDraw, app_name: str, tab: str, right_badge: str) -> None:
    draw.rounded_rectangle(
        [64, 44, W - 64, H - 44], radius=14, fill=WINDOW_BG, outline=BORDER, width=1
    )
    draw.line([64, 96, W - 64, 96], fill=BORDER, width=1)
    for x in (92, 112, 132):
        draw.ellipse([x - 5, 65, x + 5, 75], fill=(66, 72, 84))
    draw.text((160, 58), app_name, font=F_BODY_B, fill=TEXT_PRI)
    bx = 160 + int(draw.textlength(app_name, font=F_BODY_B)) + 16
    draw.text((bx, 60), f"/  {tab}", font=F_SMALL, fill=TEXT_MUTED)

    rw = int(draw.textlength(right_badge, font=F_SMALL))
    draw.ellipse([W - 88 - rw - 16, 66, W - 88 - rw - 8, 74], fill=GREEN)
    draw.text((W - 88 - rw, 60), right_badge, font=F_SMALL, fill=TEXT_SEC)


def render_intro(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    a = _ease(t / 0.65)
    a2 = _ease((t - 0.45) / 0.65)
    a3 = _ease((t - 1.0) / 0.65)

    draw.rounded_rectangle([116, 186, 116 + int(72 * a), 192], radius=3, fill=BLUE)
    draw.text((116, 214), "university-mcp-kit", font=F_HERO, fill=_blend(BG, TEXT_PRI, a))
    draw.text(
        (116, 290),
        "Herhangi bir üniversite için dakikalar içinde yerel MCP sunucusu üret.",
        font=F_SUB,
        fill=_blend(BG, TEXT_SEC, a2),
    )

    pills = [
        "Otomatik Servis Keşfi",
        "Alan Adı Kilidi",
        "SIS Güvenlik Duvarı",
        "FastMCP + Python",
        "MIT",
    ]
    px = 116
    for pill in pills:
        bbox = draw.textbbox((0, 0), pill, font=F_SMALL)
        pw = bbox[2] - bbox[0] + 28
        draw.rounded_rectangle(
            [px, 366, px + pw, 400],
            radius=8,
            fill=_blend(BG, SURFACE, a3),
            outline=_blend(BG, BORDER, a3),
            width=1,
        )
        draw.text((px + 14, 374), pill, font=F_SMALL, fill=_blend(BG, TEXT_PRI, a3))
        px += pw + 12

    draw.text(
        (116, 446),
        "İTÜ  •  Harvard  •  ODTÜ  •  Boğaziçi  •  Bilkent  •  Stanford  •  ve kendi üniversiten",
        font=F_SMALL,
        fill=_blend(BG, TEXT_MUTED, a3),
    )
    return img


def render_scene(
    t: float,
    app_name: str,
    tab: str,
    right_badge: str,
    accent: tuple[int, int, int],
    prompt_label: str,
    prompt: str,
    tools: list[str],
    card_title: str,
    rows: list[tuple[str, str]],
) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_chrome(draw, app_name, tab, right_badge)

    typed = prompt[: max(1, int(len(prompt) * min(1.0, t / 1.25)))]
    draw.rounded_rectangle(
        [104, 122, W - 104, 184], radius=10, fill=SURFACE, outline=BORDER, width=1
    )
    draw.text((126, 132), prompt_label, font=_font("segoeuib.ttf", 12), fill=TEXT_MUTED)
    draw.text((126, 152), typed, font=F_BODY, fill=TEXT_PRI)

    if t >= 1.35:
        ta = _ease((t - 1.35) / 0.4)
        tx = 104
        for tool in tools:
            label = f"{tool}"
            bbox = draw.textbbox((0, 0), label, font=F_MONO)
            tw = bbox[2] - bbox[0] + 34
            draw.rounded_rectangle(
                [tx, 204, tx + tw, 238],
                radius=6,
                fill=_blend(WINDOW_BG, GREEN_SOFT, ta),
                outline=_blend(WINDOW_BG, GREEN, ta * 0.6),
                width=1,
            )
            draw.ellipse([tx + 12, 217, tx + 20, 225], fill=_blend(WINDOW_BG, GREEN, ta))
            draw.text((tx + 28, 212), label, font=F_MONO, fill=_blend(WINDOW_BG, TEXT_PRI, ta))
            tx += tw + 12

    if t >= 2.0:
        ra = _ease((t - 2.0) / 0.45)
        y0 = 262 + int((1.0 - ra) * 14)
        draw.rounded_rectangle(
            [104, y0, W - 104, H - 76],
            radius=10,
            fill=_blend(WINDOW_BG, SURFACE, ra),
            outline=_blend(WINDOW_BG, BORDER, ra),
            width=1,
        )
        draw.rounded_rectangle([104, y0, 110, H - 76], radius=3, fill=_blend(WINDOW_BG, accent, ra))
        draw.text((132, y0 + 18), card_title, font=F_TITLE, fill=_blend(WINDOW_BG, TEXT_PRI, ra))
        draw.line([132, y0 + 52, W - 132, y0 + 52], fill=_blend(WINDOW_BG, BORDER, ra), width=1)

        ly = y0 + 68
        for idx, (k, v) in enumerate(rows):
            la = _ease((t - (2.2 + idx * 0.22)) / 0.35)
            if la <= 0:
                continue
            draw.text((132, ly), k, font=F_BODY_B, fill=_blend(SURFACE, TEXT_PRI, la))
            draw.text((345, ly), v, font=F_BODY, fill=_blend(SURFACE, TEXT_SEC, la))
            ly += 42
    return img


def render_outro(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    a = _ease(t / 0.6)
    a2 = _ease((t - 0.45) / 0.6)

    draw.rounded_rectangle([116, 184, 188, 190], radius=3, fill=BLUE)
    draw.text((116, 210), "Kendi üniversiten için dene", font=F_HERO, fill=_blend(BG, TEXT_PRI, a))

    draw.rounded_rectangle([116, 304, 1120, 456], radius=10, fill=SURFACE, outline=BORDER, width=1)
    cmds = [
        '$ uv run uni-mcp discover itu.edu.tr --name "ITU"',
        '$ uv run uni-mcp scaffold --name "ITU" --domain itu.edu.tr --scale tr_4 --out ./itu-mcp',
        "# Örnek canlı çıktı (ODTÜ Ankara + Kıbrıs): github.com/Hanzademir/mcp-metu",
    ]
    cy = 330
    for c in cmds:
        col = TEXT_SEC if c.startswith("#") else TEXT_PRI
        draw.text((142, cy), c, font=F_MONO_B, fill=_blend(BG, col, a2))
        cy += 38

    draw.text(
        (116, 488),
        "github.com/Hanzademir/university-mcp-kit   •   github.com/Hanzademir/mcp-metu",
        font=F_SUB,
        fill=_blend(BG, TEXT_SEC, a2),
    )
    return img


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    mp4_path = DOCS_DIR / "reddit_demo.mp4"

    scenes = [
        ("intro", 3.2, None),
        (
            "scene",
            4.8,
            (
                "university-mcp-kit",
                "1. Canlı Servis Keşfi",
                "Salt-Okunur Tarama",
                BLUE,
                "CLI / MCP",
                "uv run uni-mcp discover itu.edu.tr && uv run uni-mcp discover harvard.edu",
                ["tool: discover_university()"],
                "Üniversite Servisleri Otomatik Bulundu",
                [
                    (
                        "itu.edu.tr",
                        "LMS (Ninova)  •  Kütüphane  •  Yemekhane  •  Ulaşım  •  Duyuru",
                    ),
                    ("harvard.edu", "Kütüphane (HOLLIS)  •  Harita  •  Sağlık  •  Haberler"),
                    ("LMS Tespiti", "Moodle, Canvas, Blackboard, Sakai, Ninova otomatik algılanır"),
                    ("Kibar Tarama", "Yerleşik RateLimiter — CAPTCHA atlatma kesinlikle yok"),
                ],
            ),
        ),
        (
            "scene",
            4.8,
            (
                "university-mcp-kit",
                "2. Otomatik Proje & Güvenlik Duvarı",
                "Hard-Coded Firewall",
                BLUE,
                "SCAFFOLD",
                "uv run uni-mcp scaffold --domain harvard.edu --out ./harvard-mcp",
                ["tool: scaffold_university()", "SKILL.md"],
                "Üniversiteye Özel Güvenli MCP Sunucusu Üretildi",
                [
                    ("Alan Adı Kilidi", "Şifre/token sadece *.hedef-uni.edu HTTPS adresine gider"),
                    (
                        "SIS Güvenlik Duvarı",
                        "Kayıt silme, dondurma, ders bırakma kodda KALICI ENGELLİ",
                    ),
                    ("OS Keyring", "Şifre düz metin yazılmaz; AI modeli şifreyi asla görmez"),
                    ("Hazır Modüller", "Evrensel GPA (US/TR), RateLimiter ve AI Agent SKILL.md"),
                ],
            ),
        ),
        (
            "scene",
            5.2,
            (
                "metu-mcp (v0.8.0)",
                "3. Bu Kitle Yaptığım Canlı Örnek: ODTÜ",
                "Ankara & Kıbrıs (NCC)",
                CRIMSON,
                "CANLI ÖRNEK",
                "Bu mimariyle ODTÜ Ankara + Kıbrıs için metu-mcp'yi geliştirdim:",
                ["sais_get_transcript()", "plan_conflict_free_schedule()", "get_transport_info()"],
                "metu-mcp — 77 Testli Tam Kapsamlı Kampüs Sunucusu",
                [
                    (
                        "ODTÜClass & Mail",
                        "Dersler, PDF okuma, ödev/not takibi, onaylı mail gönderme",
                    ),
                    ("SAIS + Güvenlik", "Transkript + PDF (61), şubeler (64), çakışmasız program"),
                    ("Kampüs Yaşamı", "Canlı GPS Ring, Mediko hekimleri, yemekhane, NCC Intranet"),
                    ("Akademik", "8 dönemlik müfredat, önkoşul ağacı, OpenMETU + BibTeX"),
                ],
            ),
        ),
        ("outro", 3.6, None),
    ]

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "19",
        "-movflags",
        "+faststart",
        str(mp4_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None
    try:
        for kind, dur, payload in scenes:
            for f in range(int(dur * FPS)):
                t = f / FPS
                if kind == "intro":
                    frame = render_intro(t)
                elif kind == "outro":
                    frame = render_outro(t)
                else:
                    frame = render_scene(t, *payload)
                proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg MP4 encoding failed")

    print(f"Created {mp4_path} ({mp4_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
