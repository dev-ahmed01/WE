"""Icon / favicon / Open Graph image generation.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Logic is unchanged byte-for-byte; only location moved.
"""
import base64, io, os

from PIL import Image, ImageDraw

from .assets import OUT, write
from .config import BRAND_RED


def _font(size):
    from PIL import ImageFont
    for f in ("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def make_icons():
    """Placeholder monogram (white 'w' on brand red). Swap favicon.svg / favicon.ico / icons for the real mark."""
    size = 512
    tile = Image.new("RGB", (size, size), BRAND_RED)
    d = ImageDraw.Draw(tile)
    f = _font(400)
    l, t, r, b = d.textbbox((0, 0), "w", font=f)
    d.text(((size - (r - l)) / 2 - l, (size - (b - t)) / 2 - t - 6), "w", font=f, fill="white")
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=112, fill=255)
    rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0)); rounded.paste(tile, (0, 0), mask)
    write("apple-touch-icon.png", _png(tile.resize((180, 180), Image.LANCZOS)))
    write("assets/icons/icon-192.png", _png(tile.resize((192, 192), Image.LANCZOS)))
    write("assets/icons/icon-512.png", _png(tile))
    buf = io.BytesIO(); rounded.resize((48, 48), Image.LANCZOS).save(buf, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    write("favicon.ico", buf.getvalue())
    b64 = base64.b64encode(_png(rounded.resize((128, 128), Image.LANCZOS))).decode()
    write("favicon.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><image href="data:image/png;base64,{b64}" width="128" height="128"/></svg>')


def _png(im):
    b = io.BytesIO(); im.save(b, format="PNG", optimize=True); return b.getvalue()


def make_og():
    im = Image.open(next((OUT / "assets/img").glob("img-2444ee6e.jpg"))).convert("RGB")  # bright private-office photo
    W, H = 1200, 630
    r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    # brand strip with the real wordmark
    logo = next(p for p in (OUT / "assets/img").glob("workspace-by-emlen-*.png") if Image.open(p).size == (640, 85))
    lg = Image.open(logo).convert("RGBA")
    strip = Image.new("RGBA", (W, 150), (255, 255, 255, 235))
    lg = lg.resize((int(lg.width * 0.78), int(lg.height * 0.78)), Image.LANCZOS)
    strip.alpha_composite(lg, (56, (150 - lg.height) // 2))
    base = im.convert("RGBA"); base.alpha_composite(strip, (0, H - 150))
    b = io.BytesIO(); base.convert("RGB").save(b, format="JPEG", quality=84, optimize=True, progressive=True)
    write("assets/img/og-image.jpg", b.getvalue())
