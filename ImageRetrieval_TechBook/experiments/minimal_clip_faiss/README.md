# minimal_clip_faiss

这是第 13 章对应的最小图片检索实验项目。目标是跑通一个可复现 baseline：

1. 读取 `manifest.csv`、`queries.csv`、`relevance.csv`。
2. 使用 OpenCLIP 抽取图片和文本向量。
3. 构建 FAISS Flat 或 HNSW 索引。
4. 执行检索并输出 Top-K 结果。
5. 计算 Recall@K、nDCG@10、平均延迟和 P95。
6. 生成错误案例报告。

## 目录

```text
experiments/minimal_clip_faiss/
  configs/baseline.yaml
  data/
    manifest.csv
    queries.csv
    relevance.csv
  outputs/
    embeddings/
    indexes/
    runs/
    reports/
  src/
    make_demo_data.py
    encode_images.py
    encode_queries.py
    build_faiss.py
    search.py
    evaluate.py
    analyze_errors.py
```

## 环境

建议在独立虚拟环境中安装依赖：

```powershell
cd ImageRetrieval_TechBook\experiments\minimal_clip_faiss
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果你的机器没有 GPU，可以直接使用默认 CPU 配置。OpenCLIP 首次运行会下载模型权重。

## Demo 数据

没有真实图片时，可以先生成几张玩具图片和 CSV：

```powershell
python src\make_demo_data.py --config configs\baseline.yaml
```

这一步会写入：

- `data/images/`
- `data/query_images/`
- `data/manifest.csv`
- `data/queries.csv`
- `data/relevance.csv`

## 完整流程

逐条运行，方便定位问题：

```powershell
python src\encode_images.py --config configs\baseline.yaml
python src\encode_queries.py --config configs\baseline.yaml
python src\build_faiss.py --config configs\baseline.yaml --index-type flat
python src\search.py --config configs\baseline.yaml --run-name demo_flat
python src\evaluate.py --config configs\baseline.yaml --run-name demo_flat
python src\analyze_errors.py --config configs\baseline.yaml --run-name demo_flat
```

HNSW baseline：

```powershell
python src\build_faiss.py --config configs\baseline.yaml --index-type hnsw
python src\search.py --config configs\baseline.yaml --run-name demo_hnsw
python src\evaluate.py --config configs\baseline.yaml --run-name demo_hnsw
python src\analyze_errors.py --config configs\baseline.yaml --run-name demo_hnsw
```

## 替换为你的数据

把图片放在任意目录，然后编辑 `data/manifest.csv`：

```csv
image_id,path,caption,category,source,updated_at
img_000001,data/images/000001.jpg,red running shoe,shoe,demo,2026-05-04
```

编辑 `data/queries.csv`：

```csv
query_id,query_type,text,image_path
q_0001,text,red running shoe,
q_0002,image,,data/query_images/query_sofa.jpg
q_0003,composed,make it light gray,data/query_images/query_sofa.jpg
```

编辑 `data/relevance.csv`：

```csv
query_id,image_id,grade
q_0001,img_000001,2
```

`grade > 0` 会被当作相关样本，`grade=2` 会在 nDCG 中获得更高增益。

## 主要输出

- `outputs/embeddings/image_vectors.npy`
- `outputs/embeddings/query_vectors.npy`
- `outputs/indexes/faiss.index`
- `outputs/runs/<run_name>/results.jsonl`
- `outputs/runs/<run_name>/metrics.json`
- `outputs/reports/<run_name>/summary.md`
- `outputs/reports/<run_name>/bad_cases.csv`

## 注意

- 默认使用归一化向量和 `IndexFlatIP`，即用内积近似余弦相似度。
- HNSW 参数在 `configs/baseline.yaml` 中调整。
- 组合查询第一版采用“图像向量和文本向量平均后归一化”的 baseline，只用于建立可比较起点。
