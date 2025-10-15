from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class RenderOptions:
    line_length: int = 100
    font_size: int = 14
    font_family: str = "Courier New, monospace"
    scheme: Dict[str, str] | None = None
    show_legend: bool = True
    show_consensus: bool = True
    consensus_full_line: bool = False
    show_ticks: bool = False
    title: str | None = None
    gap_color: str = "#9e9e9e"
    style: str = "text"  # text | block
    char_width_scale: float = 0.80  # 控制字符前进距离，避免重叠
    # 行/块间距
    row_height_scale: float = 1.35  # 行高 = 字号 * 该系数
    block_gap_scale: float = 0.30   # 块间距 = 行高 * 该系数
    # 列分组额外间隔（例如每10个字符插入空隙）
    enable_group_gap: bool = True
    group_every: int = 10
    group_gap_px: float = 6.0
    # 面板外框（整个块的浅色背景与边框，不是单字符底色）
    panel: bool = False
    panel_fill: str = "#f6f2e8"
    panel_stroke: str = "#7a6a5d"
    panel_pad_x: float = 4.0
    panel_pad_y: float = 3.0
    font_embed_path: str | None = None
    bg_color: Optional[str] = "#ffffff"  # 预览默认白底；可在导出时置为 None 以透明


def _chunks(s: str, n: int) -> List[str]:
    return [s[i : i + n] for i in range(0, len(s), n)]


def _count_non_gap(s: str) -> int:
    return sum(1 for c in s if c != "-")


def _esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c*2 for c in h)
    if len(h) != 6:
        return (51, 51, 51)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _luminance(rgb: tuple[int, int, int]) -> float:
    # sRGB 近似亮度
    r, g, b = [v/255.0 for v in rgb]
    return 0.2126*r + 0.7152*g + 0.0722*b


def _best_contrast(hex_color: str) -> str:
    rgb = _hex_to_rgb(hex_color)
    return "#000000" if _luminance(rgb) > 0.55 else "#ffffff"


def render_alignment_svg(names: List[str], seqs: List[str], opt: RenderOptions) -> str:
    assert len(names) == len(seqs) and len(seqs) > 0

    L = len(seqs[0])
    for s in seqs:
        if len(s) != L:
            raise ValueError("序列长度不一致，必须是对齐后的序列。")

    scheme = opt.scheme or {}
    fs = opt.font_size
    # 字符前进距离（按等宽字估算），可通过 CLI 调整以避免重叠
    ch_w = fs * float(opt.char_width_scale)
    ch_h = fs * float(opt.row_height_scale)
    left_name_w = max(len(n) for n in names) * ch_w + 20
    right_num_w = 50
    x0 = 20
    y0 = 30

    line_len = max(10, opt.line_length)
    blocks = len(_chunks(seqs[0], line_len))

    rows_per_block = len(names) + (1 if opt.show_consensus else 0) + 2
    height = int(
        y0
        + (ch_h + 10 if opt.title else 0)
        + blocks * rows_per_block * ch_h
        + (60 if opt.show_legend else 0)
        + 30
    )
    # 计算一整行的分组额外宽度
    groups_line = 0
    if opt.enable_group_gap and opt.group_every and opt.group_every > 0:
        groups_line = max(0, (line_len - 1) // opt.group_every)
    extra_line_gap = groups_line * opt.group_gap_px
    width = int(x0 + left_name_w + line_len * ch_w + extra_line_gap + right_num_w + 20)

    parts: List[str] = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">')
    # 尝试内嵌字体
    style_chunks: List[str] = []
    try:
        import base64, os
        font_path = getattr(opt, 'font_embed_path', None)
        if font_path and os.path.exists(font_path):
            with open(font_path, 'rb') as f:
                b64 = base64.b64encode(f.read()).decode('ascii')
            font_family_name = opt.font_family.split(',')[0].strip().strip("'\"")
            style_chunks.append(
                "@font-face { font-family: '%s'; src: url(data:font/truetype;base64,%s) format('truetype'); }"
                % (font_family_name, b64)
            )
    except Exception:
        pass
    style_chunks.append(".mono { font-family: %s; font-size: %dpx; }" % (opt.font_family, fs))
    parts.append("<style> %s </style>" % (" ".join(style_chunks)))
    # 背景（可选），None 则透明
    if getattr(opt, "bg_color", None):
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="{opt.bg_color}" />')

    y = y0
    if opt.title:
        parts.append(f'<text x="{x0}" y="{y}" class="mono" fill="#111">{_esc(opt.title)}</text>')
        y += ch_h + 4

    for b in range(blocks):
        start = b * line_len
        end = min((b + 1) * line_len, L)
        span = end - start

        # 刻度
        tick_y = y
        def x_with_group(i: int) -> float:
            if opt.enable_group_gap and opt.group_every and opt.group_every > 0:
                gaps_before = i // opt.group_every
            else:
                gaps_before = 0
            return x0 + left_name_w + i * ch_w + gaps_before * opt.group_gap_px

        if opt.show_ticks:
            for i in range(span):
                global_idx = start + i + 1
                if global_idx % 10 == 0:
                    x = x_with_group(i)
                    parts.append(f'<text x="{x}" y="{tick_y}" class="mono" fill="#777">{global_idx}</text>')
        y += ch_h

        # 记录面板插入位置与初始几何（需在文本之前插入，放在背后）
        rect_insert_idx = len(parts)
        block_left = x0 + left_name_w - opt.panel_pad_x
        block_top = y - fs * 1.05 - opt.panel_pad_y

        # 序列
        for name, seq in zip(names, seqs):
            seg = seq[start:end]
            parts.append(f'<text x="{x0}" y="{y}" class="mono" fill="#111">{_esc(name)}</text>')
            for i, ch in enumerate(seg):
                x = x_with_group(i)
                color = scheme.get(ch.upper(), opt.gap_color if ch == "-" else "#333333")
                if opt.style == "block":
                    # 背景矩形
                    rect_x = x
                    rect_y = y - fs * 1.05  # 近似与文本基线对齐
                    rect_w = ch_w
                    rect_h = fs * 1.2
                    rect_fill = color if ch != "-" else "#f0f0f0"
                    parts.append(
                        f'<rect x="{rect_x}" y="{rect_y}" width="{rect_w}" height="{rect_h}" rx="2" ry="2" fill="{rect_fill}" stroke="none" />'
                    )
                    # 文本颜色与位置
                    txt_color = _best_contrast(rect_fill)
                    display_ch = ch if ch != "-" else "-"
                    parts.append(
                        f'<text x="{x + ch_w*0.22}" y="{y}" class="mono" fill="{txt_color}">{_esc(display_ch)}</text>'
                    )
                else:
                    parts.append(f'<text x="{x}" y="{y}" class="mono" fill="{color}">{_esc(ch)}</text>')
            pos_until_now = _count_non_gap(seq[:end])
            parts.append(f'<text x="{x0 + left_name_w + line_len * ch_w + extra_line_gap + 8}" y="{y}" class="mono" fill="#555">{pos_until_now}</text>')
            y += ch_h

        # 共识（简单：仅标记完全一致列为*）
        if opt.show_consensus:
            # 逐字符绘制，确保与上方序列逐字对齐
            for i in range(span):
                x = x_with_group(i)
                draw_star = True if opt.consensus_full_line else False
                if not opt.consensus_full_line:
                    col = [s[start + i] for s in seqs]
                    non_gap = [c for c in col if c != "-"]
                    # 所有序列均为非gap且字母完全一致时标星
                    draw_star = (len(non_gap) == len(col)) and (len(set(non_gap)) == 1)
                ch = "*" if draw_star else " "
                parts.append(f'<text x="{x}" y="{y}" class="mono" fill="#888">{_esc(ch)}</text>')
            y += ch_h

        # 块间距
        y += ch_h * float(opt.block_gap_scale)

        # 绘制面板外框（现在尺寸已知，插入在文本前）
        if opt.panel:
            block_height = (len(seqs) + (1 if opt.show_consensus else 0)) * ch_h + fs * 0.2 + opt.panel_pad_y * 2
            # 该块的分组额外宽度
            groups_span = 0
            if opt.enable_group_gap and opt.group_every and opt.group_every > 0:
                groups_span = max(0, (span - 1) // opt.group_every)
            block_width = span * ch_w + groups_span * opt.group_gap_px + opt.panel_pad_x * 2
            rect = (
                f'<rect x="{block_left}" y="{block_top}" width="{block_width}" height="{block_height}" '
                f'fill="{opt.panel_fill}" stroke="{opt.panel_stroke}" stroke-width="1" rx="3" ry="3"/>'
            )
            parts.insert(rect_insert_idx, rect)

    # 图例
    if opt.show_legend:
        y += 10
        parts.append(f'<text x="{x0}" y="{y}" class="mono" fill="#111">Legend:</text>')
        y += ch_h
        # 仅挑选常见类别示意
        demo = [
            ("Hydrophobic (AVILMFWY)", "A"),
            ("Polar (STNQC)", "S"),
            ("Negative (DE)", "D"),
            ("Positive (KRH)", "K"),
            ("Gly (G)", "G"),
            ("Pro (P)", "P"),
        ]
        for label, aa in demo:
            color = scheme.get(aa, "#333333")
            parts.append(f'<text x="{x0}" y="{y}" class="mono" fill="{color}">{aa}</text>')
            parts.append(f'<text x="{x0 + 30}" y="{y}" class="mono" fill="#555">{label}</text>')
            y += ch_h

    parts.append("</svg>")
    return "\n".join(parts)
