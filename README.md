# 小说知识库构建项目

## 项目概述

本项目用于构建高质量的RAG知识库，专门针对小说、人物小传等文学内容。

**核心特点：**
- ✅ 不去重：保留所有内容，每个人物/章节都是独立的
- ✅ 不过滤敏感词：保持文学内容完整性
- ✅ 基于剧情结构分块：按章节、段落、语义分割

---

## 项目结构

```
/home/z/my-project/
├── novel_processor/
│   ├── config/
│   │   └── novel_cleaning_config.yaml   # Data-Juicer配置文件
│   └── scripts/
│       ├── novel_processor.py           # 小说清洗脚本
│       └── knowledge_base_builder.py    # 知识库构建脚本
│
├── download/
│   ├── novels/
│   │   └── novel.txt                    # 原始小说文件
│   ├── cleaned_novels/
│   │   ├── novel_cleaned.txt            # 清洗后的文本
│   │   ├── novel_chapters.jsonl         # 章节数据
│   │   └── novel_metadata.json          # 元数据
│   └── knowledge_base/
│       ├── chunks_chapter.jsonl         # 章节级文本块
│       ├── chunks_semantic.jsonl        # 语义级文本块
│       ├── chunks_paragraph.jsonl       # 段落级文本块
│       └── knowledge_base_stats.json    # 统计信息
│
└── venv/                                # Python虚拟环境
```

---

## 处理结果

### 小说信息
- **小说名称**: 召唤万岁
- **总章节数**: 1,399 章
- **总字数**: 3,312,080 字

### 知识库统计

| 分块模式 | 文本块数量 | 总字数 | 说明 |
|---------|-----------|--------|------|
| chapter | 1,399 | 3,312,080 | 以章节为单位，保持完整剧情 |
| semantic | 7,593 | 3,308,393 | 语义分割，约500字/块 |
| paragraph | 1,401 | 3,312,031 | 按段落分割 |

---

## 使用方法

### 1. 环境准备

```bash
# 创建虚拟环境
cd /home/z/my-project
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install py-data-juicer
```

### 2. 处理小说

```bash
# 运行小说清洗脚本
cd /home/z/my-project/novel_processor/scripts
python3 novel_processor.py

# 构建知识库
python3 knowledge_base_builder.py
```

### 3. Data-Juicer配置说明

配置文件位于: `/home/z/my-project/novel_processor/config/novel_cleaning_config.yaml`

**关键配置：**
```yaml
process:
  # ✅ 保留：基础清洗
  - fix_unicode_mapper:              # 修复编码问题
  - clean_html_mapper:               # 去除HTML标签
  - clean_copyright_mapper:          # 去除版权声明

  # ✅ 保留：质量过滤（只过滤明显无效的内容）
  - text_length_filter:
      min_len: 10

  # ❌ 不包含：去重
  # ❌ 不包含：敏感词过滤
```

---

## 数据格式

### 章节数据格式 (JSONL)

```json
{
  "chapter_id": 1,
  "chapter_title": "第一章：【穿越】",
  "content": "宅男岳阳看见天空有人影飞过...",
  "word_count": 2954,
  "start_line": 6,
  "end_line": 61
}
```

### 文本块数据格式 (JSONL)

```json
{
  "chunk_id": "chunk_00001",
  "chapter_id": 1,
  "chapter_title": "第一章：【穿越】",
  "content": "宅男岳阳看见天空有人影飞过...",
  "chunk_type": "chapter",
  "word_count": 2954,
  "metadata": {
    "source": "novel",
    "chapter_id": 1
  }
}
```

---

## 分块模式选择建议

| 场景 | 推荐模式 | 原因 |
|------|---------|------|
| 章节级问答 | chapter | 保持完整剧情 |
| 精确内容检索 | semantic | 粒度适中，检索效果好 |
| 人物/事件提取 | paragraph | 便于定位具体内容 |

---

## 后续步骤

1. **向量化**: 使用BGE-M3等模型对文本块进行向量化
2. **存储**: 将向量存入向量数据库（Milvus/Qdrant/Chroma）
3. **检索**: 实现RAG检索功能
4. **知识图谱**: 提取人物关系、事件等构建知识图谱

---

## 注意事项

1. **不去重**: 每个章节/人物都是独立内容，不应去重
2. **不过滤敏感词**: 保持文学内容完整性
3. **保留原文格式**: 清洗只去除明显的噪音，不改变原文

---

## 文件清单

| 文件 | 路径 | 大小 |
|------|------|------|
| 原始小说 | download/novels/novel.txt | 9.5MB |
| 清洗后文本 | download/cleaned_novels/novel_cleaned.txt | ~3.3MB |
| 章节数据 | download/cleaned_novels/novel_chapters.jsonl | ~4.5MB |
| 章节级块 | download/knowledge_base/chunks_chapter.jsonl | ~4.5MB |
| 语义级块 | download/knowledge_base/chunks_semantic.jsonl | ~4.5MB |
| 段落级块 | download/knowledge_base/chunks_paragraph.jsonl | ~4.5MB |
