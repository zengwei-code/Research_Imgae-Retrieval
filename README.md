# 图片检索：算法、模型与工程实践

这是一个中文图片检索技术书项目，内容围绕图片检索的算法基础、深度模型、多模态检索、向量索引、工程系统和最小实践路线展开。

仓库发布时只需要保留：

```text
README.md
ImageRetrieval_TechBook/
```

其它本地参考资料、模板试验目录和临时文件不属于发布内容。

## 项目内容

`ImageRetrieval_TechBook/` 是书稿主体，包含：

- `main.tex`：LaTeX 主入口。
- `chapters/`：14 章正文。
- `frontmatter/`：前言、术语表、符号表和后记。
- `appendices/`：阅读顺序、论文阅读模板、工程 checklist 和索引说明。
- `figures/`：书中图示。
- `reference.bib`：论文、数据集和官方资料引用。
- `SOURCE_MAP.md`：资料地图。
- `PLAN.md`：写作计划和进度记录。
- `experiments/minimal_clip_faiss/`：第 13 章对应的最小 OpenCLIP + FAISS 图片检索实验。
- `scripts/`：Windows 编译脚本。
- `tools/`：项目内中文索引工具。

## 全书结构

| 部分 | 章节 | 当前状态 |
| --- | --- | --- |
| 总览 | 第 1 章 导论 | 样章正文 |
| 基础 | 第 2 章 表示学习基础 | 样章正文 |
| 基础 | 第 3 章 检索建模与评价 | 成稿 v1 |
| 算法 | 第 4 章 传统 CBIR 与局部特征 | 成稿 v1 |
| 算法 | 第 5 章 深度图搜图与实例检索 | 成稿 v1 |
| 模型 | 第 6 章 文搜图与视觉语言预训练 | 成稿 v1 |
| 模型 | 第 7 章 图文组合检索 | 成稿 v1 |
| 模型 | 第 8 章 多模态统一检索 | 成稿 v1 |
| 工程 | 第 9 章 ANN 与向量索引 | 样章正文 |
| 工程 | 第 10 章 工程系统架构 | 成稿 v1 |
| 工程 | 第 11 章 排序、融合与反馈 | 详纲 |
| 实验 | 第 12 章 数据集、基准与实验设计 | 详纲 |
| 实践 | 第 13 章 最小实践路线 | 成稿 v1 |
| 研究 | 第 14 章 研究路线图 | 详纲 |

## 编译书稿

进入书稿目录：

```powershell
cd ImageRetrieval_TechBook
```

推荐直接运行脚本：

```powershell
.\scripts\build.ps1
```

也可以使用批处理：

```cmd
scripts\build.bat
```

手动编译流程如下：

```powershell
xelatex main
bibtex main
makeindex main
tools\zhmakeindex.exe main
xelatex main
xelatex main
```

编译完成后会生成 `main.pdf`。

## 最小实验

第 13 章配套了一个最小图片检索实验项目：

```text
ImageRetrieval_TechBook/experiments/minimal_clip_faiss/
```

它用于跑通一个基础 baseline：

1. 读取图片清单、查询文件和相关性标注。
2. 使用 OpenCLIP 抽取图片向量和文本向量。
3. 使用 FAISS 构建 Flat 或 HNSW 索引。
4. 输出 Top-K 检索结果。
5. 计算 Recall@K、nDCG@10、平均延迟和 P95。
6. 生成错误案例报告。

实验环境：

```powershell
cd ImageRetrieval_TechBook\experiments\minimal_clip_faiss
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

生成 demo 数据并运行完整流程：

```powershell
python src\make_demo_data.py --config configs\baseline.yaml
python src\encode_images.py --config configs\baseline.yaml
python src\encode_queries.py --config configs\baseline.yaml
python src\build_faiss.py --config configs\baseline.yaml --index-type flat
python src\search.py --config configs\baseline.yaml --run-name demo_flat
python src\evaluate.py --config configs\baseline.yaml --run-name demo_flat
python src\analyze_errors.py --config configs\baseline.yaml --run-name demo_flat
```

更详细说明见 `ImageRetrieval_TechBook/experiments/minimal_clip_faiss/README.md`。

## 环境说明

- 书稿使用 XeLaTeX 编译。
- 中文书籍模板基于 `zhbook`。
- 参考文献使用 BibTeX 和 `gbt7714-numerical` 样式。
- 中文索引使用项目内 `tools/zhmakeindex.exe`。
- 实验代码建议使用独立 Python 虚拟环境。

## 当前重点

后续写作优先级：

1. 扩展第 11、12 章，补完排序融合、反馈闭环、数据集和实验设计。
2. 扩展第 1、2、9、14 章，把样章和详纲统一到成稿 v1。
3. 补充失败案例图、实验 checklist、章节间交叉引用和术语索引。
4. 做一次全书排版整理。
5. 为最小实验增加参数扫描脚本和真实数据集接入说明。

## License

本项目使用 MIT License。详见 `ImageRetrieval_TechBook/LICENSE`。
