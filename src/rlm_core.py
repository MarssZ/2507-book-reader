"""
RLM递归调用核心
===============
实现递归语言模型(Recursive Language Models)的核心逻辑

设计原则:
- 长度判断触发二次切分(llm_query内置长度检查)
- FINAL()退出检测(正则匹配提取最终答案)
- Root/Sub/SubSub三层递归调用协作
"""
import re
import logging
from typing import Optional, Tuple, Dict, Any

from qwen_client import get_client
from repl_env import initialize_repl_env

logger = logging.getLogger(__name__)


class RLMConfig:
    """RLM递归配置"""
    MAX_DEPTH = 2                # 最大递归深度(Root→Sub→SubSub)
    MAX_CHUNK_SIZE = 50000       # 单次调用字符上限(5万字)
    MIN_BATCH_SIZE = 20000       # 最小批处理大小(2万字)
    MAX_API_CALLS = 100          # 成本保护:最大API调用次数
    TIMEOUT_SECONDS = 1800       # 超时保护:30分钟


class RLMRecursiveEngine:
    """RLM递归执行引擎"""

    def __init__(self, config: Optional[RLMConfig] = None):
        """
        初始化RLM引擎

        Args:
            config: 递归配置(可选,默认使用RLMConfig)
        """
        self.config = config or RLMConfig()
        self.qwen_client = get_client()

        # 递归调用追踪
        self.call_stack = []
        self.total_api_calls = 0

    def llm_query(self, prompt: str, current_depth: int = 0) -> str:
        """
        递归LLM调用函数(核心机制)

        长度判断逻辑:
        - 如果prompt < 50k字符 → 直接调用API
        - 如果prompt >= 50k且depth < 2 → 返回ERROR,倒逼模型切分
        - 如果depth >= 2 → 强制调用(防止无限递归,记录警告)

        Args:
            prompt: 用户输入prompt
            current_depth: 当前递归深度(0=Root, 1=Sub, 2=SubSub)

        Returns:
            LLM响应文本 或 ERROR消息
        """
        prompt_len = len(prompt)
        logger.info(f"llm_query调用 | 深度:{current_depth} | Prompt长度:{prompt_len}字符")

        # 追踪调用栈
        self.call_stack.append({
            'depth': current_depth,
            'prompt_len': prompt_len,
            'action': 'llm_query'
        })

        # 成本保护: 检查API调用次数
        if self.total_api_calls >= self.config.MAX_API_CALLS:
            error_msg = f"ERROR: 达到最大API调用次数限制({self.config.MAX_API_CALLS})"
            logger.error(error_msg)
            return error_msg

        # 长度判断逻辑
        if prompt_len < self.config.MAX_CHUNK_SIZE:
            # 情况1: Prompt足够小,直接调用API
            logger.info(f"Prompt长度{prompt_len} < {self.config.MAX_CHUNK_SIZE}, 直接调用API")
            response = self._call_qwen_api(prompt)
            return response

        elif current_depth >= self.config.MAX_DEPTH:
            # 情况2: 达到最大深度,强制调用(可能失败)
            logger.warning(f"达到最大深度{self.config.MAX_DEPTH},强制调用API(Prompt:{prompt_len}字符)")
            response = self._call_qwen_api(prompt)
            return response

        else:
            # 情况3: Prompt过长且未达最大深度 → 返回ERROR倒逼切分
            error_msg = (f"ERROR: Prompt too long ({prompt_len} chars), "
                        f"please split into smaller chunks (< {self.config.MAX_CHUNK_SIZE} chars)")
            logger.info(f"返回ERROR倒逼模型切分: {error_msg}")
            return error_msg

    def _call_qwen_api(self, prompt: str) -> str:
        """
        调用真实的qwen-long API

        Args:
            prompt: 用户输入

        Returns:
            LLM响应文本
        """
        self.total_api_calls += 1
        logger.info(f"调用API #{self.total_api_calls}")

        response = self.qwen_client.chat(
            user_prompt=prompt,
            stream=False,
            temperature=0.7
        )
        return response

    def extract_code_from_response(self, response: str) -> Optional[str]:
        """
        从LLM响应中提取Python代码块

        Args:
            response: LLM响应文本

        Returns:
            提取的Python代码 或 None(如果未找到代码块)
        """
        # 匹配markdown代码块: ```python ... ```
        pattern = r'```(?:python)?\s*\n(.*?)\n```'
        matches = re.findall(pattern, response, re.DOTALL)

        if matches:
            code = matches[0].strip()
            logger.info(f"提取到代码块({len(code)}字符)")
            return code
        else:
            logger.warning("未在响应中找到代码块")
            return None

    def detect_final_answer(self, text: str) -> Optional[str]:
        """
        检测FINAL()退出钩子

        Args:
            text: 文本(可能包含FINAL(...)调用)

        Returns:
            提取的最终答案 或 None(如果未检测到FINAL)
        """
        # 匹配 FINAL("答案") 或 FINAL_VAR(variable_name)
        pattern = r'FINAL\((.*?)\)'
        matches = re.findall(pattern, text, re.DOTALL)

        if matches:
            final_answer = matches[0].strip().strip('"').strip("'")
            logger.info(f"检测到FINAL()钩子,提取最终答案({len(final_answer)}字符)")
            return final_answer
        else:
            return None

    def root_llm(self,
                 context: str,
                 question: str,
                 system_prompt: str,
                 max_iterations: int = 5) -> Dict[str, Any]:
        """
        Root LLM执行入口

        核心流程:
        1. 初始化REPL环境(注入context和llm_query)
        2. Root LLM生成Python代码
        3. 执行代码(可能触发递归调用llm_query)
        4. 检测FINAL()退出或继续迭代
        5. 返回最终答案

        Args:
            context: 长文本变量
            question: 用户问题
            system_prompt: RLM System Prompt
            max_iterations: 最大迭代次数(防止无限循环)

        Returns:
            执行结果字典:
            {
                'success': bool,
                'final_answer': str,
                'call_stack': list,
                'total_api_calls': int,
                'iterations': int
            }
        """
        logger.info("=" * 60)
        logger.info(f"Root LLM开始执行 | Context长度:{len(context)} | 问题:{question}")
        logger.info("=" * 60)

        # 初始化REPL环境(注入context和llm_query的闭包)
        def llm_query_closure(prompt: str) -> str:
            # 自动推断当前深度(Root调用=depth 1)
            return self.llm_query(prompt, current_depth=1)

        repl_env = initialize_repl_env(context, llm_query_closure)

        # 迭代执行
        conversation_history = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': question}
        ]

        for iteration in range(max_iterations):
            logger.info(f"\n--- 迭代 {iteration + 1}/{max_iterations} ---")

            # Root LLM生成Python代码
            root_response = self._call_qwen_api(
                self._format_messages(conversation_history)
            )

            # 检测FINAL()退出
            final_answer = self.detect_final_answer(root_response)
            if final_answer:
                logger.info(f"检测到FINAL(),递归结束")
                return {
                    'success': True,
                    'final_answer': final_answer,
                    'call_stack': self.call_stack,
                    'total_api_calls': self.total_api_calls,
                    'iterations': iteration + 1
                }

            # 提取代码块
            code = self.extract_code_from_response(root_response)
            if not code:
                logger.warning("未找到代码块,请求Root LLM重新生成")
                conversation_history.append({
                    'role': 'assistant',
                    'content': root_response
                })
                conversation_history.append({
                    'role': 'user',
                    'content': 'Please provide Python code to solve the problem.'
                })
                continue

            # 执行代码
            logger.info(f"执行代码:\n{code}")
            exec_result = repl_env.execute_code(code)

            if not exec_result['success']:
                logger.error(f"代码执行失败: {exec_result['error']}")
                conversation_history.append({
                    'role': 'assistant',
                    'content': root_response
                })
                conversation_history.append({
                    'role': 'user',
                    'content': f"Code execution failed: {exec_result['error']}\nPlease fix the code."
                })
                continue

            # 检测执行输出中的FINAL()
            final_answer = self.detect_final_answer(exec_result['output'])
            if final_answer:
                logger.info(f"检测到FINAL(),递归结束")
                return {
                    'success': True,
                    'final_answer': final_answer,
                    'call_stack': self.call_stack,
                    'total_api_calls': self.total_api_calls,
                    'iterations': iteration + 1
                }

            # 继续迭代
            conversation_history.append({
                'role': 'assistant',
                'content': root_response
            })
            conversation_history.append({
                'role': 'user',
                'content': f"Execution output:\n{exec_result['output']}\n\nContinue to solve the problem."
            })

        # 达到最大迭代次数
        logger.warning(f"达到最大迭代次数{max_iterations},未找到FINAL()")
        return {
            'success': False,
            'final_answer': None,
            'call_stack': self.call_stack,
            'total_api_calls': self.total_api_calls,
            'iterations': max_iterations,
            'error': 'Max iterations reached without FINAL()'
        }

    def _format_messages(self, messages: list) -> str:
        """将消息列表格式化为单一prompt(简化版)"""
        formatted = ""
        for msg in messages:
            role = msg['role'].upper()
            content = msg['content']
            formatted += f"[{role}]\n{content}\n\n"
        return formatted.strip()

    def get_stats(self) -> Dict[str, Any]:
        """获取执行统计信息"""
        return {
            'total_api_calls': self.total_api_calls,
            'call_stack_depth': len(self.call_stack),
            'qwen_stats': self.qwen_client.get_stats()
        }


# ============================================
# 测试入口
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("测试RLM递归调用核心")
    print("=" * 60)

    # 测试1: llm_query长度判断
    print("\n【测试1】llm_query长度判断:")
    engine = RLMRecursiveEngine()

    # 短prompt → 直接调用
    short_prompt = "用一句话解释递归"
    print(f"短prompt({len(short_prompt)}字符):")
    response1 = engine.llm_query(short_prompt, current_depth=0)
    print(f"响应: {response1[:100]}...")

    # 长prompt → 返回ERROR
    long_prompt = "x" * 60000
    print(f"\n长prompt({len(long_prompt)}字符):")
    response2 = engine.llm_query(long_prompt, current_depth=0)
    print(f"响应: {response2}")

    # 长prompt + 最大深度 → 强制调用
    print(f"\n长prompt({len(long_prompt)}字符) + 最大深度:")
    response3 = engine.llm_query(long_prompt, current_depth=2)
    print(f"响应: {response3[:100]}...")

    # 测试2: 代码提取
    print("\n【测试2】代码提取:")
    llm_response = """
这是一个测试响应,包含代码:

```python
print("Hello World")
x = 1 + 1
```

这是代码后的文字。
"""
    code = engine.extract_code_from_response(llm_response)
    print(f"提取的代码:\n{code}")

    # 测试3: FINAL()检测
    print("\n【测试3】FINAL()检测:")
    text_with_final = """
执行结果:
FINAL("全书核心思想是...")
"""
    final_answer = engine.detect_final_answer(text_with_final)
    print(f"最终答案: {final_answer}")

    # 输出统计
    print("\n" + "=" * 60)
    stats = engine.get_stats()
    print("调用统计:")
    print(f"  总API调用: {stats['total_api_calls']}")
    print(f"  调用栈深度: {stats['call_stack_depth']}")
    print("=" * 60)
