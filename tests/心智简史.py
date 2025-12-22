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
        ("Preface_and_Acknowledgments", 4),
        ("Introduction_The_Mind_in_the_Machine", 16),
        ("Chapter_1_The_Molecule_Sensations", 30),
        ("Chapter_2_The_Resonating_Wafer_Dynamics", 42),
        ("Chapter_3_The_Loop_Feedback", 54),
        ("Chapter_4_The_Society_Aggregation", 68),
        ("Chapter_5_The_Switch_Conflict", 82),
        ("Chapter_6_The_Clock_Time", 96),
        ("Chapter_7_The_Library_Memory", 110),
        ("Chapter_8_The_Compass_Reinforcement", 124),
        ("Chapter_9_The_Map_Modeling", 138),
        ("Chapter_10_The_Cauldron_Drive", 152),
        ("Chapter_11_The_Engine_Action", 166),
        ("Chapter_12_The_Sensorium_Integration", 180),
        ("Chapter_13_The_Simulator_Prediction", 194),
        ("Chapter_14_The_Categorizer_Concepts", 208),
        ("Chapter_15_The_Agent_Self", 222),
        ("Chapter_16_The_Mindreader_Theory_of_Mind", 236),
        ("Chapter_17_The_Teacher_Instruction", 250),
        ("Chapter_18_The_Talker_Language", 264),
        ("Chapter_19_The_Storyteller_Narrative", 278),
        ("Chapter_20_The_Believer_Religion", 292),
        ("Chapter_21_The_Lawyer_Reason", 306),
        ("Chapter_22_The_Supermind_Culture", 320),
        ("Chapter_23_The_Conscience_Morality", 334),
        ("Chapter_24_The_End_Purpose", 348),
        ("Notes_and_References", 362),
        ("Index", 380)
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