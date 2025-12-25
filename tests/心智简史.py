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
    pdf_path = "./books/心智简史.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("Recommendation_Preface_1_Xu_Yingjin", 4),
        ("Recommendation_Preface_2_Chen_Rui", 9),
        ("Translator_Preface", 11),
        ("Preface_Initial_Value_Problem", 12),
        ("Chapter_1_First_Mind_Purpose", 15),
        ("Chapter_2_Archaea_Mind_Targeting", 25),
        ("Chapter_3_Bacteria_Mind_I_Decision_Making", 38),
        ("Chapter_4_Bacteria_Mind_II_Memory", 46),
        ("Chapter_5_Amoeba_Mind_Communication", 58),
        ("Chapter_6_The_Metropolis_Principle", 73),
        ("Chapter_7_Hydra_Mind_Multitasking", 79),
        ("Chapter_8_Roundworm_Mind_Centralization", 89),
        ("Chapter_9_Flatworm_Mind_Perception", 99),
        ("Chapter_10_Fly_Mind_Representation", 107),
        ("Chapter_11_The_Unified_Mathematics_of_the_Self", 120),
        ("Chapter_12_Fish_Mind_The_Preconscious_Proletariat", 131),
        ("Chapter_13_Frog_Mind_How", 146),
        ("Chapter_14_Tortoise_Mind_What", 156),
        ("Chapter_15_Rat_Mind_Where", 170),
        ("Chapter_16_Bird_Mind_When", 182),
        ("Chapter_17_Monkey_Mind_Why", 195),
        ("Chapter_18_Chimpanzee_Mind_The_Consciousness_Cartel", 212),
        ("Chapter_19_The_Darkness", 227),
        ("Chapter_20_Human_Mind_Language", 234),
        ("Chapter_21_Sapiens_Supermind_I_Civilization", 258),
        ("Chapter_22_Sapiens_Supermind_II_Self", 273),
        ("Chapter_23_The_Light", 293),
        ("Chapter_24_The_Tandava", 299),
        ("Acknowledgments", 303 ),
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