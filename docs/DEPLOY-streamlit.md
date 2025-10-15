# 在 Streamlit Community Cloud 发布 WebUI

本项目提供基于 Streamlit 的 WebUI（`webui/app.py`）。下面是在 Streamlit Community Cloud 上发布的最简流程。

## 1. 准备 GitHub 仓库

- 将本项目推送到 GitHub（建议公开仓库，便于一键部署）。
- 确认仓库包含：
  - `webui/app.py`（主应用）
  - `seqviz/` 源码目录
  - `fonts/DejaVuSansMono.ttf`（嵌入字体，确保跨平台一致显示）
  - `requirements.txt`（已包含 `streamlit`）
  - `README.md`、`docs/`、`.gitignore`

## 2. 在 Streamlit Cloud 建立应用

1. 访问 https://share.streamlit.io 并登录（GitHub 账号）。
2. New app → 选择刚才的 GitHub 仓库与分支。
3. Main file path 填写：`webui/app.py`
4.（可选）Python 版本：选择 3.11 或更高（推荐，兼容联合类型语法）。
5. Deploy。

首次部署会自动安装 `requirements.txt` 中的依赖并启动应用。完成后即可获得公网可访问的 URL。

## 3. 运行与使用

- 页面加载后，在“上传/粘贴输入”折叠面板上传对齐文件或粘贴对齐序列，点击“生成图像”。
- “预览与导出”面板中可下载 SVG 或一键导出 PNG（浏览器本地转换，支持透明/指定底色）。
- 侧栏可调整配色、每行字符、字号、字距、列分组空隙、面板外框、共识行、整行星号、刻度数字等。

## 4. 常见问题

- 字体不一致：本项目已内嵌 `fonts/DejaVuSansMono.ttf` 到 SVG，发布后也保持一致。
- 依赖安装失败：确保仓库根目录存在 `requirements.txt`；如有网络问题，可在 Cloud 的日志查看详情并重试。
- Python 版本：若遇到语法不兼容，请在 Deploy 设置中选择 Python 3.11+。

