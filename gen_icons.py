#!/usr/bin/env python3
"""
gen_icons.py
產生 2026 台南美食地圖 PWA 所需的圖示 (icons)。

用法:
    python3 gen_icons.py

會在 ./icons 資料夾產生以下檔案:
    icon-72.png
    icon-96.png
    icon-128.png
    icon-144.png
    icon-152.png
    icon-180.png   (apple-touch-icon)
    icon-192.png
    icon-384.png
    icon-512.png
    icon-maskable-192.png
    icon-maskable-512.png
    favicon.png    (32x32)

需求套件: pillow  (pip install pillow --break-system-packages)
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

# ---- 品牌色系 (與 index.html 的 rose 色系一致) ----
BG_COLOR = (244, 63, 94)        # rose-500
BG_COLOR_DARK = (225, 29, 72)   # rose-600 (漸層用)
FG_COLOR = (255, 255, 255)      # 白色圖標/文字

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")

# 一般用途 icon 尺寸
ICON_SIZES = [72, 96, 128, 144, 152, 180, 192, 384, 512]
# maskable icon 尺寸 (需保留安全區域,約 80% 內容置中)
MASKABLE_SIZES = [192, 512]


def draw_gradient_background(size):
    """畫一個由左上到右下的斜向漸層背景"""
    img = Image.new("RGB", (size, size), BG_COLOR)
    draw = ImageDraw.Draw(img)
    for y in range(size):
        ratio = y / size
        r = int(BG_COLOR[0] + (BG_COLOR_DARK[0] - BG_COLOR[0]) * ratio)
        g = int(BG_COLOR[1] + (BG_COLOR_DARK[1] - BG_COLOR[1]) * ratio)
        b = int(BG_COLOR[2] + (BG_COLOR_DARK[2] - BG_COLOR[2]) * ratio)
        draw.line([(0, y), (size, y)], fill=(r, g, b))
    return img


def draw_map_pin_bowl(draw, cx, cy, scale):
    """
    繪製一個簡化的「地圖定位圖釘 + 碗」圖示，
    呼應網站主題「美食地圖」。
    """
    # 地圖定位圖釘 (水滴狀)
    pin_r = 0.30 * scale
    pin_top = cy - 0.42 * scale

    # 用多邊形近似水滴形狀: 上方圓形 + 下方尖角
    points = []
    n = 40
    for i in range(n + 1):
        angle = math.pi * (0.5 + i / n)  # 上半圓 (180度到360度換算)
        x = cx + pin_r * math.cos(angle)
        y = pin_top + pin_r * math.sin(angle)
        points.append((x, y))
    # 尖角
    tip = (cx, cy + 0.55 * scale)
    points.append(tip)

    draw.polygon(points, fill=FG_COLOR)

    # 中央挖空圓形，做出圖釘中空效果，露出背景色的小碗圖示
    inner_r = pin_r * 0.55
    bowl_bbox = [cx - inner_r, pin_top - inner_r, cx + inner_r, pin_top + inner_r]
    draw.ellipse(bowl_bbox, fill=BG_COLOR)

    # 小碗 (在圖釘中空處畫一個簡化碗形 + 熱氣)
    bowl_w = inner_r * 1.3
    bowl_h = inner_r * 0.75
    bowl_cy = pin_top + inner_r * 0.15
    draw.arc(
        [cx - bowl_w / 2, bowl_cy - bowl_h / 2, cx + bowl_w / 2, bowl_cy + bowl_h / 2],
        start=20, end=160, fill=FG_COLOR, width=max(2, int(scale * 0.035))
    )


def make_icon(size, maskable=False):
    if maskable:
        # maskable icon: 內容需置中並保留約 20% 安全邊界
        img = draw_gradient_background(size)
        draw = ImageDraw.Draw(img)
        content_scale = size * 0.55
        draw_map_pin_bowl(draw, size / 2, size / 2, content_scale)
    else:
        img = draw_gradient_background(size)
        draw = ImageDraw.Draw(img)
        # 圓角處理
        radius = int(size * 0.18)
        mask = Image.new("L", (size, size), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle([0, 0, size, size], radius=radius, fill=255)

        content_scale = size * 0.62
        draw_map_pin_bowl(draw, size / 2, size / 2, content_scale)

        rounded = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        rounded.paste(img, (0, 0), mask)
        return rounded

    return img.convert("RGBA")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for size in ICON_SIZES:
        icon = make_icon(size, maskable=False)
        path = os.path.join(OUTPUT_DIR, f"icon-{size}.png")
        icon.save(path, "PNG")
        print(f"已產生: {path}")

    for size in MASKABLE_SIZES:
        icon = make_icon(size, maskable=True)
        path = os.path.join(OUTPUT_DIR, f"icon-maskable-{size}.png")
        icon.save(path, "PNG")
        print(f"已產生: {path}")

    # favicon (32x32, 方形無圓角)
    fav = draw_gradient_background(32)
    fav_draw = ImageDraw.Draw(fav)
    draw_map_pin_bowl(fav_draw, 16, 16, 20)
    fav_path = os.path.join(OUTPUT_DIR, "favicon.png")
    fav.convert("RGBA").save(fav_path, "PNG")
    print(f"已產生: {fav_path}")

    print("\n所有圖示已產生完成！")


if __name__ == "__main__":
    main()
