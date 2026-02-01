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
    pdf_path = "./books/超预测.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("Preface_and_Acknowledgments", 7),
        ("Chapter_1_Optimistic_Skeptics", 21),
        ("Chapter_2_Illusions_of_Knowledge", 46),
        ("Chapter_3_Scorekeeping", 68),
        ("Chapter_4_Superforecasters", 107),
        ("Chapter_5_The_Fermi_Way", 131),
        ("Chapter_6_Super_Quants", 156),
        ("Chapter_7_Believing_Is_Updating", 182),
        ("Chapter_8_Perpetual_Beta", 208),
        ("Chapter_9_Superteams", 225),
        ("Chapter_10_The_Leader_s_Dilemma", 244),
        ("Chapter_11_Are_They_Really_Super", 265),
        ("Chapter_12_What_s_Next", 285),
        ("Postscript", 306),
        ("Appendices", 315),
        ("Acknowledgments", 324),
        ("Notes", 333),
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