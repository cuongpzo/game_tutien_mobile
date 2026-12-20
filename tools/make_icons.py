# -*- coding: utf-8 -*-
"""Sinh logo & icon app "Vấn Đạo Trường Sinh" (Android + iOS).

Chạy:  python Game_Mobile/tools/make_icons.py
Kết quả:
  Game_Mobile/branding/logo_1024.png          (icon đầy đủ, nền đặc — dùng cho iOS / Store)
  Game_Mobile/branding/fg_1024.png            (lớp tiền cảnh trong suốt — Android adaptive)
  Game_Mobile/branding/bg_1024.png            (lớp nền — Android adaptive)
  android/app/src/main/res/mipmap-*/          (ic_launcher, ic_launcher_round, foreground, background)
  ios/VanDao/Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png
Vẽ hoàn toàn bằng code nên chạy lại luôn ra ảnh y hệt.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 2048  # vẽ siêu mẫu rồi thu nhỏ cho mịn
GOLD_HI = (255, 236, 170)
GOLD = (243, 206, 108)
GOLD_DK = (176, 120, 38)


def find_font():
    cands = [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc"]
    for c in cands:
        if os.path.exists(c):
            return c
    sys.exit("Không tìm thấy font CJK (msyhbd.ttc) để vẽ chữ 道")


def radial(size, inner, outer, cx=0.5, cy=0.45, r=0.75):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            d = math.hypot(x / size - cx, y / size - cy) / r
            t = min(1.0, d)
            t = t * t * (3 - 2 * t)
            px[x, y] = tuple(int(inner[i] + (outer[i] - inner[i]) * t) for i in range(3))
    return img


def make_background(size):
    small = 256
    bg = radial(small, (52, 34, 92), (8, 6, 16)).resize((size, size), Image.BICUBIC)
    d = ImageDraw.Draw(bg, "RGBA")
    rnd = random.Random(20261220)
    for _ in range(140):  # sao lấp lánh
        x, y = rnd.random() * size, rnd.random() * size * 0.8
        r = rnd.choice([1, 1, 2, 2, 3]) * size / 1024
        a = rnd.randint(70, 200)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 200, a))
    # mây phía dưới
    cloud = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    for i, (cx, cy, rr) in enumerate([(0.18, 0.92, 0.22), (0.42, 0.97, 0.25), (0.7, 0.93, 0.24),
                                      (0.92, 0.98, 0.2), (0.05, 1.0, 0.18)]):
        cd.ellipse(((cx - rr) * size, (cy - rr * 0.55) * size, (cx + rr) * size, (cy + rr * 0.55) * size),
                   fill=(120, 96, 170, 120))
    cloud = cloud.filter(ImageFilter.GaussianBlur(size / 90))
    bg = Image.alpha_composite(bg.convert("RGBA"), cloud)
    return bg


def gold_fill(mask):
    """Tô vàng chuyển sắc dọc theo mask (L)."""
    w, h = mask.size
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / (h - 1)
        if t < 0.5:
            k = t / 0.5
            c = tuple(int(GOLD_HI[i] + (GOLD[i] - GOLD_HI[i]) * k) for i in range(3))
        else:
            k = (t - 0.5) / 0.5
            c = tuple(int(GOLD[i] + (GOLD_DK[i] - GOLD[i]) * k) for i in range(3))
        grad.putpixel((0, y), c)
    grad = grad.resize((w, h))
    out = grad.convert("RGBA")
    out.putalpha(mask)
    return out


def glow(mask, radius, color, strength=1.0):
    g = mask.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        g = g.point(lambda v: min(255, int(v * strength)))
    layer = Image.new("RGBA", mask.size, color + (0,))
    layer.putalpha(g)
    return layer


def make_foreground(size, scale=1.0):
    """Vòng hào quang + kiếm + chữ 道, nằm trong vùng an toàn (scale<1 cho Android adaptive)."""
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    c = size / 2
    R = size * 0.40 * scale
    # vòng hào quang đôi
    ring = Image.new("L", (size, size), 0)
    rd = ImageDraw.Draw(ring)
    w1 = size * 0.022 * scale
    rd.ellipse((c - R, c - R, c + R, c + R), outline=255, width=int(w1))
    R2 = R * 0.88
    rd.ellipse((c - R2, c - R2, c + R2, c + R2), outline=180, width=int(w1 * 0.4))
    # 8 tia bát quái quanh vòng
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        r1, r2 = R * 1.04, R * 1.13
        x1, y1 = c + r1 * math.cos(a), c + r1 * math.sin(a)
        x2, y2 = c + r2 * math.cos(a), c + r2 * math.sin(a)
        rd.line((x1, y1, x2, y2), fill=255, width=int(w1 * 0.9))
    # kiếm dựng đứng sau chữ
    sword = Image.new("L", (size, size), 0)
    sd = ImageDraw.Draw(sword)
    bw = size * 0.032 * scale
    top = c - R * 1.18
    bot = c + R * 0.95
    sd.polygon([(c, top), (c + bw, top + bw * 3), (c + bw, bot - R * 0.32),
                (c - bw, bot - R * 0.32), (c - bw, top + bw * 3)], fill=255)
    gy = bot - R * 0.32
    sd.rounded_rectangle((c - R * 0.36, gy, c + R * 0.36, gy + bw * 1.5), radius=int(bw * 0.7), fill=255)
    sd.rectangle((c - bw * 0.7, gy + bw * 1.5, c + bw * 0.7, bot), fill=255)
    sd.ellipse((c - bw * 1.3, bot - bw * 0.6, c + bw * 1.3, bot + bw * 2.0), fill=255)

    # chữ 道
    font = ImageFont.truetype(find_font(), int(size * 0.47 * scale))
    txt = Image.new("L", (size, size), 0)
    td = ImageDraw.Draw(txt)
    bbox = td.textbbox((0, 0), "道", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    td.text((c - tw / 2 - bbox[0], c - th / 2 - bbox[1] + size * 0.01 * scale), "道", font=font, fill=255)
    # viền tối cho chữ tách khỏi kiếm
    txt_outline = txt.filter(ImageFilter.MaxFilter(int(size * 0.018 * scale) | 1))

    all_mask = ImageChops.lighter(ImageChops.lighter(ring, sword), txt_outline)
    fg = Image.alpha_composite(fg, glow(all_mask, size / 40, (255, 190, 80), 1.6))
    fg = Image.alpha_composite(fg, glow(all_mask, size / 120, (255, 225, 150), 1.2))
    fg = Image.alpha_composite(fg, gold_fill(ring))
    fg = Image.alpha_composite(fg, gold_fill(sword))
    dark = Image.new("RGBA", (size, size), (28, 16, 40, 0))
    dark.putalpha(txt_outline)
    fg = Image.alpha_composite(fg, dark)
    fg = Image.alpha_composite(fg, gold_fill(txt))
    return fg


def rounded_mask(size, radius_ratio):
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=int(size * radius_ratio), fill=255)
    return m


def save(img, path, px):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.resize((px, px), Image.LANCZOS).save(path, optimize=True)


def main():
    brand = os.path.join(ROOT, "branding")
    bg = make_background(S)
    fg_full = make_foreground(S, 1.0)
    full = Image.alpha_composite(bg, fg_full)
    full_rgb = full.convert("RGB")  # iOS yêu cầu icon không có kênh alpha
    save(full_rgb, os.path.join(brand, "logo_1024.png"), 1024)
    save(full_rgb, os.path.join(brand, "logo_512.png"), 512)

    # Android adaptive: tiền cảnh nằm trong vùng an toàn 66/108
    fg_adapt = make_foreground(S, 0.70)
    save(fg_adapt, os.path.join(brand, "fg_1024.png"), 1024)
    save(bg.convert("RGB"), os.path.join(brand, "bg_1024.png"), 1024)

    res = os.path.join(ROOT, "android", "app", "src", "main", "res")
    dens = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
    legacy = Image.composite(full, Image.new("RGBA", (S, S), (0, 0, 0, 0)), rounded_mask(S, 0.2))
    circle = Image.new("L", (S, S), 0)
    ImageDraw.Draw(circle).ellipse((0, 0, S - 1, S - 1), fill=255)
    round_ic = Image.composite(full, Image.new("RGBA", (S, S), (0, 0, 0, 0)), circle)
    for name, k in dens.items():
        d = os.path.join(res, "mipmap-" + name)
        save(legacy, os.path.join(d, "ic_launcher.png"), int(48 * k))
        save(round_ic, os.path.join(d, "ic_launcher_round.png"), int(48 * k))
        save(fg_adapt, os.path.join(d, "ic_launcher_foreground.png"), int(108 * k))
        save(bg.convert("RGB"), os.path.join(d, "ic_launcher_background.png"), int(108 * k))
        save(fg_adapt, os.path.join(res, "drawable-" + name, "splash_logo.png"), int(160 * k))

    ios = os.path.join(ROOT, "ios", "VanDao", "Assets.xcassets", "AppIcon.appiconset", "AppIcon-1024.png")
    save(full_rgb, ios, 1024)
    ios_logo = os.path.join(ROOT, "ios", "VanDao", "Assets.xcassets", "LaunchLogo.imageset", "LaunchLogo.png")
    save(fg_full, ios_logo, 600)
    print("OK — đã sinh icon vào", brand)


if __name__ == "__main__":
    main()
