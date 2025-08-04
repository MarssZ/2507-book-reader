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
    pdf_path = "./books/卡片笔记写作法.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_目录与序", 1),
        ("第1章_第一章绪论", 29),
        ("第2章_第二章有效写作的四个基本原则", 56),
        ("第3章_第三章第一节明确区分独立而又相关联的任务", 76),
        ("第3章_第三章第二节阅读和理解", 91),
        ("第3章_第三章第三节记卡片盒笔记", 106),
        ("第3章_第三章第四节发展想法", 121),
        ("第3章_第三章第五节分享你的洞见", 144),
        ("第3章_第三章第六节养成习惯", 156),
        ("第4章_后记", 161),
        ("第5章_卡片实践", 183),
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