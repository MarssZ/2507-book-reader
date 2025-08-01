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
    pdf_path = "./books/叙事经济学.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_目录与序", 1),
        ("第1篇_叙事经济学的缘起", 22),
        ("第2篇_叙事经济学的理论基础", 95),
        ("第3篇_长期经济叙事_9复发与变异", 132),
        ("第3篇_长期经济叙事_10恐慌与信心", 140),
        ("第3篇_长期经济叙事_11节俭与炫耀性消费", 165),
        ("第3篇_长期经济叙事_12金本位制与金银复本位制", 189),
        ("第3篇_长期经济叙事_13劳动节约型机器取代多种工作岗位", 210),
        ("第3篇_长期经济叙事_14自动化和人工智能取代几乎所有工作", 235),
        ("第3篇_长期经济叙事_15房地产繁荣与萧条", 252),
        ("第3篇_长期经济叙事_16股市泡沫", 269),
        ("第3篇_长期经济叙事_17杯葛、奸商和邪恶企业", 282),
        ("第3篇_长期经济叙事_18工资—物价螺旋式上升和邪恶工会", 304),
        ("第4篇_发展中的叙事经济学", 314),
        ("第5篇_附录_将流行病学模型应用于经济叙事", 332),
        ("致谢与参考文献", 345),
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