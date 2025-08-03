"""
PDF切分工具 - 手动指定章节分割
"""
import PyPDF2
from pathlib import Path
from typing import List, Tuple


class PDFSplitter:
    def __init__(self, pdf_path: str):
        """
        初始化PDF切分器
        
        Args:
            pdf_path: PDF文件路径
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")
            
        self.pdf_name = self.pdf_path.stem
        # 输出到项目根目录下的output文件夹
        project_root = Path(__file__).parent.parent
        self.output_dir = project_root / "output" / f"{self.pdf_name}_切分结果"
        
    def split_by_chapters(self, chapter_starts: List[Tuple[str, int]]) -> List[str]:
        """
        按章节切分PDF
        
        Args:
            chapter_starts: 章节起始页列表，格式: [(章节名, 起始页), ...]
                          系统会自动推断结束页（下一章节的起始页-1）
                          注意：页码从1开始计数（符合人类习惯）
        
        Returns:
            List[str]: 生成的文件路径列表
        """
        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 读取原PDF
        with open(self.pdf_path, 'rb') as input_file:
            pdf_reader = PyPDF2.PdfReader(input_file)
            total_pages = len(pdf_reader.pages)
            
            print(f"📖 原PDF总页数: {total_pages}")
            
            generated_files = []
            
            # 计算每章的页码范围
            for i, (chapter_name, start_page) in enumerate(chapter_starts):
                # 计算结束页：下一章的起始页-1，或PDF总页数
                if i + 1 < len(chapter_starts):
                    end_page = chapter_starts[i + 1][1] - 1
                else:
                    end_page = total_pages
                
                # 验证页码范围
                if start_page < 1 or start_page > total_pages:
                    print(f"❌ 跳过无效起始页: {chapter_name} (第{start_page}页)")
                    continue
                
                # 创建新PDF
                pdf_writer = PyPDF2.PdfWriter()
                
                # 添加指定范围的页面（转换为0基索引）
                pages_added = 0
                for page_num in range(start_page - 1, end_page):
                    try:
                        pdf_writer.add_page(pdf_reader.pages[page_num])
                        pages_added += 1
                    except Exception as e:
                        print(f"⚠️  跳过损坏页面 {page_num + 1}: {str(e)}")
                        continue
                
                # 只有成功添加页面时才保存文件
                if pages_added > 0:
                    # 生成输出文件名
                    output_filename = f"{chapter_name}_{start_page}-{end_page}页.pdf"
                    output_path = self.output_dir / output_filename
                    
                    try:
                        # 写入文件
                        with open(output_path, 'wb') as output_file:
                            pdf_writer.write(output_file)
                        
                        generated_files.append(str(output_path))
                        print(f"✅ 已生成: {output_filename} ({pages_added}页，跳过{end_page - start_page + 1 - pages_added}页损坏页面)")
                    except Exception as e:
                        print(f"❌ 写入文件失败: {output_filename} - {str(e)}")
                else:
                    print(f"❌ 章节 {chapter_name} 所有页面都损坏，跳过生成")
        
        return generated_files


def main():
    """
    使用示例
    """
    # 使用示例 - 你需要修改这些参数
    pdf_path = "books/你的PDF文件名.pdf"  # 修改为实际PDF路径
    
    # 定义章节起始页 - 根据你看到的目录修改
    chapters = [
        ("第1章_介绍", 1),      # 第1章从第1页开始
        ("第2章_基础概念", 26),   # 第2章从第26页开始（第1章自动结束于第25页）
        ("第3章_实践应用", 51),   # 第3章从第51页开始
        # 继续添加更多章节...
    ]
    
    try:
        splitter = PDFSplitter(pdf_path)
        result_files = splitter.split_by_chapters(chapters)
        
        print(f"\n🎉 切分完成！共生成 {len(result_files)} 个文件")
        print(f"📁 输出目录: {splitter.output_dir}")
        
    except FileNotFoundError as e:
        print(f"❌ 错误: {e}")
    except Exception as e:
        print(f"❌ 处理出错: {e}")


if __name__ == "__main__":
    main()