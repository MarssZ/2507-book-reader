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
    pdf_path = "./books/如何阅读一本书.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_序与前言", 1),
        ("第一至五章_阅读的层次", 12),
        ("第六章_一本书的分类", 56),
        ("第七章_透视一本书", 69),
        ("第八章_与作者找出共通的词义", 87),
        ("第九章_判断作者的主旨", 101),
        ("第十章_公正地评断一本书", 119),
        ("第十一章_赞同或反对作者", 131),
        ("第十二章_辅助阅读", 143),
        ("第十三章_如何阅读实用型的书", 160),
        ("第十四章_如何阅读想象文学", 169),
        ("第十五章_阅读故事、戏剧与诗的一些建议", 178),
        ("第十六章_如何阅读历史书", 195),
        ("第十七章_如何阅读科学与数学", 212),
        ("第十八章_如何阅读哲学书", 223),
        ("第十九章_如何阅读社会科学", 243),
        ("第二十章_阅读的第四个层次：主题阅读", 252),
        ("第二十一章_阅读与心智的成长", 273),
        ("附录一_建议阅读书目_137位作者", 280),
        ("附录二_四种层次阅读的练习与测验", 306),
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