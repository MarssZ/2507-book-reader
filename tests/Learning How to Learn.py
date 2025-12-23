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
    pdf_path = "./books/Learning How to Learn.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("A_Note_to_Parents_and_Teachers", 9),
        ("Chapter_1_The_Problem_with_Passion", 11),
        ("Chapter_2_Easy_Does_It_Why_Trying_Too_Hard_Can_Sometimes_Be_Part_of_the_Problem", 28),
        ("Chapter_3_Ill_Do_It_Later_Honest_Using_a_Tomato_to_Beat_Procrastination", 49),
        ("Chapter_4_Brain_Links_and_Fun_with_Space_Aliens", 68),
        ("Chapter_5_The_Other_Side_of_the_Teachers_Desk", 98),
        ("Chapter_6_Learning_While_You_Sleep_How_to_Wake_Up_Smarter", 108),
        ("Chapter_7_School_Bags_Lockers_and_Your_Attentional_Octopus", 125),
        ("Chapter_8_Slick_Tricks_to_Build_Your_Memory", 137),
        ("Chapter_9_Why_Brain_Links_Are_Important_and_How_Not_to_Back_a_Car_into_a_Ditch", 158),
        ("Chapter_10_Learning_with_Clubs_and_Groups_Finding_Your_Mission_and_How_Terry_Nearly_Burned_Down_the_School", 179),
        ("Chapter_11_How_to_Pump_Up_Your_Brain", 191),
        ("Chapter_12_Making_Brain_Links_How_Not_to_Learn_from_a_Comic_Book", 204),
        ("Chapter_13_Asking_Yourself_Important_Questions_Should_You_Listen_to_Music_While_Youre_Studying", 228),
        ("Chapter_14_Learning_Surprises_Pssst_Your_Worst_Traits_Can_Be_Your_Best_Traits", 246),
        ("Chapter_15_How_to_Do_Well_on_Tests", 262),
        ("Chapter_16_Going_from_Have_to_to_Get_to", 277),
        ("Solutions_to_End_of_Chapter_Problems", 290),
        ("Suggested_Resources", 301),
        ("Illustration_Credits", 305),
        ("Acknowledgments", 307),
        ("References", 309),
        ("Notes", 314),
        ("Index", 323),
        ("About_the_Authors_and_Illustrator", 337),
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