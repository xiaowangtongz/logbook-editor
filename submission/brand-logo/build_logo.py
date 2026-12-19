#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""航海日志品牌标志：由原圆形双帆徽记重绘的高清矢量主标、头像底与横版组合。"""
from __future__ import annotations
from pathlib import Path
from math import cos, sin, radians
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FONTS = Path(r"C:\Windows\Fonts")


def polar(r, deg):
    a = radians(deg)
    return r * cos(a), r * sin(a)


def arc_path(r, a0, a1):
    x0, y0 = polar(r, a0); x1, y1 = polar(r, a1)
    return f'M{x0:.2f} {y0:.2f} A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}'


def star(x, y, s, fill, opacity=1.0):
    return f'<path d="M{x} {y-s} Q{x} {y} {x+s} {y} Q{x} {y} {x} {y+s} Q{x} {y} {x-s} {y} Q{x} {y} {x} {y-s} Z" fill="{fill}" opacity="{opacity}"/>'


def emblem_group(with_shadow=True):
    shadow = ' filter="url(#emblemShadow)"' if with_shadow else ''
    return f'''
  <g id="emblem" aria-label="航海日志 · 千帆竞发·双帆圆徽">
    <!-- outer orbit rings: shared sea / archive memory -->
    <circle r="884" fill="none" stroke="url(#ringGold)" stroke-opacity=".38" stroke-width="7"/>
    <circle r="818" fill="none" stroke="#8DEBE8" stroke-opacity=".42" stroke-width="5" stroke-linecap="round" stroke-dasharray="0.1 27"/>
    <circle r="762" fill="none" stroke="#FFF0D1" stroke-opacity=".15" stroke-width="3"/>
    <path d="{arc_path(884,-78,-12)}" fill="none" stroke="url(#arcGold)" stroke-width="17" stroke-linecap="round"/>
    <path d="{arc_path(884,38,58)}" fill="none" stroke="url(#arcMint)" stroke-width="12" stroke-linecap="round" opacity=".95"/>
    <path d="{arc_path(818,158,178)}" fill="none" stroke="#F5D88F" stroke-width="6" stroke-linecap="round" opacity=".38"/>
    <!-- deep-sea medallion -->
    <circle r="660" fill="url(#disk)" stroke="url(#rimGold)" stroke-width="10"{shadow}/>
    <circle r="640" fill="none" stroke="#FFF6DE" stroke-opacity=".075" stroke-width="3"/>
    <circle r="684" fill="none" stroke="#7FE3E0" stroke-opacity=".11" stroke-width="4"/>
    <!-- two sails: each sail carries its own wind -->
    <path d="M0 -360 L0 226" stroke="url(#mastGold)" stroke-width="23" stroke-linecap="round"/>
    <path d="M-36 -339 L-430 190 L-36 190 Z" fill="url(#sailGold)"/>
    <path d="M36 -280 L406 190 L36 190 Z" fill="url(#sailTeal)"/>
    <!-- luminous edges on sails -->
    <path d="M-35 -333 L-35 185" stroke="#FFF3C8" stroke-opacity=".34" stroke-width="3"/>
    <path d="M38 -270 L38 185" stroke="#D4FFF7" stroke-opacity=".39" stroke-width="3"/>
    <!-- waves: one current running gold through mint -->
    <path d="M-438 310 C-350 260 -266 262 -168 314 C-92 354 -6 363 76 320 C113 300 146 290 190 302" fill="none" stroke="url(#waveCurrent)" stroke-width="20" stroke-linecap="round"/>
    <path d="M-234 391 C-164 352 -93 351 -24 389 C52 430 147 431 244 376" fill="none" stroke="#EFCB83" stroke-opacity=".62" stroke-width="10" stroke-linecap="round"/>
    <path d="M-378 360 C-349 366 -316 364 -284 350" fill="none" stroke="#A7F4EE" stroke-opacity=".78" stroke-width="6" stroke-linecap="round"/>
    <!-- original sparkle motif, restrained -->
    {star(-614,-545,25,'#FFE29A',.94)}
    {star(650,431,18,'#9FE9E2',.9)}
    {star(-263,545,10,'#F9D58B',.72)}
  </g>'''


def defs():
    return '''
  <defs>
    <radialGradient id="disk" cx="34%" cy="27%" r="88%">
      <stop offset="0" stop-color="#2A7180"/><stop offset=".42" stop-color="#12495B"/><stop offset=".86" stop-color="#082331"/><stop offset="1" stop-color="#051824"/>
    </radialGradient>
    <linearGradient id="rimGold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FFF2BF"/><stop offset=".45" stop-color="#EFCB7B"/><stop offset="1" stop-color="#C9984E"/>
    </linearGradient>
    <linearGradient id="ringGold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FFF0BC"/><stop offset=".55" stop-color="#F2CC83"/><stop offset="1" stop-color="#9EDDD7"/>
    </linearGradient>
    <linearGradient id="arcGold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF3C6"/><stop offset="1" stop-color="#F3C56F"/></linearGradient>
    <linearGradient id="arcMint" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C5FFF5"/><stop offset="1" stop-color="#5CD9D6"/></linearGradient>
    <linearGradient id="mastGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF1B7"/><stop offset=".55" stop-color="#F5D285"/><stop offset="1" stop-color="#D7A459"/></linearGradient>
    <linearGradient id="sailGold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FFF0B5"/><stop offset=".42" stop-color="#F8D385"/><stop offset=".8" stop-color="#EBB966"/><stop offset="1" stop-color="#D99A4D"/>
    </linearGradient>
    <linearGradient id="sailTeal" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#C1FCF2"/><stop offset=".34" stop-color="#80E6DE"/><stop offset=".75" stop-color="#40BAC8"/><stop offset="1" stop-color="#2195AF"/>
    </linearGradient>
    <linearGradient id="waveCurrent" x1="-438" y1="310" x2="190" y2="325" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#9FF4EC"/><stop offset=".46" stop-color="#72DFE0"/><stop offset=".62" stop-color="#EAC980"/><stop offset="1" stop-color="#F2D191"/>
    </linearGradient>
    <filter id="emblemShadow" x="-45%" y="-45%" width="190%" height="190%">
      <feDropShadow dx="0" dy="26" stdDeviation="30" flood-color="#020C14" flood-opacity=".55"/>
    </filter>
  </defs>'''


def primary_svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="-1024 -1024 2048 2048">
  <title>航海日志 · 千帆竞发 双帆圆徽</title>
  <desc>Deep-sea medallion with gold and teal sails, flowing waves and orbital rings. Transparent background primary mark.</desc>{defs()}{emblem_group()} 
</svg>'''


def avatar_svg():
    random.seed(20261219)
    stars = []
    for _ in range(44):
        x = random.uniform(-940, 940); y = random.uniform(-940, 940)
        if x * x + y * y < 760 * 760: continue
        r = random.choice([1.6, 1.8, 2.2, 2.8, 3.4]); o = random.uniform(.16, .5)
        col = random.choice(["#FFF1C9", "#9DEAE2"])
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" opacity="{o:.2f}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="2048" viewBox="-1024 -1024 2048 2048">
  <title>航海日志 · 深海星环头像</title>{defs()}
  <defs>
    <radialGradient id="avatarBg" cx="30%" cy="22%" r="110%"><stop offset="0" stop-color="#235D70"/><stop offset=".48" stop-color="#0D3549"/><stop offset=".82" stop-color="#071F2F"/><stop offset="1" stop-color="#051621"/></radialGradient>
    <radialGradient id="bgGlow" cx="78%" cy="68%" r="65%"><stop offset="0" stop-color="#3BC4C4" stop-opacity=".14"/><stop offset="1" stop-color="#3BC4C4" stop-opacity="0"/></radialGradient>
  </defs>
  <rect x="-1024" y="-1024" width="2048" height="2048" fill="url(#avatarBg)"/><rect x="-1024" y="-1024" width="2048" height="2048" fill="url(#bgGlow)"/>
  {''.join(stars)}
  <g transform="translate(0,0) scale(.965)">{emblem_group(with_shadow=False)}</g>
</svg>'''


def gradient_text_mask(width, height, xy, text, fnt, top, bottom, mid=None):
    mask = Image.new("L", (width, height), 0); ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255)
    grad = Image.new("RGBA", (width, height)); gp = grad.load()
    box = mask.getbbox() or (0, 0, width, height); y0, y1 = box[1], box[3]
    for y in range(height):
        t = max(0.0, min(1.0, (y - y0) / max(1, y1 - y0)))
        if mid and t > .48:
            u = (t - .48) / .52; col = tuple(int(mid[i] + (bottom[i] - mid[i]) * u) for i in range(3)) + (255,)
        else:
            u = t / .48 if mid else t; col = tuple(int(top[i] + ((mid or bottom)[i] - top[i]) * u) for i in range(3)) + (255,)
        for x in range(width): gp[x, y] = col
    grad.putalpha(mask); return grad


def lockup():
    W,H=2400,900
    src=ROOT/"01_航海日志_圆徽主标_2048.png"
    # We create the horizontal mark after Chrome has rendered the primary PNG.
    bg=Image.new("RGBA",(W,H))
    px=bg.load()
    for y in range(H):
        ty=y/(H-1)
        for x in range(W):
            tx=x/(W-1)
            r=int(7+9*(1-tx*.65))+int(10*ty); g=int(32+18*(1-ty)+9*tx); b=int(48+21*(1-ty*.7)+5*tx)
            d=((tx-.17)**2/.28+(ty-.30)**2/.7)
            if d<1:
                k=1-d; r+=int(10*k); g+=int(27*k); b+=int(28*k)
            d2=((tx-.90)**2/.22+(ty-.92)**2/.4)
            if d2<1:
                k=1-d2; r+=int(18*k); g+=int(11*k); b+=int(3*k)
            px[x,y]=(min(255,r),min(255,g),min(255,b),255)
    d=ImageDraw.Draw(bg); random.seed(8801)
    for _ in range(70):
        x=random.randint(40,W-40); y=random.randint(30,H-30); rr=random.choice([1,1,2,2]); a=random.randint(22,70); d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(random.choice([(255,236,180),(137,227,224)])+(a,)))
    # subtle orbit arcs behind mark at far right
    emblem=Image.open(src).convert("RGBA")
    # primary visible emblem is roughly within 76% of canvas due transparent margins; target main ring diameter ~565
    target=700; emblem=emblem.resize((target,target),Image.Resampling.LANCZOS)
    bg.alpha_composite(emblem,(120,100))
    title_font=ImageFont.truetype(str(FONTS/"STZHONGS.TTF"),226)
    title=gradient_text_mask(W,H,(832,210),"航海日志",title_font,(255,246,211),(224,167,89),(242,200,125))
    bg.alpha_composite(title)
    d=ImageDraw.Draw(bg)
    d.text((840,478),"L O G B O O K   E D I T O R",font=ImageFont.truetype(str(FONTS/"msyhbd.ttc"),32),fill=(151,213,211,245))
    d.line((842,551,2205,551),fill=(242,200,121,90),width=2)
    d.text((842,588),"给每支认真做事的团队，一张会被转发的真实角色卡。",font=ImageFont.truetype(str(FONTS/"msyhbd.ttc"),40),fill=(246,237,214,255))
    d.text((842,670),"千帆竞发 · 各帆其色，同赴一片海",font=ImageFont.truetype(str(FONTS/"STZHONGS.TTF"),43),fill=(247,210,134,255))
    d.text((2205,820),"HACKFLOWS-2026",font=ImageFont.truetype(str(FONTS/"msyhbd.ttc"),23),fill=(151,191,188,215),anchor="ra")
    d.text((2205,790),"xiao-wang-tz.cn:8443",font=ImageFont.truetype(str(FONTS/"consola.ttf"),25),fill=(229,209,161,220),anchor="ra")
    bg.convert("RGB").save(ROOT/"03_航海日志_横版组合_深色底_2400x900.png",optimize=True)


def main():
    (ROOT/"01_航海日志_圆徽主标_透明底.svg").write_text(primary_svg(),encoding="utf-8")
    (ROOT/"02_航海日志_头像星环底.svg").write_text(avatar_svg(),encoding="utf-8")
    print("SVG sources written")
    if (ROOT/"01_航海日志_圆徽主标_2048.png").exists():
        lockup(); print("lockup written")


if __name__=="__main__":
    main()
