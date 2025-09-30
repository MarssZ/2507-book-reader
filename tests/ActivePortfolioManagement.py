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
    pdf_path = "./books/主动投资组合管理.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_前言与序", 1),
        ("第1章_绪论", 24),
        ("第2章_资本资产定价模型CAPM", 35),
        ("第3章_风险", 77),
        ("第4章_超常收益率业绩基准和附加值", 143),
        ("第5章_残差风险和残差收益率信息率", 176),
        ("第6章_主动管理基本定律", 230),
        ("第7章_预期收益率和套利定价理论", 263),
        ("第8章_估值理论", 300),
        ("第9章_估值实践", 336),
        ("第10章_预测基础", 384),
        ("第11章_高级预测", 431),
        ("第12章_信息分析", 461),
        ("第14章_信息时间尺度", 504),
        ("第15章_多空投资", 603),
        ("第16章_交易成本换手率和交易", 634),
        ("第17章_业绩分析", 679),
        ("第18章_资产配置", 732),
        ("第19章_基准择时", 766),
        ("第20章_主动管理的历史业绩", 793),
        ("第21章_开放性问题", 812),
        ("第22章_总结", 819),
        ("附录", 824),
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