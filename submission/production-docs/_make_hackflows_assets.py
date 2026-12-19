#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 HackFlows-2026 平台上传用 16:9 封面与整理实拍图（全部≤5 MiB）。"""
from __future__ import annotations
from pathlib import Path
import random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "submission" / "hackflows-2026-upload"
FONTS = Path(r"C:\Windows\Fonts")
W, H = 1920, 1080


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def lerp(a, b, t):
    return int(a + (b - a) * t)


def make_cover():
    OUT.mkdir(parents=True, exist_ok=True)
    # Deep sea gradient with soft cyan / gold glows
    base = Image.new("RGB", (W, H), "#061724")
    px = base.load()
    for y in range(H):
        ty = y / (H - 1)
        for x in range(W):
            tx = x / (W - 1)
            r = lerp(7, 17, ty) + int(12 * max(0, 1 - ((tx - .23) ** 2 + (ty - .12) ** 2) / .33))
            g = lerp(35, 55, ty) + int(19 * max(0, 1 - ((tx - .23) ** 2 + (ty - .12) ** 2) / .33))
            b = lerp(54, 76, ty) + int(15 * max(0, 1 - ((tx - .23) ** 2 + (ty - .12) ** 2) / .33))
            # teal glow right
            d2 = ((tx - .78) ** 2 / .23 + (ty - .25) ** 2 / .38)
            if d2 < 1:
                r += int(12 * (1 - d2)); g += int(34 * (1 - d2)); b += int(38 * (1 - d2))
            # subtle warm lower-left
            d3 = ((tx - .10) ** 2 / .22 + (ty - .92) ** 2 / .2)
            if d3 < 1:
                r += int(20 * (1 - d3)); g += int(12 * (1 - d3)); b += int(2 * (1 - d3))
            px[x, y] = (min(255, r), min(255, g), min(255, b))
    img = base.convert("RGBA")
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(overlay)
    random.seed(20261219)
    for _ in range(120):
        x = random.randint(40, W - 40); y = random.randint(30, H - 30); r = random.choice([1, 1, 1, 2, 2]); a = random.randint(28, 105)
        col = random.choice([(255, 236, 190, a), (150, 231, 228, a)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    # Large round marine seal on right
    cx, cy = 1480, 465
    for rad, alpha, width in [(314, 70, 2), (284, 45, 1), (226, 70, 2), (184, 34, 1)]:
        d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=(242, 204, 125, alpha), width=width)
    d.ellipse((cx - 198, cy - 198, cx + 198, cy + 198), fill=(8, 37, 52, 126), outline=(242, 204, 125, 92), width=2)
    d.arc((cx - 304, cy - 304, cx + 304, cy + 304), -68, 48, fill=(255, 227, 164, 205), width=5)
    # Sail mark (gold left sail, teal right sail) inside seal
    mast_x = cx + 2
    d.line((mast_x, cy - 130, mast_x, cy + 78), fill=(255, 220, 150, 235), width=6)
    d.polygon([(mast_x - 11, cy - 104), (mast_x - 122, cy + 65), (mast_x - 11, cy + 65)], fill=(242, 200, 121, 228))
    d.polygon([(mast_x + 12, cy - 78), (mast_x + 121, cy + 64), (mast_x + 12, cy + 64)], fill=(127, 227, 224, 197))
    # wave strokes below sails / seal
    d.arc((cx - 162, cy + 78, cx - 22, cy + 144), 12, 168, fill=(157, 238, 228, 220), width=5)
    d.arc((cx - 84, cy + 92, cx + 62, cy + 158), 12, 168, fill=(157, 238, 228, 190), width=5)
    d.arc((cx + 2, cy + 92, cx + 148, cy + 158), 12, 168, fill=(242, 200, 121, 165), width=4)
    d.arc((cx - 52, cy + 130, cx + 112, cy + 190), 12, 168, fill=(242, 200, 121, 130), width=3)
    # small gold stars
    for (sx, sy, ss) in [(cx - 215, cy - 205, 10), (cx + 231, cy + 196, 8), (cx - 162, cy + 214, 6)]:
        d.polygon([(sx, sy - ss), (sx + ss * .28, sy - ss * .28), (sx + ss, sy), (sx + ss * .28, sy + ss * .28), (sx, sy + ss), (sx - ss * .28, sy + ss * .28), (sx - ss, sy), (sx - ss * .28, sy - ss * .28)], fill=(255, 225, 157, 230))
    # tiny sail silhouettes (fleet) along lower horizon
    for k, (fx, fy, sc) in enumerate([(1090, 900, 0.62), (1240, 854, .45), (1710, 905, .62), (1570, 852, .40)]):
        col = (242, 200, 121, 105) if k % 2 == 0 else (127, 227, 224, 98)
        d.line((fx, fy - 45 * sc, fx, fy + 13 * sc), fill=col, width=max(1, int(3 * sc)))
        d.polygon([(fx - 3 * sc, fy - 40 * sc), (fx - 46 * sc, fy + 8 * sc), (fx - 3 * sc, fy + 8 * sc)], fill=col)
        d.polygon([(fx + 4 * sc, fy - 30 * sc), (fx + 42 * sc, fy + 8 * sc), (fx + 4 * sc, fy + 8 * sc)], fill=col)
    # top rule & dots
    d.line((106, 255, 750, 255), fill=(255, 226, 169, 90), width=2)
    d.line((102, 960, 1050, 960), fill=(255, 226, 169, 70), width=2)
    img = Image.alpha_composite(img, overlay)
    d2 = ImageDraw.Draw(img)
    # typography
    gold = (242, 200, 121, 255); cream = (248, 240, 220, 255); sage = (164, 212, 208, 255)
    f_kicker = font("msyhbd.ttc", 29); f_small = font("msyh.ttc", 26); f_title = font("STZHONGS.TTF", 198); f_sub = font("msyhbd.ttc", 43); f_theme = font("STZHONGS.TTF", 47); f_foot = font("msyh.ttc", 24)
    d2.text((106, 146), "HACKFLOWS-2026  ·  千帆竞发", font=f_kicker, fill=(248, 215, 146, 255))
    d2.text((108, 202), "A I   E D I T O R I A L   D E S K   ·   L O G B O O K   E D I T O R", font=f_small, fill=(143, 197, 198, 235))
    # gold gradient title mask
    title = "航海日志"; tx, ty = 96, 304
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).text((tx, ty), title, font=f_title, fill=255)
    grad = Image.new("RGBA", (W, H)); gp = grad.load()
    for y in range(H):
        t = max(0.0, min(1.0, (y - ty) / 235))
        col = (255, 244, 205, 255) if t < .42 else (243, 205, 134, 255)
        if t > .68: col = (224, 174, 96, 255)
        for x in range(W): gp[x, y] = col
    img.paste(grad, (0, 0), mask)
    d2 = ImageDraw.Draw(img)
    # soft shadow behind title? intentional luminous editorial gold
    d2.text((110, 598), "给每支认真做事的团队，", font=f_sub, fill=cream)
    d2.text((110, 660), "一张会被转发的真实角色卡。", font=f_sub, fill=cream)
    d2.text((108, 768), "各帆其色，同赴一片海。", font=f_theme, fill=(253, 216, 139, 255))
    d2.text((110, 850), "千帆竞发，不是千帆同色，而是每一面帆都有自己的风，彼此照亮。", font=font("msyh.ttc", 27), fill=sage)
    # Bottom chips
    chips = [("AI AGENT", 108), ("ASTUDIO SKILL", 304), ("SPARK-X2.6", 562), ("VERIFIED QUOTES", 772)]
    for label, x in chips:
        ff = font("msyhbd.ttc", 21); box = d2.textbbox((0, 0), label, font=ff); tw = box[2] - box[0]
        d2.rounded_rectangle((x, 1004, x + tw + 38, 1050), radius=23, fill=(15, 54, 67, 205), outline=(127, 227, 224, 85), width=2)
        d2.text((x + 19, 1011), label, font=ff, fill=(195, 231, 220, 255))
    d2.text((1260, 1012), "xiao-wang-tz.cn:8443", font=font("consola.ttf", 27), fill=(236, 212, 158, 230))
    img.convert("RGB").save(OUT / "00_项目封面_16x9.png", optimize=True)


def crop169(src, dst, size=(1600, 900), quality=91):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    target_ratio = size[0] / size[1]
    if w / h > target_ratio:
        nw = int(h * target_ratio); box = ((w - nw) // 2, 0, (w + nw) // 2, h)
    else:
        nh = int(w / target_ratio); box = (0, (h - nh) // 2, w, (h + nh) // 2)
    im.crop(box).resize(size, Image.Resampling.LANCZOS).save(dst, quality=quality, method=6)


def make_astudio_card(src, dst):
    # Padded 16:9 evidence card on the same deep-sea palette
    canvas = Image.new("RGB", (W, H), "#071c2a"); d = ImageDraw.Draw(canvas)
    # subtle bands
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(lerp(7, 12, t), lerp(30, 49, t), lerp(44, 62, t)))
    d.rounded_rectangle((92, 186, 1828, 900), radius=28, fill=(8, 24, 35), outline=(242, 200, 121), width=2)
    shot = Image.open(src).convert("RGB"); sw = 1600; sh = round(shot.height * sw / shot.width); shot = shot.resize((sw, sh), Image.Resampling.LANCZOS)
    x = (W - sw) // 2; y = 222; canvas.paste(shot, (x, y))
    d = ImageDraw.Draw(canvas)
    d.text((102, 72), "AStudio  ·  Spark-X2.6 High  ·  原生精修实拍", font=font("msyhbd.ttc", 42), fill=(255, 232, 175))
    d.text((102, 133), "最终第三期 T09 角色成果与任务产物（截图已裁剪，不展示原文原句）", font=font("msyh.ttc", 27), fill=(148, 195, 193))
    d.text((102, 944), "航海日志 · Logbook Editor    |    HackFlows-2026 · 千帆竞发    |    v2.4.2", font=font("msyh.ttc", 28), fill=(230, 205, 155))
    canvas.save(dst, optimize=True)


def main():
    try: sys.stdout.reconfigure(encoding="utf-8")
    except Exception: pass
    make_cover()
    shots = [
        (ROOT / "preview/v242-hackflows-top.webp", "01_公网样刊_刊头千帆竞发.webp"),
        (ROOT / "preview/v242-hackflows-live.webp", "02_实时稿箱_主题饰带与Spark质检.webp"),
        (ROOT / "preview/v242-hackflows-archive.webp", "03_航海档案室_千帆竞发卷首.webp"),
        (ROOT / "preview/v24-archive-timeline.webp", "04_航海档案室_三期时间线.webp"),
        (ROOT / "preview/v24-archive-roster.webp", "05_航海档案室_跨期名册.webp"),
    ]
    for src, name in shots:
        crop169(src, OUT / name)
    make_astudio_card(ROOT / "submission/evidence/astudio-v23-refine-t09.webp", OUT / "06_AStudio原生精修证据_16x9.png")
    for p in sorted(OUT.iterdir()):
        if p.is_file():
            im = Image.open(p); print(p.name, f"{im.width}x{im.height}", im.format, f"{p.stat().st_size/1024:.1f} KiB", f"{p.stat().st_size/1048576:.3f} MiB")


if __name__ == "__main__":
    main()
