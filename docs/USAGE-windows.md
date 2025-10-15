# 使用说明（Windows）

本文档说明如何在 Windows 上使用本项目的 CLI 与 WebUI。所有命令均使用 `uv` 运行，避免全局安装。

## 先决条件

- 安装 `uv`（可通过 Scoop/winget 或官方安装脚本）
- 使用 PowerShell 或 Windows Terminal

## CLI 渲染（SVG + PNG）

```powershell
# 在项目根目录执行
$env:UV_CACHE_DIR=".uv_cache"
uv run -m seqviz --help

# 渲染（默认 Shapely 配色、每行100、自动导出同名PNG）
uv run -m seqviz "OGAaln-fasta.txt" -o "OGA.svg" --style text --panel
```

常用参数：
- `--line-length 100` 每行字符数
- `--font-size 16` 字号
- `--char-width-scale 0.82` 字符间距
- `--no-group-gap` 关闭列分组空隙
- `--show-ticks` 显示行内刻度数字

## WebUI（浏览器端可导出 PNG）

```powershell
$env:UV_CACHE_DIR=".uv_cache"
uv run --with streamlit `
  streamlit run webui/app.py `
  --server.port 8501 --server.address 0.0.0.0 `
  --server.headless true --browser.gatherUsageStats false
```

打开浏览器访问 `http://localhost:8501`：
- 上传对齐文件或粘贴序列
- 侧栏调参，预览白底，导出 PNG 可透明或指定背景色

## 字体与一致性

- 默认嵌入 `DejaVu Sans Mono`，确保跨平台一致显示（SVG 内嵌）。
- 如需系统字体显示，可在 WebUI 侧栏清空“嵌入字体”路径。

