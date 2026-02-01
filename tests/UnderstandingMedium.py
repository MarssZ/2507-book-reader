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
    pdf_path = "./books/理解媒介.pdf"  # 修改为你的PDF文件路径
    
    # 📋 章节配置 - 只需要填写起始页，结束页自动计算
    chapters = [
        # 第一部分
        ("Part1_引言", 1),
        ("Part1_C1_媒介即讯息", 39),
        ("Part1_C2_热媒介和冷媒介", 52),
        ("Part1_C3_过热媒介的逆转", 61),
        ("Part1_C4_小玩意爱好者：麻木中的自恋", 68),
        ("Part1_C5_杂交能量：危险的关系", 74),
        ("Part1_C6_作为转换器的媒介", 81),
        ("Part1_C7_挑战与崩溃：创造力的报复", 86),

        # 第二部分
        ("Part2_C8_口语词：邪恶之花？", 95),
        ("Part2_C9_书面词：以耳代目", 99),
        ("Part2_C10_道路与纸路", 105),
        ("Part2_C11_数字：集群的侧面像", 117),
        ("Part2_C12_服装：我们延伸的肌肤", 126),
        ("Part2_C13_住宅：新的外貌和新的观念", 129),
        ("Part2_C14_货币：穷人的信用卡", 135),
        ("Part2_C15_时钟：时间的气味", 145),
        ("Part2_C16_印刷术：如何理解它", 156),
        ("Part2_C17_滑稽漫画：《疯狂》漫画通向电视图像", 162),
        ("Part2_C18_印刷词：民族主义的建筑师", 167),
        ("Part2_C19_轮子、自行车和飞机", 174),
        ("Part2_C20_照片：没有围墙的妓院", 181),
        ("Part2_C21_报纸：靠透露消息的政治", 193),
        ("Part2_C22_汽车：机器新娘", 204),
        ("Part2_C23_广告：使消费者神魂颠倒", 211),
        ("Part2_C24_游戏：人的延伸", 217),
        ("Part2_C25_电报：社会激素", 227),
        ("Part2_C26_打字机：进入钢铁奇想的时代", 236),
        ("Part2_C27_电话：是发声的铜器还是丁零作响的符号？", 242),
        ("Part2_C28_唱机：使国民胸腔缩小的玩具", 250),
        ("Part2_C29_电影：拷贝盘上的世界", 258),
        ("Part2_C30_广播电台：部落鼓", 268),
        ("Part2_C31_电视：羞怯的巨人", 277),
        ("Part2_C32_武器：图像之战", 301),
        ("Part2_C33_自动化：学会生存", 307),
        ("附录1", 317),
        ("附录2", 365),
        ("注释", 426),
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