from __future__ import annotations

import base64
from pathlib import Path
import sys, os

# 确保可以从项目根目录导入本地包
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from seqviz.colors import SCHEMES, get_scheme, merge_custom_colors
from seqviz.parse import parse_alignment, parse_alignment_text
from seqviz.render_svg import RenderOptions, render_alignment_svg


def _load_text_from_upload(uploaded) -> str | None:
    if not uploaded:
        return None
    data = uploaded.getvalue()
    try:
        return data.decode("utf-8")
    except Exception:
        return data.decode("latin-1", errors="ignore")


def _rerun():
    # 兼容 Streamlit 新旧版本的重载 API
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()


def render_controls():
    st.sidebar.header("参数设置")
    title = st.sidebar.text_input("标题", value="Protein alignment")
    options = sorted(SCHEMES.keys())
    default_idx = options.index("rasmol-shapely") if "rasmol-shapely" in options else 0
    scheme_key = st.sidebar.selectbox("配色方案", options=options, index=default_idx)
    # 可视化配色预览
    with st.sidebar.expander("配色预览", expanded=True):
        _render_scheme_swatch(scheme_key)
    line_length = st.sidebar.number_input("每行字符数", min_value=20, max_value=200, value=100, step=10)
    font_size = st.sidebar.number_input("字体大小", min_value=10, max_value=36, value=16, step=1)
    char_width_scale = st.sidebar.slider("字符间距（前进系数）", min_value=0.6, max_value=1.0, value=0.82, step=0.01)
    row_height_scale = st.sidebar.slider("行距（行高系数）", min_value=1.1, max_value=2.0, value=1.35, step=0.01)
    block_gap_scale = st.sidebar.slider("块间距（行高倍数）", min_value=0.0, max_value=1.0, value=0.30, step=0.01)
    st.sidebar.markdown("---")
    enable_group_gap = st.sidebar.checkbox("启用列分组空隙", value=True)
    group_every = st.sidebar.number_input("每多少列插入空隙", min_value=5, max_value=50, value=10, step=1)
    group_gap_px = st.sidebar.slider("分组空隙像素", min_value=0.0, max_value=20.0, value=6.0, step=0.5)
    panel = st.sidebar.checkbox("显示外框", value=True)
    show_consensus = st.sidebar.checkbox("显示共识行", value=True)
    consensus_full = st.sidebar.checkbox("共识整行星号", value=False)
    show_ticks = st.sidebar.checkbox("显示行内刻度数字(每10位)", value=False)
    style = st.sidebar.selectbox("风格", options=["text", "block"], index=0)
    font_family = st.sidebar.text_input("字体族", value="DejaVu Sans Mono, monospace")
    embed_font = st.sidebar.text_input("嵌入字体TTF路径", value="fonts/DejaVuSansMono.ttf")
    st.sidebar.markdown("---")
    st.sidebar.subheader("导出背景")
    export_transparent = st.sidebar.checkbox("PNG/SVG 导出透明背景", value=False)
    export_bg_color = st.sidebar.color_picker("导出背景色", value="#ffffff")

    return dict(
        title=title,
        scheme_key=scheme_key,
        line_length=int(line_length),
        font_size=int(font_size),
        char_width_scale=float(char_width_scale),
        row_height_scale=float(row_height_scale),
        block_gap_scale=float(block_gap_scale),
        enable_group_gap=bool(enable_group_gap),
        group_every=int(group_every),
        group_gap_px=float(group_gap_px),
        panel=panel,
        show_consensus=show_consensus,
        consensus_full=consensus_full,
        show_ticks=show_ticks,
        style=style,
        font_family=font_family,
        embed_font=embed_font if embed_font.strip() else None,
        preview_bg="#ffffff",
        export_transparent=export_transparent,
        export_bg_color=export_bg_color,
    )


def svg_download_button(svg_text: str, filename: str):
    st.download_button("下载SVG", data=svg_text.encode("utf-8"), file_name=filename, mime="image/svg+xml")


def svg_html_with_png_export(preview_svg_text: str, export_svg_text: str, png_filename: str, export_bg: str | None):
    # 直接在浏览器里把 SVG 转成 PNG 并触发下载
    # 使用纯原生 JS，不引入外部依赖
    b64_svg = base64.b64encode(preview_svg_text.encode("utf-8")).decode("ascii")
    b64_svg_export = base64.b64encode(export_svg_text.encode("utf-8")).decode("ascii")
    html = f"""
    <style>
      #scrollWrap {{ overflow-x: auto; overflow-y: hidden; background:#ffffff; border:1px solid #DDD; padding:8px; -webkit-overflow-scrolling: touch; }}
      #svgContainer {{ display:inline-block; background:#ffffff; }}
      
    </style>
    <div id="scrollWrap">
      <div id="svgContainer">{preview_svg_text}</div>
    </div>
    <div style="margin-top:8px; display:flex; justify-content:flex-end;">
      <button onclick="(function(){{
        var preview = document.querySelector('#svgContainer svg');
        var img = new Image();
        img.onload = function() {{
          var canvas = document.createElement('canvas');
          canvas.width = preview.width.baseVal.value || preview.getBoundingClientRect().width;
          canvas.height = preview.height.baseVal.value || preview.getBoundingClientRect().height;
          var ctx = canvas.getContext('2d');
          var bgColor = __BG__;
          if (bgColor) {{ ctx.fillStyle = bgColor; ctx.fillRect(0,0,canvas.width,canvas.height); }}
          ctx.drawImage(img, 0, 0);
          var url = canvas.toDataURL('image/png');
          var a = document.createElement('a');
          a.href = url;
          a.download = '{png_filename}';
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
        }};
        img.src = 'data:image/svg+xml;base64,{b64_svg_export}';
      }})()">导出PNG</button>
    </div>
    <script></script>
    </div>
    """
    bg_js = 'null' if (export_bg is None) else f'"{export_bg}"'
    st.components.v1.html(html.replace("__BG__", bg_js), height=740, scrolling=True)


def load_example() -> str:
    p = Path("examples/aligned.fasta")
    return p.read_text(encoding="utf-8") if p.exists() else ">Seq1\nMKT\n>Seq2\nMKT\n"


def _render_scheme_swatch(key: str):
    m = SCHEMES[key]()
    order = list("ACDEFGHIKLMNPQRSTVWY")
    spans = []
    for aa in order:
        color = m.get(aa, "#666")
        spans.append(f"<span style='color:{color};font-family:monospace;font-size:18px;margin-right:4px'>{aa}</span>")
    st.markdown("""<div style='line-height:1.8;background:#fff;border:1px solid #ddd;padding:6px'>""" + "".join(spans) + "</div>", unsafe_allow_html=True)


def main():
    st.set_page_config(page_title="Protein Alignment Viz", layout="wide")
    st.title("蛋白序列配色渲染 (SVG/PNG)")

    cfg = render_controls()

    # 采用两个折叠面板，生成后自动切到预览（预览展开，输入折叠）
    ready = st.session_state.get("ready", False)
    with st.expander("上传/粘贴输入", expanded=not ready):
        up = st.file_uploader("上传 OGAaln-fasta.txt / FASTA / CLUSTAL 对齐文件", type=["txt", "aln", "fasta", "fa"], accept_multiple_files=False)
        text = _load_text_from_upload(up)
        st.markdown("或直接粘贴对齐后的序列（FASTA/CLUSTAL）")
        text_area = st.text_area("粘贴区", value=(text or load_example()), height=250)
        if st.button("生成图像", type="primary"):
            st.session_state["input_text"] = text_area
            st.session_state["cfg"] = cfg
            st.session_state["ready"] = True
            _rerun()

    with st.expander("预览与导出", expanded=ready):
        if st.session_state.get("ready"):
            text = st.session_state.get("input_text", "")
            try:
                aln = parse_alignment_text(text)
            except Exception as e:
                st.error(f"解析失败: {e}")
                return

            scheme = get_scheme(cfg["scheme_key"])  # 可进一步暴露自定义 JSON
            # 预览（白底）
            opt_preview = RenderOptions(
                line_length=cfg["line_length"],
                font_size=cfg["font_size"],
                row_height_scale=cfg["row_height_scale"],
                block_gap_scale=cfg["block_gap_scale"],
                scheme=scheme,
                show_legend=False,
                show_consensus=cfg["show_consensus"],
                consensus_full_line=cfg["consensus_full"],
                title=cfg["title"],
                style=cfg["style"],
                char_width_scale=cfg["char_width_scale"],
                enable_group_gap=cfg["enable_group_gap"],
                group_every=cfg["group_every"],
                group_gap_px=cfg["group_gap_px"],
                panel=cfg["panel"],
                font_family=cfg["font_family"],
                font_embed_path=cfg["embed_font"],
                bg_color=cfg["preview_bg"],
            )
            # 兼容旧版本：动态注入 show_ticks 属性
            try:
                setattr(opt_preview, "show_ticks", cfg.get("show_ticks", False))
            except Exception:
                pass
            svg_preview = render_alignment_svg(aln.names, aln.seqs, opt_preview)

            # 导出（可透明/可定义颜色）
            export_bg = None if cfg["export_transparent"] else cfg["export_bg_color"]
            opt_export = opt_preview
            opt_export = RenderOptions(
                line_length=opt_preview.line_length,
                font_size=opt_preview.font_size,
                row_height_scale=opt_preview.row_height_scale,
                block_gap_scale=opt_preview.block_gap_scale,
                scheme=scheme,
                show_legend=opt_preview.show_legend,
                show_consensus=opt_preview.show_consensus,
                consensus_full_line=opt_preview.consensus_full_line,
                title=opt_preview.title,
                style=opt_preview.style,
                char_width_scale=opt_preview.char_width_scale,
                enable_group_gap=opt_preview.enable_group_gap,
                group_every=opt_preview.group_every,
                group_gap_px=opt_preview.group_gap_px,
                panel=opt_preview.panel,
                font_family=opt_preview.font_family,
                font_embed_path=opt_preview.font_embed_path,
                bg_color=export_bg,
            )
            try:
                setattr(opt_export, "show_ticks", getattr(opt_preview, "show_ticks", False))
            except Exception:
                pass
            svg_export = render_alignment_svg(aln.names, aln.seqs, opt_export)

            st.success("已生成 SVG。下面可预览、下载或导出 PNG。")
            col1, col2 = st.columns(2)
            with col1:
                svg_download_button(svg_export, "alignment.svg")
            with col2:
                st.caption("浏览器本地导出，不依赖服务器外部工具")
            svg_html_with_png_export(svg_preview, svg_export, "alignment.png", export_bg)
        else:
            st.info("请在'上传/粘贴输入'页上传或粘贴后点击'生成图像'")


if __name__ == "__main__":
    main()
