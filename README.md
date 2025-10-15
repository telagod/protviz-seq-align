# Protein Alignment Color SVG (protviz)

[![CI](https://github.com/telagod/protviz-seq-align/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/telagod/protviz-seq-align/actions/workflows/ci.yml)
[![Streamlit App](https://img.shields.io/badge/Streamlit-Open%20App-brightgreen?logo=streamlit)](https://protviz-seq-align.streamlit.app/)

![Demo alignment PNG](assets/OGA_demo.png)

一个极简、可复现的序列配色渲染工具：读取对齐后的蛋白质序列（FASTA 或 CLUSTAL），
按氨基酸类别上色并导出 SVG，适用于研究生论文配图。

不依赖第三方渲染库，纯 Python 生成 SVG；可与 `uv` 一起使用。已内置 CLI 与 Streamlit WebUI，默认使用 RasMol Shapely 精确配色，支持 PNG/SVG 导出（PNG 在浏览器端生成）。

## 快速开始（使用 uv）

```bash
# 进入项目根目录后
uv run -m seqviz --help

# 渲染对齐的 FASTA/CLUSTAL（默认 Shapely 配色，每行100个、彩色字体、带外框）
uv run -m seqviz examples/aligned.fasta -o out_text.svg --style text --line-length 100 --char-width-scale 0.80 --panel --scheme rasmol-shapely --title "Shapely (text)"
uv run -m seqviz examples/aligned.fasta -o out_block.svg --style block --line-length 100 --scheme rasmol-shapely --title "Shapely (block)"
```

注意：输入必须是 **已经对齐** 的序列（所有序列长度一致，包含 `-` gap）。
如果只有未对齐的原始序列，请先用 MSA 工具（如 Clustal/Omega/MUSCLE）获得对齐结果后再渲染。

## 主要参数（CLI）

- `input`：对齐后的 FASTA 或 CLUSTAL `.aln`
- `-o/--out`：输出 SVG 路径，默认 `output.svg`
- `--scheme`：配色方案（默认 `rasmol-shapely`）：
  - `clustal`（简化 ClustalX 分类色）
  - `hydropathy-unique`（基于 Kyte–Doolittle 疏水性，20 个字母各自固定颜色，越疏水越绿，越亲水越蓝）
  - `pymol-color-h`（PyMOL 的 color_h 风格；按你提供的 RGB 值逐字分配固定色）
  - `rasmol-shapely`（RasMol 的 Shapely 分组色：DE 红、CM 黄、KR 蓝、ST 橙、FY 中蓝、NQ 青、G 浅灰、LVI 绿、A 深灰、W 粉、H 淡蓝）
- `--style`：`text`（彩色文字）或 `block`（彩色底块+文字），默认 `text`
- `--char-width-scale`：字符前进距离（默认 0.80）。若字母过挤/重叠，调大到 0.82~0.85；若间距过大，调小。
- `--font-family`：SVG 等宽字体族，默认 `Courier New, monospace`。推荐：`DejaVu Sans Mono, monospace`（Linux）、`Consolas, monospace`（Windows）、`Menlo, monospace`（macOS）。
- `--panel`/`--panel-fill`/`--panel-stroke`：为每个对齐块加浅色背景与边框，使效果更接近论文截图（不会给单个字母上底色）。
- `--color-json`：提供自定义颜色映射 JSON（键为氨基酸字母）。
- `--line-length`：每行字符数（默认 100）
- `--font-size`：字体大小（默认 14）
- `--no-legend`：不显示图例
- `--no-consensus`：不显示共识行（全一致列标 `*`）。一致性的判定为：该列所有序列均为非 gap 且字母完全一致。
- `--consensus-full-line`：将共识行渲染为整行连续 `*`，确保完全覆盖并与上方序列逐字对齐（不区分一致性）。
- `--show-ticks`：显示行内刻度数字（每10位），默认不显示
- `--title`：可选标题

## 配色方案（简化版）

- Hydrophobic: A V I L M F W Y → 绿色
- Polar: S T N Q C → 青色
- Negative: D E → 红色
- Positive: K R H → 紫色
- G: 橙色；P: 黄橄榄；Gap `-`：灰色

## 示例

示例输入见 `examples/aligned.fasta`。运行上方命令可生成 `out.svg`。

## WebUI（Streamlit）

- 启动：
  - `env UV_CACHE_DIR=.uv_cache uv run --with streamlit streamlit run webui/app.py --server.port 8501 --server.address 0.0.0.0 --server.headless true --browser.gatherUsageStats false`
- 使用：浏览器打开 `http://localhost:8501`（或线上应用 [protviz-seq-align.streamlit.app](https://protviz-seq-align.streamlit.app/)），上传对齐文件或粘贴序列；侧栏可设置配色、每行字符数、字号、字距、列分组空隙、面板外框、共识行、整行星号、是否显示行内刻度，字体族与嵌入 TTF。预览白底；导出 PNG 可透明或指定底色。

## 平台说明

- Linux：见 `docs/USAGE-linux.md`
- Windows：见 `docs/USAGE-windows.md`
- Streamlit Cloud：见 `docs/DEPLOY-streamlit.md`

## 发布到 GitHub 的建议

- 已提供 `.gitignore`，忽略 `.uv_cache/`、`.venv/`、生成的 `.svg/.png` 等。
- 字体 `fonts/DejaVuSansMono.ttf` 来源于 DejaVu Fonts 2.37（许可参考其官方仓库）。
- 已内置最小 CI：`.github/workflows/ci.yml` 会在推送/PR 时运行 CLI 生成一份演示图并作为 artifact 上传。

## 设计原则

- KISS/YAGNI：仅做当前所需的渲染，输出 SVG 便于后期在 AI、Illustrator 继续微调。
- DRY：配色集中在 `seqviz/colors.py`，渲染集中在 `seqviz/render_svg.py`。
- SOLID：解析与渲染分离，便于扩展新的输入格式和配色方案。
