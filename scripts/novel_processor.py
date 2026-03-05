#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小说文本处理脚本
功能：
1. 清洗小说文本（去除网站声明、广告等）
2. 基于章节结构分块
3. 提取章节元数据
4. 输出结构化JSON格式

特点：不去重、不过滤敏感词
"""

import re
import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional
from pathlib import Path


@dataclass
class Chapter:
    """章节数据结构"""
    chapter_id: int
    chapter_title: str
    content: str
    word_count: int
    start_line: int
    end_line: int


@dataclass
class NovelMetadata:
    """小说元数据"""
    title: str
    total_chapters: int
    total_words: int
    source_file: str


class NovelProcessor:
    """小说处理器"""
    
    def __init__(self, 
                 min_chapter_length: int = 50,
                 preserve_original: bool = True):
        """
        初始化
        
        Args:
            min_chapter_length: 最小章节长度（字符数）
            preserve_original: 是否保留原文格式
        """
        self.min_chapter_length = min_chapter_length
        self.preserve_original = preserve_original
        
        # 章节标题正则模式
        self.chapter_patterns = [
            r'^第[一二三四五六七八九十百千万零\d]+[章节回卷][：:】\s]',  # 中文章节
            r'^Chapter\s*\d+',  # 英文章节
            r'^【第[一二三四五六七八九十百千万零\d]+[章节回卷]】',  # 带括号
        ]
        
        # 需要清除的噪音模式
        self.noise_patterns = [
            r'^声明：.*?本站无任何关系。.*?$',
            r'^-{5,}.*?-{5,}$',
            r'^www\.[a-zA-Z0-9]+\.(com|cn|net|org).*$',
            r'^奇书网.*?$',
            r'^QiSuWang\.com.*?$',
            r'更多精彩.*?请访问.*?$',
            r'本章未完.*?点击下一页.*?$',
        ]
    
    def load_novel(self, file_path: str) -> str:
        """加载小说文件"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        return content
    
    def clean_text(self, text: str) -> str:
        """
        清洗文本
        只去除明显的噪音，不改变原文内容
        """
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            original_line = line
            line = line.strip()
            
            # 检查是否为噪音行
            is_noise = False
            for pattern in self.noise_patterns:
                if re.match(pattern, line, re.IGNORECASE):
                    is_noise = True
                    break
            
            if not is_noise:
                # 保留原始行（包括空白）
                if self.preserve_original:
                    cleaned_lines.append(original_line)
                else:
                    if line:  # 只保留非空行
                        cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def is_chapter_title(self, line: str) -> bool:
        """判断是否为章节标题"""
        line = line.strip()
        for pattern in self.chapter_patterns:
            if re.match(pattern, line):
                return True
        return False
    
    def extract_chapters(self, text: str) -> List[Chapter]:
        """
        提取章节结构
        
        Args:
            text: 小说全文
            
        Returns:
            章节列表
        """
        lines = text.split('\n')
        chapters = []
        
        current_chapter = None
        current_content = []
        chapter_id = 0
        start_line = 0
        
        for i, line in enumerate(lines):
            # 检查是否为章节标题
            if self.is_chapter_title(line):
                # 保存上一章
                if current_chapter is not None:
                    content = '\n'.join(current_content).strip()
                    if len(content) >= self.min_chapter_length:
                        chapters.append(Chapter(
                            chapter_id=chapter_id,
                            chapter_title=current_chapter,
                            content=content,
                            word_count=len(content),
                            start_line=start_line,
                            end_line=i - 1
                        ))
                
                # 开始新章节
                chapter_id += 1
                current_chapter = line.strip()
                current_content = []
                start_line = i + 1
            else:
                current_content.append(line)
        
        # 保存最后一章
        if current_chapter is not None and current_content:
            content = '\n'.join(current_content).strip()
            if len(content) >= self.min_chapter_length:
                chapters.append(Chapter(
                    chapter_id=chapter_id,
                    chapter_title=current_chapter,
                    content=content,
                    word_count=len(content),
                    start_line=start_line,
                    end_line=len(lines) - 1
                ))
        
        return chapters
    
    def process(self, input_file: str, output_dir: str) -> dict:
        """
        处理小说
        
        Args:
            input_file: 输入文件路径
            output_dir: 输出目录
            
        Returns:
            处理结果统计
        """
        print(f"正在处理: {input_file}")
        
        # 1. 加载文件
        raw_text = self.load_novel(input_file)
        print(f"  原始文本长度: {len(raw_text)} 字符")
        
        # 2. 清洗文本
        cleaned_text = self.clean_text(raw_text)
        print(f"  清洗后长度: {len(cleaned_text)} 字符")
        
        # 3. 提取章节
        chapters = self.extract_chapters(cleaned_text)
        print(f"  提取章节数: {len(chapters)}")
        
        # 4. 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
        
        # 5. 保存章节（JSONL格式）
        base_name = Path(input_file).stem
        jsonl_path = os.path.join(output_dir, f"{base_name}_chapters.jsonl")
        
        with open(jsonl_path, 'w', encoding='utf-8') as f:
            for chapter in chapters:
                f.write(json.dumps(asdict(chapter), ensure_ascii=False) + '\n')
        
        print(f"  章节已保存: {jsonl_path}")
        
        # 6. 保存清洗后的全文
        cleaned_path = os.path.join(output_dir, f"{base_name}_cleaned.txt")
        with open(cleaned_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)
        
        print(f"  清洗文本已保存: {cleaned_path}")
        
        # 7. 保存元数据
        metadata = NovelMetadata(
            title=base_name,
            total_chapters=len(chapters),
            total_words=sum(c.word_count for c in chapters),
            source_file=input_file
        )
        
        metadata_path = os.path.join(output_dir, f"{base_name}_metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(asdict(metadata), f, ensure_ascii=False, indent=2)
        
        print(f"  元数据已保存: {metadata_path}")
        
        return {
            'input_file': input_file,
            'output_dir': output_dir,
            'total_chapters': len(chapters),
            'total_words': metadata.total_words,
            'files': {
                'chapters': jsonl_path,
                'cleaned_text': cleaned_path,
                'metadata': metadata_path
            }
        }


def main():
    """主函数"""
    # 配置路径
    input_file = '/home/z/my-project/download/novels/novel.txt'
    output_dir = '/home/z/my-project/download/cleaned_novels'
    
    # 创建处理器
    processor = NovelProcessor(
        min_chapter_length=50,  # 最小章节长度
        preserve_original=True   # 保留原文格式
    )
    
    # 处理小说
    result = processor.process(input_file, output_dir)
    
    # 打印结果
    print("\n" + "=" * 50)
    print("处理完成！")
    print("=" * 50)
    print(f"总章节数: {result['total_chapters']}")
    print(f"总字数: {result['total_words']}")
    print(f"输出文件:")
    for name, path in result['files'].items():
        print(f"  - {name}: {path}")


if __name__ == '__main__':
    main()
