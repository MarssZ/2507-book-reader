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
    pdf_path = "./books/复杂.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        ("第0章_序与前言", 1),
        ("第1章_复杂性是什么", 18),
        ("第2章_动力学、混沌与预测", 32),
        ("第3章_信息", 64),
        ("第4章_计算", 84),
        ("第5章_第6章_进化与遗传学", 101),
        ("第7章_度量复杂性", 129),
        ("第8章_自我复制的程序", 150),
        ("第9章_遗传算法", 166),
        ("第10章_元胞自动机", 186),
        ("第11章_粒子计算", 203),
        ("第12章_生命系统中的信息处理", 215),
        ("第13章_计算机如何类比", 233),
        ("第14章_计算机模型", 261),
        ("第15章_网络科学", 280),
        ("第16章_真实世界中的网络", 305),
        ("第17章_比例之迷", 317),
        ("第18章_进化、复杂化", 335),
        ("第19章_复杂性科学的过去与未来", 356),
        ("附录_访谈——梅拉妮·米歇尔", 372),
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