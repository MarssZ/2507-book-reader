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
    pdf_path = "./books/关于说话的一切_汤质.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("前言_为什么你必须上这堂“硬核表达课”", 6),
        ("Chapter_1_意义_无限复杂的语言游戏", 26),
        ("Chapter_2_关系_你不是嘴笨,是心钝", 54),
        ("Chapter_3_内容_说到点子上", 75),
        ("Chapter_4_场景与内容_在任何场合都能好好说话", 109),
        ("Chapter_5_关于“倾听————回应”的一切", 153),
        ("Chapter_6_一个关于“说话”的整合框架", 171),
        ("Chapter_7_进入世界的练习", 193),
        ("Chapter_8_逻辑_起点与终点", 214),
        ("Chapter_9_演绎_从AEIO到AlphaGo", 230),
        ("Chapter_10_归纳_经验暗海上的浮木", 265),
        ("Chapter_11_类比_思维之火与概念之网", 294),
        ("Chapter_12_溯因与辩证_能言与善辩", 318),
        ("Chapter_13_总结_无限游戏中的意义之舞", 360),
        ("后记_远离那条平庸之路", 383),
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