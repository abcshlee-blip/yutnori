#!/usr/bin/env python3
"""전통 윷놀이 앱 아이콘 생성
   - 어두운 나무(한옥) 톤 바탕 + 금색 테두리 윷가락 4개 + 금색 윷판 링
   - index.html / manifest.json 에서 쓰는 icon-192, icon-512, apple-touch-icon, favicon.ico 생성
   실행: python3 make_icons.py
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import math

SS = 4                       # 슈퍼샘플 배율
GOLD = (234, 179, 8, 255)
GOLD_DEEP = (146, 90, 16, 255)

# 윷가락 원기둥 느낌 그라데이션 (왼쪽 위 하이라이트 → 오른쪽 그늘)
STOPS_ROUND = [
    (0.00, (46, 27, 12)),
    (0.07, (86, 50, 22)),
    (0.22, (168, 106, 46)),
    (0.33, (238, 202, 142)),
    (0.43, (204, 142, 70)),
    (0.68, (112, 66, 28)),
    (0.86, (62, 36, 16)),
    (1.00, (38, 21, 9)),
]


def lerp_stops(stops, t):
    if t <= stops[0][0]:
        return stops[0][1]
    for i in range(1, len(stops)):
        t0, c0 = stops[i - 1]
        t1, c1 = stops[i]
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(c0[j] + (c1[j] - c0[j]) * k for j in range(3))
    return stops[-1][1]


def gradient_array(w, h, stops):
    arr = np.zeros((h, w, 4), np.float32)
    arr[..., 3] = 255
    for x in range(w):
        c = lerp_stops(stops, x / max(1, w - 1))
        arr[:, x, 0] = c[0]
        arr[:, x, 1] = c[1]
        arr[:, x, 2] = c[2]
    return np.clip(arr, 0, 255).astype(np.uint8)


def capsule(w, h, rim=0):
    """금색 테두리 + 나무결 그라데이션 윷가락 한 개 (RGBA, 투명 배경)"""
    W, H = max(2, int(round(w))), max(2, int(round(h)))
    outer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(outer)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=W / 2, fill=GOLD)

    body = Image.fromarray(gradient_array(W, H, STOPS_ROUND), "RGBA")
    inner = Image.new("L", (W, H), 0)
    di = ImageDraw.Draw(inner)
    r = max(1, int(round(rim)))
    di.rounded_rectangle([r, r, W - 1 - r, H - 1 - r], radius=(W - 2 * r) / 2, fill=255)
    outer.paste(body, (0, 0), inner)

    # 오른쪽 아래 살짝 어두운 테두리로 입체감
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    de = ImageDraw.Draw(edge)
    de.rounded_rectangle([0, 0, W - 1, H - 1], radius=W / 2, outline=(20, 11, 4, 190), width=max(1, int(W * 0.045)))
    outer = Image.alpha_composite(outer, edge)
    return outer


def background(S):
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    nx, ny = xx / S, yy / S

    top = np.array([46, 35, 26], np.float32)
    bot = np.array([15, 11, 8], np.float32)
    t = np.clip(ny, 0, 1)[..., None]
    bg = top * (1 - t) + bot * t

    d = np.sqrt((nx - 0.5) ** 2 + (ny - 0.42) ** 2) / 0.70
    glow = np.clip(1 - d, 0, 1) ** 2 * 0.50
    glow_col = np.array([214, 118, 8], np.float32)
    bg = bg * (1 - glow[..., None]) + glow_col * glow[..., None]

    grain = np.sin(ny * 52 + np.sin(nx * 5.5) * 1.5 + np.sin(nx * 16) * 0.45)
    grain = np.clip((grain * 0.5 + 0.5) ** 3 - 0.25, 0, 1)
    bg = bg + (np.array([255, 226, 176], np.float32) - bg) * grain[..., None] * 0.07

    dd = np.sqrt((nx - 0.5) ** 2 + (ny - 0.5) ** 2) / 0.74
    vig = np.clip(dd, 0, 1) ** 1.7
    bg = bg * (1 - 0.60 * vig[..., None])

    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert("RGBA")


def build(S):
    img = background(S)

    # ---------- 금색 윷판 링 ----------
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ring)
    r_out = 0.325 * S
    c, cy = S / 2, S / 2
    w_ring = max(2, int(S * 0.0075))
    dr.ellipse([c - r_out, cy - r_out, c + r_out, cy + r_out], outline=(234, 179, 8, 165), width=w_ring)
    r_in = 0.300 * S
    dr.ellipse([c - r_in, cy - r_in, c + r_in, cy + r_in], outline=(234, 179, 8, 55), width=max(1, int(S * 0.003)))
    glow = ring.filter(ImageFilter.GaussianBlur(S * 0.012))
    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, ring)

    # ---------- 윷가락 4개 ----------
    L = 0.52 * S
    Wd = 0.100 * S
    gap = 0.128 * S
    angles = [-14.0, -4.8, 4.8, 14.0]
    rim = max(2, S * 0.0062)

    group = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for i, ang in enumerate(angles):
        stick = capsule(Wd, L, rim=rim)
        rot = stick.rotate(ang, resample=Image.BICUBIC, expand=True)
        cx = c + (i - 1.5) * gap
        cyy = cy + abs(i - 1.5) * 0.010 * S
        group.paste(rot, (int(round(cx - rot.width / 2)), int(round(cyy - rot.height / 2))), rot)

    # 윷가락 아래 그림자
    sh = group.split()[3].filter(ImageFilter.GaussianBlur(S * 0.018))
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 150), (0, int(S * 0.012)), sh)
    img = Image.alpha_composite(img, shadow)

    img = Image.alpha_composite(img, group)
    return img


def main():
    master = build(512 * SS // 2)          # 1024 기준으로 그린 뒤 축소
    master = master.convert("RGB")

    def save(size, name, square_flat=True):
        out = master.resize((size, size), Image.LANCZOS)
        out.save(name, optimize=True)
        return out

    save(512, "icon-512.png")
    save(192, "icon-192.png")
    save(180, "apple-touch-icon.png")
    ico = master.resize((256, 256), Image.LANCZOS)
    ico.save("favicon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    save(1024, "icon-preview.png")
    print("icons written")


if __name__ == "__main__":
    main()
