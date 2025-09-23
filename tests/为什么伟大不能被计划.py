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
    pdf_path = "./books/为什么伟大不能被计划.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_序与前言", 1),
        ("第1章_对目标的质疑", 11),
        ("第2章_无目标者的胜利", 21),
        ("第3章_繁育艺术的艺术", 27),
        ("第4章_目标是错误的指南针", 35),
        ("第5章_有趣的和新奇的探索", 45),
        ("第6章_寻宝者万岁", 59),
        ("第7章_解开禁锢教育的枷锁", 66),
        ("第8章_解开禁锢创新的枷锁", 81),
        ("第9章_彻底告别对目标的幻想", 89),
        ("第10章_案例研究1：重新诠释自然进化", 96),
        ("第11章_案例研究2：目标和人工智能领域的探索", 117),
        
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