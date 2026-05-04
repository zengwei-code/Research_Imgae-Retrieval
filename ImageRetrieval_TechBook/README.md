# 图片检索：算法、模型与工程实践

这是一个基于 `zhbook` 的中文技术书项目，定位为“算法、模型、评测、工程系统”均衡的图片检索参考书。第一版完成全书骨架、三级详纲、关键样章、资料地图和参考文献库。

## 项目结构

- `main.tex`：书稿入口。
- `chapters/`：14 章正文。
- `frontmatter/`：前言、符号表、术语表、后记。
- `appendices/`：阅读顺序、论文阅读模板、工程 checklist、索引说明。
- `figures/`：TikZ 流程图和技术图。
- `reference.bib`：论文、数据集、官方文档引用，使用 BibTeX。
- `experiments/minimal_clip_faiss/`：第 13 章对应的最小 OpenCLIP + FAISS 实验项目。
- `tools/`：项目内 `zhmakeindex.exe`。
- `scripts/`：Windows 编译脚本。
- `PLAN.md`：写作计划和进度。
- `SOURCE_MAP.md`：资料地图。

## 编译命令

在 `ImageRetrieval_TechBook/` 目录运行：

```powershell
xelatex main
bibtex main
makeindex main
tools\zhmakeindex.exe main
xelatex main
xelatex main
```

也可以运行：

```powershell
.\scripts\build.ps1
```

或：

```cmd
scripts\build.bat
```

## 说明

- 模板来自仓库中的 `zhbook/`，本项目只复制必要文件，不修改原模板。
- 参考文献使用 `gbt7714-numerical.bst`，TeX Live 2026 已能找到该样式。
- 中文索引使用项目内便携版 `tools\zhmakeindex.exe`，不会写入全局 TeX Live 目录。
- 当前版本已经包含第 13 章对应的最小实验项目。模型依赖和数据生成命令见 `experiments/minimal_clip_faiss/README.md`。
