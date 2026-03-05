# NVClean - 小说文本清洗与RAG知识库构建工具

[![GitHub](https://img.shields.io/github/license/UnkownWorld/nvclean)](https://github.com/UnkownWorld/nvclean)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)

**NVClean** (Novel Text Cleaner) 是一个专门针对小说、人物小传等文学内容的文本清洗和RAG知识库构建工具。

## ✨ 核心特点

- ✅ **不去重**：保留所有内容，每个人物/章节都是独立的
- ✅ **不过滤敏感词**：保持文学内容完整性
- ✅ **基于剧情结构分块**：按章节、段落、语义分割
- ✅ **支持Data-Juicer**：可配置的预处理流水线

## 📦 项目结构

```
nvclean/
├── config/
│   └── novel_cleaning_config.yaml   # Data-Juicer配置文件
├── scripts/
│   ├── novel_processor.py           # 小说清洗脚本
│   ├── novel_processor_v2.py        # 小说清洗脚本（修正版）
│   ├── knowledge_base_builder.py    # 知识库构建脚本
│   └── knowledge_base_builder_v2.py # 知识库构建脚本（修正版）
└── README.md
```

## 🚀 快速开始

### 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install py-data-juicer
```

### 使用方法

```bash
# 1. 清洗小说文本
python scripts/novel_processor_v2.py

# 2. 构建知识库
python scripts/knowledge_base_builder_v2.py
```

## 📊 三种分块模式

| 模式 | 说明 | 适用场景 |
|------|------|---------|
| **chapter** | 以章节为单位 | "这一章讲了什么？" |
| **semantic** | 语义分割（~500字） | 精确检索，RAG推荐 |
| **paragraph** | 按行分割（每行一段） | 最细粒度，人物/事件提取 |

## ⚙️ 配置说明

Data-Juicer配置文件 (`config/novel_cleaning_config.yaml`)：

```yaml
process:
  # ✅ 基础清洗
  - fix_unicode_mapper:              # 修复编码问题
  - clean_html_mapper:               # 去除HTML标签
  - clean_copyright_mapper:          # 去除版权声明

  # ✅ 质量过滤
  - text_length_filter:
      min_len: 10

  # ❌ 不包含：去重
  # ❌ 不包含：敏感词过滤
```

## 📝 输出格式

### 章节数据 (JSONL)

```json
{
  "chapter_id": 1,
  "chapter_title": "第一章：【穿越】",
  "content": "宅男岳阳看见天空有人影飞过...",
  "word_count": 2954
}
```

### 文本块数据 (JSONL)

```json
{
  "chunk_id": "chunk_00001",
  "chapter_id": 1,
  "chapter_title": "第一章：【穿越】",
  "content": "宅男岳阳看见天空有人影飞过...",
  "chunk_type": "paragraph",
  "word_count": 85
}
```

## 🔧 为什么不去重？

对于小说/人物小传场景：

| 场景 | 是否需要去重 | 原因 |
|------|-------------|------|
| LLM预训练 | ✅ 需要 | 避免模型"背诵"重复内容 |
| 小说知识库 | ❌ 不需要 | 每个章节/人物都是独立内容 |
| 人物小传 | ❌ 不需要 | 不同人物即使特征相似也是独立的 |

## 📚 相关项目

- [Data-Juicer](https://github.com/datajuicer/data-juicer) - 阿里巴巴数据处理工具
- [MinerU](https://github.com/opendatalab/MinerU) - PDF解析工具

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
