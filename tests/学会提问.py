"""
PDF切分测试脚本
使用前请先修改配置
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from src.pdf_splitter import PDFSplitter


def main():
    # 🔧 配置区域 - 请修改这里
    pdf_path = "./books/学会提问.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_序与前言", 1),
        ("第1章_学会提出好问题", 19),
        ("第2章_论题和结论是什么", 56),
        ("第3章_理由是什么", 76),
        ("第4章_哪些词语意思不明确", 99),
        ("第5章_什么是价值观假设和描述性假设", 131),
        ("第6章_推理过程中有没有谬误", 166),
        ("第7章_证据的效力如何：直觉、个人经历、典型案例、当事人证词和专家意见", 197),
        ("第8章_证据的效力如何：个人观察、研究报告和类比", 229),
        ("第9章_有没有替代原因", 265),
        ("第10章_数据有没有欺骗性", 293),
        ("第11章_有什么重要信息被省略了", 314),
        ("第12章_能得出哪些合理的结论", 333),
    ]
    
    # 🚀 执行切分
    try:
        print("📚 开始PDF切分...")
        splitter = PDFSplitter(pdf_path)
        result_files = splitter.split_by_chapters(chapters)
        
        print(f"\n✨ 切分成功！")
        print(f"📁 输出目录: {splitter.output_dir}")
        print(f"📄 生成文件数: {len(result_files)}")
        
        # 显示生成的文件列表
        print("\n📋 生成的文件:")
        for i, file_path in enumerate(result_files, 1):
            filename = file_path.split('\\')[-1]  # 只显示文件名
            print(f"  {i}. {filename}")
            
    except FileNotFoundError:
        print("❌ 错误: PDF文件未找到")
        print("💡 请检查文件路径是否正确")
        print(f"当前配置路径: {pdf_path}")
        
    except Exception as e:
        print(f"❌ 处理出错: {e}")


if __name__ == "__main__":
    main()