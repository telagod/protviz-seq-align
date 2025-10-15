from __future__ import annotations

import argparse
from pathlib import Path

import json
from .colors import get_scheme, merge_custom_colors
from .parse import parse_alignment
from .render_svg import RenderOptions, render_alignment_svg
from .raster_png import save_alignment_png


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="protviz",
        description="将对齐后的蛋白质序列渲染为彩色SVG（一个字母一个颜色）",
    )
    p.add_argument("input", help="输入文件（对齐后的 FASTA 或 CLUSTAL .aln）")
    p.add_argument("-o", "--out", default="output.svg", help="输出 SVG 路径")
    p.add_argument("--png", default=None, help="可选：同时输出 PNG 路径（若不指定，将默认与 SVG 同名 .png）")
    p.add_argument("--scheme", default="rasmol-shapely", help="配色方案，默认 rasmol-shapely (Shapely)")
    p.add_argument("--style", choices=["text", "block"], default="text", help="渲染风格：text(彩色文字) 或 block(彩色底块+文字)")
    p.add_argument("--line-length", type=int, default=100, help="每行字符数，默认100")
    p.add_argument("--font-size", type=int, default=14, help="字体大小，默认14")
    p.add_argument("--row-height-scale", type=float, default=1.35, help="行高系数（乘以字号），默认1.35")
    p.add_argument("--block-gap-scale", type=float, default=0.30, help="块间距（行高倍数），默认0.30")
    p.add_argument("--show-ticks", action="store_true", help="显示行内刻度数字（每10位显示一次），默认不显示")
    p.add_argument("--no-legend", action="store_true", help="不显示图例")
    p.add_argument("--no-consensus", action="store_true", help="不显示共识行")
    p.add_argument("--consensus-full-line", action="store_true", help="共识行以连续星号覆盖整行（不区分一致性）")
    p.add_argument("--title", default=None, help="图标题，可选")
    p.add_argument("--char-width-scale", type=float, default=0.80, help="字符前进距离系数，默认0.80")
    p.add_argument("--panel", action="store_true", help="为每个块加浅色背景与边框（不是单字符底色）")
    p.add_argument("--panel-fill", default="#f6f2e8", help="面板背景色")
    p.add_argument("--panel-stroke", default="#7a6a5d", help="面板边框色")
    p.add_argument("--color-json", default=None, help="自定义颜色JSON，形如 { 'A':'#rrggbb', ... } ")
    p.add_argument("--font-family", default="DejaVu Sans Mono, monospace", help="SVG 等宽字体族，默认 'DejaVu Sans Mono, monospace'")
    p.add_argument("--embed-font", default="fonts/DejaVuSansMono.ttf", help="内嵌到 SVG 的 TTF 路径（存在则嵌入）。关闭可传空字符串")
    p.add_argument("--no-group-gap", action="store_true", help="关闭列分组额外间隔")
    p.add_argument("--group-every", type=int, default=10, help="每多少列插入一个分组空隙，默认10")
    p.add_argument("--group-gap", type=float, default=6.0, help="分组空隙像素，默认6.0")
    return p


def main():
    args = build_parser().parse_args()
    aln = parse_alignment(args.input)
    scheme = get_scheme(args.scheme)
    if args.color_json:
        data = json.loads(Path(args.color_json).read_text(encoding="utf-8"))
        scheme = merge_custom_colors(scheme, data)
    opt = RenderOptions(
        line_length=args.line_length,
        font_size=args.font_size,
        row_height_scale=args.row_height_scale,
        block_gap_scale=args.block_gap_scale,
        scheme=scheme,
        show_legend=not args.no_legend,
        show_consensus=not args.no_consensus,
        consensus_full_line=args.consensus_full_line,
        show_ticks=args.show_ticks,
        title=args.title,
        style=args.style,
        char_width_scale=args.char_width_scale,
        enable_group_gap=(not args.no_group_gap),
        group_every=args.group_every,
        group_gap_px=args.group_gap,
        panel=args.panel,
        panel_fill=args.panel_fill,
        panel_stroke=args.panel_stroke,
        font_family=args.font_family,
        font_embed_path=(args.embed_font or None),
    )
    svg = render_alignment_svg(aln.names, aln.seqs, opt)
    Path(args.out).write_text(svg, encoding="utf-8")
    print(f"已写出: {args.out}")
    # 默认同时导出 PNG：未提供 --png 时，使用与 SVG 同名的 .png
    png_out = args.png or str(Path(args.out).with_suffix('.png'))
    if png_out:
        # 使用与 SVG 相同的参数生成 PNG（仅 text 风格、panel 受支持）
        save_alignment_png(
            png_out,
            aln.names,
            aln.seqs,
            scheme,
            line_length=args.line_length,
            scale=max(2, int(args.font_size/8)),
            with_panel=args.panel,
            show_ticks=args.show_ticks,
        )
        print(f"已写出: {png_out}")


if __name__ == "__main__":
    main()
