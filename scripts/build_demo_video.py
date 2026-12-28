"""Generate a crisp 1280x720 promo video (docs/demo.mp4) and GIF (docs/demo.gif) for university-mcp-kit."""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
FPS = 30
W, H = 1280, 720

# Quiet graphite ramp + clean cobalt academic accent (unslop palette)
BG = (16, 18, 22)
WINDOW_BG = (24, 27, 33)
SURFACE = (32, 36, 44)
BORDER = (48, 54, 66)
TEXT_PRI = (238, 241, 246)
TEXT_SEC = (160, 169, 184)
TEXT_MUTED = (108, 117, 132)
ACCENT = (59, 130, 246)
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


F_HERO = _font("segoeuib.ttf", 54)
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


def _ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def draw_chrome(draw: ImageDraw.ImageDraw, tab: str) -> None:
    draw.rounded_rectangle(
        [64, 44, W - 64, H - 44], radius=14, fill=WINDOW_BG, outline=BORDER, width=1
    )
    draw.line([64, 96, W - 64, 96], fill=BORDER, width=1)
    for x in (92, 112, 132):
        draw.ellipse([x - 5, 65, x + 5, 75], fill=(66, 72, 84))
    draw.text((160, 58), "university-mcp-kit", font=F_BODY_B, fill=TEXT_PRI)
    draw.text((346, 60), f"/  {tab}", font=F_SMALL, fill=TEXT_MUTED)
    draw.ellipse([W - 280, 66, W - 272, 74], fill=GREEN)
    draw.text((W - 264, 60), "Read-Only SIS Firewall", font=F_SMALL, fill=TEXT_SEC)


def render_intro(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    a = _ease_out(min(1.0, t / 0.7))
    a2 = _ease_out(max(0.0, (t - 0.5) / 0.7))
    a3 = _ease_out(max(0.0, (t - 1.1) / 0.7))

    draw.rounded_rectangle([120, 196, 120 + int(68 * a), 202], radius=3, fill=ACCENT)
    draw.text((120, 224), "university-mcp-kit", font=F_HERO, fill=_blend(BG, TEXT_PRI, a))
    draw.text(
        (120, 302),
        "Build a local, secure MCP server for ANY university in minutes.",
        font=F_SUB,
        fill=_blend(BG, TEXT_SEC, a2),
    )

    pills = [
        "Auto-Discovery",
        "Domain Lock",
        "SIS Security Firewall",
        "Cursor / Claude / Antigravity",
        "MIT",
    ]
    px = 120
    for pill in pills:
        bbox = draw.textbbox((0, 0), pill, font=F_SMALL)
        pw = bbox[2] - bbox[0] + 28
        draw.rounded_rectangle(
            [px, 376, px + pw, 410],
            radius=8,
            fill=_blend(BG, SURFACE, a3),
            outline=_blend(BG, BORDER, a3),
            width=1,
        )
        draw.text((px + 14, 384), pill, font=F_SMALL, fill=_blend(BG, TEXT_PRI, a3))
        px += pw + 12

    draw.text(
        (120, 456),
        "Harvard  •  ITU  •  METU  •  Stanford  •  Any university domain worldwide",
        font=F_SMALL,
        fill=_blend(BG, TEXT_MUTED, a3),
    )
    return img


def render_scene(
    t: float,
    tab: str,
    prompt: str,
    tools: list[str],
    card_title: str,
    rows: list[tuple[str, str]],
) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_chrome(draw, tab)

    typed = prompt[: max(1, int(len(prompt) * min(1.0, t / 1.3)))]
    draw.rounded_rectangle(
        [104, 124, W - 104, 186], radius=10, fill=SURFACE, outline=BORDER, width=1
    )
    draw.text((126, 134), "PROMPT", font=_font("segoeuib.ttf", 12), fill=TEXT_MUTED)
    draw.text((126, 154), typed, font=F_BODY, fill=TEXT_PRI)

    if t >= 1.4:
        ta = _ease_out((t - 1.4) / 0.45)
        tx = 104
        for tool in tools:
            label = f"tool: {tool}()"
            bbox = draw.textbbox((0, 0), label, font=F_MONO)
            tw = bbox[2] - bbox[0] + 36
            draw.rounded_rectangle(
                [tx, 206, tx + tw, 240],
                radius=6,
                fill=_blend(WINDOW_BG, GREEN_SOFT, ta),
                outline=_blend(WINDOW_BG, GREEN, ta * 0.6),
                width=1,
            )
            draw.ellipse([tx + 12, 219, tx + 20, 227], fill=_blend(WINDOW_BG, GREEN, ta))
            draw.text((tx + 28, 214), label, font=F_MONO, fill=_blend(WINDOW_BG, TEXT_PRI, ta))
            tx += tw + 12

    if t >= 2.1:
        ra = _ease_out((t - 2.1) / 0.5)
        y0 = 264 + int((1.0 - ra) * 14)
        draw.rounded_rectangle(
            [104, y0, W - 104, H - 76],
            radius=10,
            fill=_blend(WINDOW_BG, SURFACE, ra),
            outline=_blend(WINDOW_BG, BORDER, ra),
            width=1,
        )
        draw.rounded_rectangle([104, y0, 110, H - 76], radius=3, fill=_blend(WINDOW_BG, ACCENT, ra))
        draw.text((132, y0 + 18), card_title, font=F_TITLE, fill=_blend(WINDOW_BG, TEXT_PRI, ra))
        draw.line([132, y0 + 52, W - 132, y0 + 52], fill=_blend(WINDOW_BG, BORDER, ra), width=1)

        ly = y0 + 68
        for idx, (k, v) in enumerate(rows):
            la = _ease_out(max(0.0, (t - (2.3 + idx * 0.22)) / 0.35))
            if la <= 0:
                continue
            draw.text((132, ly), k, font=F_BODY_B, fill=_blend(SURFACE, TEXT_PRI, la))
            draw.text((345, ly), v, font=F_BODY, fill=_blend(SURFACE, TEXT_SEC, la))
            ly += 42
    return img


def render_outro(t: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    a = _ease_out(min(1.0, t / 0.6))
    a2 = _ease_out(max(0.0, (t - 0.5) / 0.6))

    draw.rounded_rectangle([120, 196, 188, 202], radius=3, fill=ACCENT)
    draw.text(
        (120, 224), "2 commands for any university", font=F_HERO, fill=_blend(BG, TEXT_PRI, a)
    )

    draw.rounded_rectangle([120, 318, 1080, 466], radius=10, fill=SURFACE, outline=BORDER, width=1)
    cmds = [
        '$ uv run uni-mcp discover harvard.edu --name "Harvard University"',
        '$ uv run uni-mcp scaffold --name "Harvard University" --domain harvard.edu --out ./harvard-mcp',
        "$ cd harvard-mcp && uv sync && uv run harvard-mcp serve",
    ]
    cy = 342
    for c in cmds:
        draw.text((146, cy), c, font=F_MONO_B, fill=_blend(BG, TEXT_PRI, a2))
        cy += 38

    draw.text(
        (120, 496),
        "github.com/Hanzademir/university-mcp-kit  •  Powered by metu-mcp architecture",
        font=F_SUB,
        fill=_blend(BG, TEXT_SEC, a2),
    )
    return img


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    mp4_path = DOCS_DIR / "demo.mp4"
    gif_path = DOCS_DIR / "demo.gif"

    scenes = [
        ("intro", 3.2, None),
        (
            "scene",
            5.0,
            (
                "Live Auto-Discovery",
                "Discover public services for Harvard University and ITU automatically.",
                ["discover_university"],
                "Live University Endpoints Discovered",
                [
                    ("harvard.edu", "Library (HOLLIS)  •  Campus Map  •  News  •  Health"),
                    ("itu.edu.tr", "LMS (Ninova)  •  Library  •  Dining  •  Transit  •  News"),
                    ("LMS Detection", "Auto-detects Moodle, Canvas, Blackboard, Sakai, Ninova"),
                    ("Zero CAPTCHA", "100% polite read-only HTTPS probing with rate limiting"),
                ],
            ),
        ),
        (
            "scene",
            5.0,
            (
                "Instant Scaffold + Security",
                "Generate a standalone harvard-mcp project with SIS firewall and GPA tools.",
                ["scaffold_university", "calculate_gpa"],
                "Tailored harvard-mcp Project Generated",
                [
                    ("Domain Lock", "HTTPS credentials strictly locked to *.harvard.edu"),
                    ("SIS Firewall", "Freeze, cancel, drop, withdraw PERMANENTLY BLOCKED"),
                    ("Built-in Tools", "University config, safe page reader, US/TR 4.00 GPA"),
                    ("AI Agent Skill", "Includes SKILL.md to add custom parsers in minutes"),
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
        "20",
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

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(mp4_path),
            "-vf",
            "fps=12,scale=960:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse=dither=bayer",
            str(gif_path),
        ],
        check=True,
        stderr=subprocess.DEVNULL,
    )
    print(f"Created {mp4_path} ({mp4_path.stat().st_size} bytes)")
    print(f"Created {gif_path} ({gif_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
