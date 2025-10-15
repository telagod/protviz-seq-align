# 使用说明（Linux）

本文档说明如何在 Linux 上使用本项目的 CLI 与 WebUI。所有命令均使用 `uv` 运行，避免全局安装。

## 先决条件

- 已安装 `uv`（Python 包与虚拟环境管理）：https://github.com/astral-sh/uv
- 可访问本项目代码目录

## CLI 渲染（SVG + PNG）

```bash
# 查看帮助
env UV_CACHE_DIR=.uv_cache uv run -m seqviz --help

# 渲染对齐 FASTA/CLUSTAL（默认 Shapely 配色、每行100、自动导出同名PNG）
env UV_CACHE_DIR=.uv_cache uv run -m seqviz OGAaln-fasta.txt -o OGA.svg --style text --panel

# 需要导出透明底或特定底色：使用 WebUI 或手工传参（SVG 背景仅在 WebUI控制）
```

常用参数：
- `--line-length 100` 每行字符数
- `--font-size 16` 字号
- `--char-width-scale 0.82` 字符间距
- `--no-group-gap` 关闭列分组空隙
- `--show-ticks` 显示行内刻度数字

## WebUI（浏览器端可导出 PNG）

```bash
env UV_CACHE_DIR=.uv_cache uv run --with streamlit \
  streamlit run webui/app.py \
  --server.port 8501 --server.address 0.0.0.0 \
  --server.headless true --browser.gatherUsageStats false
```

打开浏览器访问 `http://localhost:8501`：
- 上传 `OGAaln-fasta.txt` 或粘贴对齐 FASTA/CLUSTAL
- 侧栏调参（配色、行宽、字号、字距、列分组空隙、是否显示星号/刻度等）
- 预览区下载 SVG 或一键导出 PNG（前端转换，无需额外依赖）

## 字体与一致性

- 默认使用 `DejaVu Sans Mono` 并内嵌到 SVG，确保跨平台一致显示。
- 字体文件：`fonts/DejaVuSansMono.ttf`（来自官方 2.37 版本）。

## 建议与常见问题

- 对齐文件必须为 MSA 结果（长度一致，包含 `-`）。
- 高质量位图建议：从生成的 SVG 在 Inkscape/AI 中以目标 DPI 导出。

