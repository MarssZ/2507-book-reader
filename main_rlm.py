"""
RLM-MVS主入口
=============
端到端执行递归语言模型(Recursive Language Models)验证流程

流程:
Phase 1: 文本提取(已完成 → markdown.md)
Phase 2: REPL环境初始化
Phase 3: Root LLM规划
Phase 4: Sub LLM处理(递归调用)
Phase 5: SubSub LLM处理(二次递归)
Phase 6: 逐层汇总 → FINAL()
"""
import sys
import logging
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from rlm_core import RLMRecursiveEngine, RLMConfig
from prompts.rlm_system import get_rlm_prompt

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


def load_markdown(file_path: str) -> str:
    """加载markdown.md文件"""
    logger.info(f"加载文本文件: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    logger.info(f"文本加载完成: {len(content)}字符, {len(content.split())}词")
    return content


def main():
    """主函数: 执行完整RLM流程"""
    print("=" * 70)
    print("RLM-MVS 递归语言模型验证系统")
    print("=" * 70)

    # 步骤1: 加载长文本(markdown.md)
    print("\n【Phase 1】加载长文本...")
    markdown_file = "markdown.md"
    context = load_markdown(markdown_file)
    print(f"✅ 文本加载成功: {len(context)}字符")

    # 步骤2: 构建System Prompt
    print("\n【Phase 2】构建RLM System Prompt...")
    system_prompt = get_rlm_prompt('cn', context_length=len(context))
    print(f"✅ System Prompt构建完成: {len(system_prompt)}字符")

    # 步骤3: 用户问题(简化版验证)
    print("\n【Phase 3】设置验证问题...")
    # 简化版问题: 让Root LLM探测并分析前3个章节
    question = """
请分析这本书的前3个章节,并回答以下问题:
1. 这本书的标题是什么?
2. 前3个章节分别讲了什么核心内容?

要求:
- 先用代码探测context的结构
- 然后按章节切分(使用正则或其他方式)
- 对每个章节调用llm_query()生成总结
- 最后汇总并用FINAL()输出答案
"""
    print(f"✅ 验证问题: {question.strip()[:100]}...")

    # 步骤4: 初始化RLM引擎
    print("\n【Phase 4】初始化RLM递归引擎...")
    config = RLMConfig()
    config.MAX_DEPTH = 2         # 允许Root→Sub→SubSub两层递归
    config.MAX_CHUNK_SIZE = 50000  # 5万字符上限
    config.MAX_API_CALLS = 30     # 简化验证:最多30次API调用
    engine = RLMRecursiveEngine(config)
    print(f"✅ 引擎初始化完成:")
    print(f"   - 最大递归深度: {config.MAX_DEPTH}")
    print(f"   - 单次调用上限: {config.MAX_CHUNK_SIZE}字符")
    print(f"   - 最大API调用: {config.MAX_API_CALLS}次")

    # 步骤5: 执行RLM递归流程
    print("\n【Phase 5】开始执行RLM递归流程...")
    print("=" * 70)
    result = engine.root_llm(
        context=context,
        question=question,
        system_prompt=system_prompt,
        max_iterations=5  # 最多5次Root迭代
    )
    print("=" * 70)

    # 步骤6: 输出结果
    print("\n【Phase 6】执行结果:")
    if result['success']:
        print("✅ RLM执行成功!")
        print("\n" + "=" * 70)
        print("最终答案:")
        print("=" * 70)
        print(result['final_answer'])
        print("=" * 70)
    else:
        print("❌ RLM执行失败!")
        print(f"错误: {result.get('error', 'Unknown error')}")

    # 步骤7: 统计信息
    print("\n【Phase 7】执行统计:")
    print(f"  - 迭代次数: {result['iterations']}")
    print(f"  - 总API调用: {result['total_api_calls']}")
    print(f"  - 调用栈深度: {len(result['call_stack'])}")

    stats = engine.get_stats()
    qwen_stats = stats['qwen_stats']
    print(f"  - 总消耗tokens: {qwen_stats['total_tokens']}")
    print(f"  - 预估成本: ¥{qwen_stats['estimated_cost_cny']:.2f}")

    # 步骤8: 验证两层递归是否发生
    print("\n【Phase 8】递归验证:")
    depth_counts = {}
    for call in result['call_stack']:
        depth = call['depth']
        depth_counts[depth] = depth_counts.get(depth, 0) + 1

    print(f"  - Root调用(depth=0): {depth_counts.get(0, 0)}次")
    print(f"  - Sub调用(depth=1): {depth_counts.get(1, 0)}次")
    print(f"  - SubSub调用(depth=2): {depth_counts.get(2, 0)}次")

    if depth_counts.get(1, 0) > 0:
        print("  ✅ 一层递归已发生(Root→Sub)")
    if depth_counts.get(2, 0) > 0:
        print("  ✅ 两层递归已发生(Root→Sub→SubSub)")
    if depth_counts.get(2, 0) == 0:
        print("  ℹ️  未触发二次递归(可能文本块都小于5万字)")

    print("\n" + "=" * 70)
    print("RLM-MVS验证完成!")
    print("=" * 70)


if __name__ == "__main__":
    main()
