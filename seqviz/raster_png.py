from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from typing import Dict, List


# 极简 5x7 等宽位图字体（大写字母、数字、常用符号）
FONT_5x7: Dict[str, List[str]] = {
    # Letters
    'A': ["  X  "," X X ","X   X","XXXXX","X   X","X   X","X   X"],
    'C': [" XXX ","X   X","X    ","X    ","X    ","X   X"," XXX "],
    'D': ["XXXX ","X   X","X   X","X   X","X   X","X   X","XXXX "],
    'E': ["XXXXX","X    ","X    ","XXXX ","X    ","X    ","XXXXX"],
    'F': ["XXXXX","X    ","X    ","XXXX ","X    ","X    ","X    "],
    'G': [" XXX ","X   X","X    ","X XXX","X   X","X   X"," XXXX"],
    'H': ["X   X","X   X","X   X","XXXXX","X   X","X   X","X   X"],
    'I': [" XXX ","  X  ","  X  ","  X  ","  X  ","  X  "," XXX "],
    'K': ["X   X","X  X ","X X  ","XX   ","X X  ","X  X ","X   X"],
    'L': ["X    ","X    ","X    ","X    ","X    ","X    ","XXXXX"],
    'M': ["X   X","XX XX","X X X","X   X","X   X","X   X","X   X"],
    'N': ["X   X","XX  X","X X X","X  XX","X   X","X   X","X   X"],
    'P': ["XXXX ","X   X","X   X","XXXX ","X    ","X    ","X    "],
    'Q': [" XXX ","X   X","X   X","X   X","X X X","X  X "," XX X"],
    'R': ["XXXX ","X   X","X   X","XXXX ","X X  ","X  X ","X   X"],
    'S': [" XXXX","X    ","X    "," XXX ","    X","    X","XXXX "],
    'T': ["XXXXX","  X  ","  X  ","  X  ","  X  ","  X  ","  X  "],
    'V': ["X   X","X   X","X   X","X   X","X   X"," X X ","  X  "],
    'W': ["X   X","X   X","X   X","X X X","X X X","XX XX","X   X"],
    'Y': ["X   X","X   X"," X X ","  X  ","  X  ","  X  ","  X  "],
    # Digits
    '0': [" XXX ","X   X","X  XX","X X X","XX  X","X   X"," XXX "],
    '1': ["  X  "," XX  ","  X  ","  X  ","  X  ","  X  "," XXX "],
    '2': [" XXX ","X   X","    X","   X ","  X  "," X   ","XXXXX"],
    '3': ["XXXX ","    X","    X"," XXX ","    X","    X","XXXX "],
    '4': ["   X ","  XX "," X X ","X  X ","XXXXX","   X ","   X "],
    '5': ["XXXXX","X    ","X    ","XXXX ","    X","    X","XXXX "],
    '6': [" XXX ","X    ","X    ","XXXX ","X   X","X   X"," XXX "],
    '7': ["XXXXX","    X","   X ","  X  "," X   "," X   "," X   "],
    '8': [" XXX ","X   X","X   X"," XXX ","X   X","X   X"," XXX "],
    '9': [" XXX ","X   X","X   X"," XXXX","    X","    X"," XXX "],
    # Symbols
    '-': ["     ","     ","     "," XXX ","     ","     ","     "],
    '*': ["     "," X X ","  X  ","XXXXX","  X  "," X X ","     "],
    ' ': ["     ","     ","     ","     ","     ","     ","     "],
}


def draw_glyph(img, x, y, ch, color, scale=2):
    glyph = FONT_5x7.get(ch.upper(), FONT_5x7[' '])
    r, g, b = color
    for j, row in enumerate(glyph):
        for i, c in enumerate(row):
            if c != 'X':
                continue
            for dy in range(scale):
                for dx in range(scale):
                    set_px(img, x + i*scale + dx, y + j*scale + dy, r, g, b, 255)


def set_px(img, x, y, r, g, b, a=255):
    h = len(img)
    w = len(img[0]) // 4
    if 0 <= x < w and 0 <= y < h:
        o = x * 4
        row = img[y]
        row[o:o+4] = bytes((r, g, b, a))


def new_canvas(w, h, bg=(255, 255, 255, 255)):
    row = bytearray([bg[0], bg[1], bg[2], bg[3]] * w)
    return [bytearray(row) for _ in range(h)]


def write_png(path: str, img: List[bytearray]):
    h = len(img); w = len(img[0]) // 4
    # 每行前加 0 过滤器标志
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(img[y])
    comp = zlib.compress(bytes(raw), level=9)
    def chunk(tag, data):
        return struct.pack('!I', len(data)) + tag + data + struct.pack('!I', zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack('!IIBBBBB', w, h, 8, 6, 0, 0, 0)  # RGBA8
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c*2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rasterize_png(names: List[str], seqs: List[str], scheme: Dict[str, str], line_length: int, scale: int, with_panel: bool, show_ticks: bool = False) -> bytes:
    # 布局参数
    glyph_w, glyph_h = 5*scale, 7*scale
    cell_w = glyph_w + 2  # 右侧留 2px 间隔
    cell_h = glyph_h + 4  # 上下各留 2px 间隔
    left_name_w = (max(len(n) for n in names) + 1) * cell_w
    right_num_w = 6 * cell_w
    pad = 8

    L = len(seqs[0])
    blocks = (L + line_length - 1) // line_length
    rows_per_block = len(names) + 1  # +1 共识行

    width = pad + left_name_w + line_length * cell_w + right_num_w + pad
    height = pad + blocks * (rows_per_block * cell_h + cell_h) + pad
    img = new_canvas(width, height)

    y = pad
    for b in range(blocks):
        start = b * line_length
        end = min((b + 1) * line_length, L)
        span = end - start
        # 面板
        panel_x = pad + left_name_w - 4
        panel_y = y + cell_h - 6
        panel_w = span * cell_w + 8
        panel_h = rows_per_block * cell_h + 4
        if with_panel:
            # 浅背景
            fill = (246, 242, 232, 255)
            stroke = (122, 106, 93, 255)
            for yy in range(panel_y, panel_y + panel_h):
                for xx in range(panel_x, panel_x + panel_w):
                    set_px(img, xx, yy, *fill)
            # 简单描边
            for xx in range(panel_x, panel_x + panel_w):
                set_px(img, xx, panel_y, *stroke)
                set_px(img, xx, panel_y + panel_h - 1, *stroke)
            for yy in range(panel_y, panel_y + panel_h):
                set_px(img, panel_x, yy, *stroke)
                set_px(img, panel_x + panel_w - 1, yy, *stroke)

        # 刻度（每10，可选）
        if show_ticks:
            for i in range(span):
                gidx = start + i + 1
                if gidx % 10 == 0:
                    sx = pad + left_name_w + i * cell_w
                    for ch in str(gidx):
                        draw_glyph(img, sx, y, ch, (120, 120, 120), scale)
                        sx += cell_w

        y += cell_h

        # 每条序列
        for name, seq in zip(names, seqs):
            # 名称（转大写绘制）
            sx = pad
            for ch in name.upper():
                draw_glyph(img, sx, y, ch, (20, 20, 20), scale)
                sx += cell_w

            seg = seq[start:end]
            for i, ch in enumerate(seg):
                sx = pad + left_name_w + i * cell_w
                col = hex_to_rgb(scheme.get(ch.upper(), '#333333')) if ch != '-' else (158, 158, 158)
                draw_glyph(img, sx, y, ch, col, scale)

            # 右侧编号
            pos_until_now = sum(1 for c in seq[:end] if c != '-')
            sx = pad + left_name_w + line_length * cell_w + 4
            for ch in str(pos_until_now):
                draw_glyph(img, sx, y, ch, (85, 85, 85), scale)
                sx += cell_w

            y += cell_h

        # 共识行（与上面一致且无 gap 才画星）
        for i in range(span):
            col_chars = [s[start + i] for s in seqs]
            non_gap = [c for c in col_chars if c != '-']
            draw = (len(non_gap) == len(col_chars)) and (len(set(non_gap)) == 1)
            sx = pad + left_name_w + i * cell_w
            draw_glyph(img, sx, y, '*' if draw else ' ', (136, 136, 136), scale)
        y += cell_h * 2 // 3

    # 输出
    raw = bytearray()
    h = len(img); w = len(img[0]) // 4
    for row in img:
        raw += row
    # 返回字节，由上层写文件
    # 这里直接写文件更简单
    return b''.join(img)


def save_alignment_png(path: str, names: List[str], seqs: List[str], scheme: Dict[str, str], line_length: int = 100, scale: int = 2, with_panel: bool = True, show_ticks: bool = False):
    # 直接在此调用 write_png
    # 重新构建与 write_png 兼容的二维数组
    # 由于 rasterize_png 已在上面返回拼接字节，为简单起见重画一次

    # 复制 rasterize 但以 write_png 所需结构输出
    glyph_w, glyph_h = 5*scale, 7*scale
    cell_w = glyph_w + 2
    cell_h = glyph_h + 4
    left_name_w = (max(len(n) for n in names) + 1) * cell_w
    right_num_w = 6 * cell_w
    pad = 8

    L = len(seqs[0])
    blocks = (L + line_length - 1) // line_length
    rows_per_block = len(names) + 1

    width = pad + left_name_w + line_length * cell_w + right_num_w + pad
    height = pad + blocks * (rows_per_block * cell_h + cell_h) + pad
    img = new_canvas(width, height)

    y = pad
    for b in range(blocks):
        start = b * line_length
        end = min((b + 1) * line_length, L)
        span = end - start

        panel_x = pad + left_name_w - 4
        panel_y = y + cell_h - 6
        panel_w = span * cell_w + 8
        panel_h = rows_per_block * cell_h + 4
        if with_panel:
            fill = (246, 242, 232, 255)
            stroke = (122, 106, 93, 255)
            for yy in range(panel_y, panel_y + panel_h):
                for xx in range(panel_x, panel_x + panel_w):
                    set_px(img, xx, yy, *fill)
            for xx in range(panel_x, panel_x + panel_w):
                set_px(img, xx, panel_y, *stroke)
                set_px(img, xx, panel_y + panel_h - 1, *stroke)
            for yy in range(panel_y, panel_y + panel_h):
                set_px(img, panel_x, yy, *stroke)
                set_px(img, panel_x + panel_w - 1, yy, *stroke)

        # 刻度（可选）
        if show_ticks:
            for i in range(span):
                gidx = start + i + 1
                if gidx % 10 == 0:
                    sx = pad + left_name_w + i * cell_w
                    for ch in str(gidx):
                        draw_glyph(img, sx, y, ch, (120, 120, 120), scale)
                        sx += cell_w
        y += cell_h

        for name, seq in zip(names, seqs):
            sx = pad
            for ch in name.upper():
                draw_glyph(img, sx, y, ch, (20, 20, 20), scale)
                sx += cell_w
            seg = seq[start:end]
            for i, ch in enumerate(seg):
                sx = pad + left_name_w + i * cell_w
                col = hex_to_rgb(scheme.get(ch.upper(), '#333333')) if ch != '-' else (158,158,158)
                draw_glyph(img, sx, y, ch, col, scale)
            pos_until_now = sum(1 for c in seq[:end] if c != '-')
            sx = pad + left_name_w + line_length * cell_w + 4
            for ch in str(pos_until_now):
                draw_glyph(img, sx, y, ch, (85,85,85), scale)
                sx += cell_w
            y += cell_h

        for i in range(span):
            col_chars = [s[start + i] for s in seqs]
            non_gap = [c for c in col_chars if c != '-']
            draw = (len(non_gap) == len(col_chars)) and (len(set(non_gap)) == 1)
            sx = pad + left_name_w + i * cell_w
            draw_glyph(img, sx, y, '*' if draw else ' ', (136,136,136), scale)
        y += cell_h * 2 // 3

    write_png(path, img)
