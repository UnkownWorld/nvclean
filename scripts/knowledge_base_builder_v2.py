#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG知识库构建脚本（修正版）
功能：
1. 加载处理后的章节
2. 正确识别段落（单换行符分隔）
3. 可选：进一步细分为更小的块
4. 向量化并存储
5. 支持检索

特点：不去重、不过滤敏感词
"""

import json
import os
import re
from dataclasses import dataclass, asdict
from typing import List, Optional, Dict
from pathlib import Path


@dataclass
class TextChunk:
    """文本块数据结构"""
    chunk_id: str
    chapter_id: int
    chapter_title: str
    content: str
    chunk_type: str  # 'chapter' 或 'paragraph' 或 'semantic'
    word_count: int
    metadata: dict


class KnowledgeBaseBuilder:
    """知识库构建器"""
    
    def __init__(self, 
                 chunk_size: int = 500,
                 chunk_overlap: int = 50,
                 min_paragraph_length: int = 20):
        """
        初始化
        
        Args:
            chunk_size: 目标块大小（字符数）
            chunk_overlap: 块之间的重叠字符数
            min_paragraph_length: 最小段落长度
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_paragraph_length = min_paragraph_length
    
    def load_chapters(self, jsonl_path: str) -> List[dict]:
        """加载章节数据"""
        chapters = []
        with open(jsonl_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    chapters.append(json.loads(line))
        return chapters
    
    def split_into_paragraphs(self, text: str) -> List[str]:
        """
        将文本分割成段落
        修正：按单个换行符分割，每行是一个段落
        """
        # 按换行符分割
        lines = text.split('\n')
        
        paragraphs = []
        for line in lines:
            line = line.strip()
            # 过滤空行和太短的行
            if line and len(line) >= self.min_paragraph_length:
                paragraphs.append(line)
        
        return paragraphs
    
    def split_by_semantic(self, text: str, max_size: int = 500) -> List[str]:
        """
        语义分割
        按段落优先，保持语义完整性
        """
        # 先按段落（行）分割
        paragraphs = self.split_into_paragraphs(text)
        
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            # 如果当前块+新段落不超过最大大小，则添加
            if len(current_chunk) + len(para) + 2 <= max_size:
                current_chunk += para + "\n"
            else:
                # 保存当前块
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                
                # 如果单个段落超过最大大小，需要进一步分割
                if len(para) > max_size:
                    # 按句子分割
                    sentences = re.split(r'([。！？])', para)
                    temp_chunk = ""
                    for i in range(0, len(sentences), 2):
                        sentence = sentences[i]
                        if i + 1 < len(sentences):
                            sentence += sentences[i + 1]
                        
                        if len(temp_chunk) + len(sentence) <= max_size:
                            temp_chunk += sentence
                        else:
                            if temp_chunk:
                                chunks.append(temp_chunk.strip())
                            temp_chunk = sentence
                    
                    if temp_chunk:
                        current_chunk = temp_chunk + "\n"
                    else:
                        current_chunk = ""
                else:
                    current_chunk = para + "\n"
        
        # 保存最后一块
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def build_chunks(self, chapters: List[dict], 
                     split_mode: str = 'chapter') -> List[TextChunk]:
        """
        构建文本块
        
        Args:
            chapters: 章节列表
            split_mode: 分割模式
                - 'chapter': 以章节为单位，不分割
                - 'paragraph': 按段落分割（每行一个段落）
                - 'semantic': 语义分割（保持完整性）
        
        Returns:
            文本块列表
        """
        chunks = []
        chunk_counter = 0
        
        for chapter in chapters:
            chapter_id = chapter['chapter_id']
            chapter_title = chapter['chapter_title']
            content = chapter['content']
            
            if split_mode == 'chapter':
                # 以章节为单位
                chunk_counter += 1
                chunks.append(TextChunk(
                    chunk_id=f"chunk_{chunk_counter:05d}",
                    chapter_id=chapter_id,
                    chapter_title=chapter_title,
                    content=content,
                    chunk_type='chapter',
                    word_count=len(content),
                    metadata={
                        'source': 'novel',
                        'chapter_id': chapter_id
                    }
                ))
            
            elif split_mode == 'paragraph':
                # 按段落分割（修正：每行是一个段落）
                paragraphs = self.split_into_paragraphs(content)
                
                for para in paragraphs:
                    chunk_counter += 1
                    chunks.append(TextChunk(
                        chunk_id=f"chunk_{chunk_counter:05d}",
                        chapter_id=chapter_id,
                        chapter_title=chapter_title,
                        content=para,
                        chunk_type='paragraph',
                        word_count=len(para),
                        metadata={
                            'source': 'novel',
                            'chapter_id': chapter_id
                        }
                    ))
            
            elif split_mode == 'semantic':
                # 语义分割
                sub_chunks = self.split_by_semantic(content, self.chunk_size)
                
                for sub_chunk in sub_chunks:
                    chunk_counter += 1
                    chunks.append(TextChunk(
                        chunk_id=f"chunk_{chunk_counter:05d}",
                        chapter_id=chapter_id,
                        chapter_title=chapter_title,
                        content=sub_chunk,
                        chunk_type='semantic',
                        word_count=len(sub_chunk),
                        metadata={
                            'source': 'novel',
                            'chapter_id': chapter_id
                        }
                    ))
        
        return chunks
    
    def save_chunks(self, chunks: List[TextChunk], output_path: str):
        """保存文本块"""
        with open(output_path, 'w', encoding='utf-8') as f:
            for chunk in chunks:
                f.write(json.dumps(asdict(chunk), ensure_ascii=False) + '\n')
        
        print(f"已保存 {len(chunks)} 个文本块到: {output_path}")
    
    def build(self, 
              input_path: str, 
              output_dir: str,
              split_modes: List[str] = ['chapter', 'semantic', 'paragraph']) -> dict:
        """
        构建知识库
        """
        # 加载章节
        chapters = self.load_chapters(input_path)
        print(f"加载了 {len(chapters)} 个章节")
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        results = {}
        
        for mode in split_modes:
            print(f"\n正在构建 [{mode}] 模式的文本块...")
            
            # 构建块
            chunks = self.build_chunks(chapters, split_mode=mode)
            
            # 保存
            output_path = os.path.join(output_dir, f"chunks_{mode}.jsonl")
            self.save_chunks(chunks, output_path)
            
            results[mode] = {
                'chunk_count': len(chunks),
                'output_path': output_path,
                'total_words': sum(c.word_count for c in chunks)
            }
        
        # 保存统计信息
        stats = {
            'source_file': input_path,
            'total_chapters': len(chapters),
            'modes': results
        }
        
        stats_path = os.path.join(output_dir, 'knowledge_base_stats.json')
        with open(stats_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        print(f"\n统计信息已保存到: {stats_path}")
        
        return stats


def main():
    """主函数"""
    # 配置路径
    input_path = '/home/z/my-project/download/cleaned_novels/novel_chapters.jsonl'
    output_dir = '/home/z/my-project/download/knowledge_base_v2'
    
    # 创建构建器
    builder = KnowledgeBaseBuilder(
        chunk_size=500,
        chunk_overlap=50,
        min_paragraph_length=20  # 最小段落长度
    )
    
    # 构建知识库
    stats = builder.build(
        input_path=input_path,
        output_dir=output_dir,
        split_modes=['chapter', 'semantic', 'paragraph']
    )
    
    # 打印结果
    print("\n" + "=" * 60)
    print("知识库构建完成！")
    print("=" * 60)
    for mode, info in stats['modes'].items():
        print(f"\n{mode} 模式:")
        print(f"  - 文本块数量: {info['chunk_count']}")
        print(f"  - 总字数: {info['total_words']}")
        print(f"  - 输出文件: {info['output_path']}")


if __name__ == '__main__':
    main()
