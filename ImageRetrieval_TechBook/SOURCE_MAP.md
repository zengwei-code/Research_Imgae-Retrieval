# 图片检索资料地图

## 传统 CBIR 与实例检索

- SIFT：局部关键点和尺度不变描述子。
- Video Google：把视觉词袋、倒排表和文本检索式 TF-IDF 引入对象检索。
- BoW：从局部描述子到视觉词频向量，是理解图片倒排索引的入口。
- 空间验证、Hamming embedding、查询扩展：传统实例检索提升精度的关键模块，适合和现代 rerank 对照阅读。
- VLAD、Fisher Vector、Product Quantization：传统图片检索的聚合、压缩和快速距离估计路线。
- R-MAC、NetVLAD、DELF、DELG、DOLG：深度图搜图和实例检索代表路线，分别强调区域聚合、可微 VLAD、注意力局部特征、全局局部统一和正交融合。
- ROxford/RParis、Google Landmarks v2：实例检索和地标检索评测基准。
- 第 4 章重点解释“为什么传统方法仍有工程价值”；第 5 章重点解释“实例检索为什么不能直接等同于通用文搜图”。

## 文搜图与视觉语言模型

- CLIP：大规模图文对比学习，通用文搜图 baseline。
- ALIGN：噪声 web 图文数据和规模化训练。
- BLIP/BLIP-2：视觉语言理解和生成统一。
- OpenCLIP/LAION：开源复现、数据规模和模型族。
- SigLIP/SigLIP 2：sigmoid loss、多语言、多分辨率和密集视觉特征。

## 图文组合和统一检索

- TIRG/Compositional Learning：参考图和文本修改如何融合为组合查询向量，是第 7 章的基础方法线。
- FashionIQ：时尚商品的参考图加文本反馈检索，适合观察细粒度属性修改。
- CIRR：开放域组合图片检索，适合观察目标图和语义相近干扰图之间的区分。
- CLIP-based CIR：把 CLIP 图文空间用于组合检索，需要警惕简单向量相加无法稳定表达保留项和修改项。
- A Comprehensive Survey on Composed Image Retrieval：2025 年组合图片检索综述，适合作为第 7 章扩写入口。
- UNITER、ViLBERT、LXMERT、FLAVA、CoCa：统一视觉语言表示、跨模态交互和对比/生成结合的模型背景。
- M-BEIR/UniIR：多模态检索任务统一和通用 retriever，是第 8 章理解统一任务接口和跨任务评测的核心入口。
- 统一检索对象 schema：需要同时覆盖对象 ID、模态类型、内容指针、文本字段、向量字段、元数据、权限和版本。

## ANN 与工程系统

- FAISS：向量索引、GPU 检索、IVF、PQ、HNSW。
- FAISS index factory：用字符串描述组合索引，适合记录实验配置和工程参数。
- HNSW：图索引近似最近邻搜索。
- DiskANN：磁盘规模向量检索。
- ScaNN：各向异性向量量化和大规模推理加速。
- Milvus、Qdrant、Elasticsearch、Vespa、pgvector：不同工程形态下的向量检索工具。
- Qdrant Search、Milvus Filtered Search、Elasticsearch kNN：过滤检索和向量服务化的官方资料。

## 数据集与评测

- MS COCO、Flickr30k：图文检索基准。
- ROxford/RParis、Google Landmarks v2：实例检索和地标检索。
- FashionIQ、CIRR：组合检索。
- M-BEIR：统一多模态检索。
- Recall@K、mAP、nDCG：主要离线指标。
- P95/P99、吞吐、索引大小、构建时间：主要工程指标。
- 评测表应同时记录模型、向量维度、索引类型、索引参数、效果指标、延迟、内存和构建时间。
- `experiments/minimal_clip_faiss/`：本书第 13 章的最小可运行 baseline，覆盖 OpenCLIP embedding、FAISS Flat/HNSW、Recall@K、nDCG 和错误案例报告。
