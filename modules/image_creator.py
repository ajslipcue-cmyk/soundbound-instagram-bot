import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

SIZE = (1080, 1080)

# Brand palette
DARK_BG     = (11, 11, 24)
MID_BG      = (20, 20, 42)
ACCENT      = (160, 120, 230)   # lavender-purple
ACCENT_SOFT = (100, 80, 150)
WHITE       = (255, 255, 255)
GREY        = (190, 180, 210)
DIM         = (120, 110, 140)


# ── Font loading ─────────────────────────────────────────────────────────────

_FONT_CACHE: dict = {}

def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates_bold = [
        "assets/fonts/Montserrat-Bold.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    candidates_regular = [
        "assets/fonts/Montserrat-Regular.ttf",
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    candidates = candidates_bold if bold else candidates_regular

    font = None
    for path in candidates:
        if os.path.exists(path):
            try:
                font = ImageFont.truetype(path, size)
                break
            except Exception:
                continue

    if font is None:
        font = ImageFont.load_default()

    _FONT_CACHE[key] = font
    return font


# ── Helpers ──────────────────────────────────────────────────────────────────

def _gradient_bg(width: int, height: int, top: tuple, bottom: tuple) -> Image.Image:
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / height
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    return img


def _draw_accent_bar(draw: ImageDraw.Draw, width: int, height: int, thickness: int = 7) -> None:
    draw.rectangle([(0, 0), (width, thickness)], fill=ACCENT)
    draw.rectangle([(0, height - thickness), (width, height)], fill=ACCENT)


def _centered_multiline(
    draw: ImageDraw.Draw,
    text: str,
    font: ImageFont.FreeTypeFont | ImageFont.ImageFont,
    center_y: int,
    width: int,
    fill: tuple,
    max_chars: int,
    spacing: int = 18,
) -> None:
    wrapped = textwrap.fill(text, width=max_chars)
    draw.multiline_text(
        (width // 2, center_y),
        wrapped,
        font=font,
        fill=fill,
        anchor="mm",
        align="center",
        spacing=spacing,
    )


# ── Slide builders ────────────────────────────────────────────────────────────

def create_hook_slide(hook: str) -> Image.Image:
    img = _gradient_bg(*SIZE, DARK_BG, MID_BG)
    draw = ImageDraw.Draw(img)
    _draw_accent_bar(draw, *SIZE)

    # Account tag
    draw.text((540, 90), "@soundboundsouls", font=_load_font(36), fill=ACCENT, anchor="mm")

    # Hook text (large)
    _centered_multiline(draw, hook, _load_font(74, bold=True), 490, SIZE[0], WHITE, 17, 22)

    # Swipe prompt
    dot_y = SIZE[1] - 60
    for i, active in enumerate([True, False, False, False, False]):
        x = 490 + i * 25
        color = WHITE if active else DIM
        draw.ellipse([(x - 5, dot_y - 5), (x + 5, dot_y + 5)], fill=color)

    draw.text((540, SIZE[1] - 30), "swipe →", font=_load_font(30), fill=DIM, anchor="mm")

    return img


def create_tip_slide(title: str, body: str, slide_num: int, total: int) -> Image.Image:
    img = _gradient_bg(*SIZE, MID_BG, DARK_BG)
    draw = ImageDraw.Draw(img)
    _draw_accent_bar(draw, *SIZE)

    # Slide counter (top-right)
    counter = f"{slide_num} / {total}"
    draw.text((SIZE[0] - 60, 60), counter, font=_load_font(36), fill=DIM, anchor="rm")

    # Accent circle (decorative top-left)
    draw.ellipse([(-40, -40), (120, 120)], fill=ACCENT_SOFT)

    # Title
    _centered_multiline(draw, title.upper(), _load_font(66, bold=True), 400, SIZE[0], WHITE, 20, 16)

    # Divider
    bar_w = 100
    draw.rectangle([(540 - bar_w // 2, 490), (540 + bar_w // 2, 496)], fill=ACCENT)

    # Body
    _centered_multiline(draw, body, _load_font(46), 640, SIZE[0], GREY, 26, 16)

    # Bottom pagination dots
    dot_y = SIZE[1] - 45
    total_slides = total + 2  # hook + tips + cta
    current = slide_num + 1   # hook is slide 0
    for i in range(total_slides):
        x = 540 - (total_slides * 22 // 2) + i * 22
        color = WHITE if i == current else DIM
        r = 6 if i == current else 4
        draw.ellipse([(x - r, dot_y - r), (x + r, dot_y + r)], fill=color)

    return img


def create_cta_slide(cta: str) -> Image.Image:
    img = _gradient_bg(*SIZE, DARK_BG, MID_BG)
    draw = ImageDraw.Draw(img)
    _draw_accent_bar(draw, *SIZE)

    # Large accent circle behind heart
    draw.ellipse([(390, 260), (690, 560)], fill=ACCENT_SOFT)

    # Heart glyph
    draw.text((540, 410), "♡", font=_load_font(160, bold=True), fill=WHITE, anchor="mm")

    # CTA text
    _centered_multiline(draw, cta, _load_font(54, bold=True), 660, SIZE[0], WHITE, 22, 16)

    # Follow line
    draw.text((540, 790), "Follow @soundboundsouls", font=_load_font(40), fill=ACCENT, anchor="mm")
    draw.text((540, 845), "Daily support for your creative journey", font=_load_font(34), fill=GREY, anchor="mm")

    return img


# ── Public API ────────────────────────────────────────────────────────────────

def create_carousel_images(content: dict, output_dir: str) -> list[str]:
    os.makedirs(output_dir, exist_ok=True)
    paths: list[str] = []

    slides = content["slides"]
    total_tips = len(slides)

    # Slide 1 — hook
    p = os.path.join(output_dir, "slide_01.jpg")
    create_hook_slide(content["hook"]).save(p, "JPEG", quality=95)
    paths.append(p)

    # Slides 2-4 — tips
    for i, slide in enumerate(slides):
        p = os.path.join(output_dir, f"slide_0{i + 2}.jpg")
        create_tip_slide(slide["title"], slide["body"], i + 1, total_tips).save(p, "JPEG", quality=95)
        paths.append(p)

    # Last slide — CTA
    p = os.path.join(output_dir, f"slide_0{total_tips + 2}.jpg")
    create_cta_slide(content["cta"]).save(p, "JPEG", quality=95)
    paths.append(p)

    return paths
