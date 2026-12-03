from pathlib import Path

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]
src = Image.open(root / "assets/images/logo-circle.png").convert("RGBA")
a = np.array(src)
rgb = a[:, :, :3].astype(np.float32)
lum = rgb.mean(axis=2)

alpha = np.clip((lum - 80) / (220 - 80) * 255, 0, 255).astype(np.uint8)
alpha = np.where(a[:, :, 3] < 200, 0, alpha)
alpha = np.where(lum > 100, alpha, 0)

out = np.zeros_like(a)
out[:, :, 0] = 255
out[:, :, 1] = 255
out[:, :, 2] = 255
out[:, :, 3] = alpha
mark = Image.fromarray(out, "RGBA")

ys, xs = np.where(alpha > 10)
pad = 8
x0, y0 = max(0, xs.min() - pad), max(0, ys.min() - pad)
x1, y1 = min(mark.width - 1, xs.max() + pad), min(mark.height - 1, ys.max() + pad)
cropped = mark.crop((x0, y0, x1 + 1, y1 + 1))
print("cropped", cropped.size)


def place_on_canvas(img: Image.Image, size: int, fill_ratio: float = 0.66) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    target = int(size * fill_ratio)
    w, h = img.size
    scale = target / max(w, h)
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(resized, ((size - nw) // 2, (size - nh) // 2), resized)
    return canvas


fg = place_on_canvas(cropped, 1080, 0.72)
fg_path = root / "android/app/src/main/res/drawable/ic_launcher_foreground.png"
fg.save(fg_path, "PNG")
print("wrote", fg_path)

splash = place_on_canvas(cropped, 512, 0.78)
splash_path = root / "android/app/src/main/res/drawable/splash_logo.png"
splash.save(splash_path, "PNG")
print("wrote", splash_path)

light = place_on_canvas(cropped, 512, 0.92)
light.save(root / "assets/images/logo-mark-light.png", "PNG")
light.save(root / "assets/images/logo-mark.png", "PNG")
print("refreshed logo-mark assets")

sizes = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
for dens, sz in sizes.items():
    icon = src.resize((sz, sz), Image.Resampling.LANCZOS)
    bg = Image.new("RGBA", (sz, sz), (12, 64, 62, 255))
    bg.paste(icon, (0, 0), icon)
    flat = Image.new("RGB", (sz, sz), (12, 64, 62))
    flat.paste(bg, mask=bg.split()[-1])
    d = root / f"android/app/src/main/res/mipmap-{dens}"
    flat.save(d / "ic_launcher.png", "PNG")
    flat.save(d / "ic_launcher_round.png", "PNG")
    print("mipmap", dens, sz)

app_rgba = Image.new("RGBA", (1024, 1024), (12, 64, 62, 255))
circ = src.resize((1024, 1024), Image.Resampling.LANCZOS)
app_rgba.paste(circ, (0, 0), circ)
app_rgba.convert("RGB").save(root / "assets/images/app_icon.png", "PNG")
print("app_icon refreshed")
