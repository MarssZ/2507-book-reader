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
    pdf_path = "./books/Active Portfolio Management.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("Preface", 5),
        ("Acknowledgments", 8),
        ("Chapter_1_Introduction", 9),
        ("Chapter_2_Consensus_Expected_Returns_The_Capital_Asset_Pricing_Model", 18),
        ("Chapter_3_Risk", 48),
        ("Chapter_4_Exceptional_Return_Benchmarks_and_Value_Added", 95),
        ("Chapter_5_Residual_Risk_and_Return_The_Information_Ratio", 117),
        ("Chapter_6_The_Fundamental_Law_of_Active_Management", 154),
        ("Chapter_7_Expected_Returns_and_the_Arbitrage_Pricing_Theory", 178),
        ("Chapter_8_Valuation_in_Theory", 205),
        ("Chapter_9_Valuation_in_Practice", 231),
        ("Chapter_10_Forecasting_Basics", 266),
        ("Chapter_11_Advanced_Forecasting", 299),
        ("Chapter_12_Information_Analysis", 320),
        ("Chapter_13_The_Information_Horizon", 352),
        ("Chapter_14_Portfolio_Construction", 381),
        ("Chapter_15_Long/Short_Investing", 424),
        ("Chapter_16_Transactions_Costs_Turnover_and_Trading", 449),
        ("Chapter_17_Performance_Analysis", 481),
        ("Chapter_18_Asset_Allocation", 523),
        ("Chapter_19_Benchmark_Timing", 546),
        ("Chapter_20_The_Historical_Record_for_Active_Management", 564),
        ("Chapter_21_Open_Questions", 578),
        ("Chapter_22_Summary", 582),
        ("Appendix_A_Standard_Notation", 586),
        ("Appendix_B_Glossary", 590),
        ("Appendix_C_Return_and_Statistics_Basics", 596),
        ("Index", 600),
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