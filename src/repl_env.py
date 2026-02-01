"""
REPL代码执行环境
================
为RLM提供隔离的Python执行环境,注入context变量和llm_query函数

设计原则:
- 注入长文本变量(context),但不喂给神经网络
- 提供llm_query()递归调用接口
- 支持代码探测(print/正则)和切分操作
- 隔离执行环境,避免污染全局命名空间
"""
import re
import io
import sys
from typing import Callable, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class REPLEnvironment:
    """REPL执行环境封装"""

    def __init__(self,
                 context: str,
                 llm_query_func: Callable[[str], str],
                 max_output_lines: int = 100):
        """
        初始化REPL环境

        Args:
            context: 长文本变量(将作为Python变量注入)
            llm_query_func: 递归LLM调用函数
            max_output_lines: print()输出截断行数(防止输出爆炸)
        """
        self.context = context
        self.llm_query_func = llm_query_func
        self.max_output_lines = max_output_lines

        # 执行环境字典(注入变量和函数)
        self.env_dict = self._build_environment()

        # 执行历史记录
        self.execution_history = []

    def _build_environment(self) -> Dict[str, Any]:
        """
        构建REPL执行环境字典

        核心思想:
        - context存为Python变量,可被代码直接访问
        - llm_query封装为函数,支持递归调用
        - 提供受限的Python标准库(re/len/enumerate等)
        """
        env = {
            # 核心变量
            'context': self.context,

            # 递归调用函数
            'llm_query': self.llm_query_func,

            # 工具库
            're': re,

            # 受限的内置函数(安全子集)
            '__builtins__': {
                'len': len,
                'enumerate': enumerate,
                'range': range,
                'str': str,
                'int': int,
                'float': float,
                'list': list,
                'dict': dict,
                'set': set,
                'print': print,  # 保留print用于观察
                'type': type,
                'isinstance': isinstance,
                'min': min,
                'max': max,
                'sum': sum,
                'sorted': sorted,
                'zip': zip,
                'map': map,
                'filter': filter,
            }
        }
        return env

    def execute_code(self, code: str) -> Dict[str, Any]:
        """
        执行LLM生成的Python代码

        Args:
            code: Python代码字符串

        Returns:
            执行结果字典:
            {
                'success': bool,           # 是否成功执行
                'output': str,             # print()捕获的输出
                'result': Any,             # 最后一个表达式的值(如果有)
                'error': str,              # 错误信息(如果失败)
                'updated_vars': dict       # 执行后新增/修改的变量
            }
        """
        # 捕获print()输出
        captured_output = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = captured_output

        result = {
            'success': False,
            'output': '',
            'result': None,
            'error': None,
            'updated_vars': {}
        }

        try:
            # 记录执行前的变量快照
            before_vars = set(self.env_dict.keys())

            # 执行代码
            exec(code, self.env_dict)

            # 检测新增/修改的变量
            after_vars = set(self.env_dict.keys())
            new_vars = after_vars - before_vars
            result['updated_vars'] = {k: self.env_dict[k] for k in new_vars
                                     if not k.startswith('_')}

            result['success'] = True
            logger.info(f"代码执行成功,新增变量:{list(new_vars)}")

        except Exception as e:
            result['error'] = f"{type(e).__name__}: {str(e)}"
            logger.error(f"代码执行失败: {result['error']}")

        finally:
            # 恢复stdout并获取输出
            sys.stdout = old_stdout
            output = captured_output.getvalue()

            # 截断过长输出(防止输出爆炸)
            lines = output.split('\n')
            if len(lines) > self.max_output_lines:
                output = '\n'.join(lines[:self.max_output_lines])
                output += f"\n\n... (输出截断,共{len(lines)}行)"

            result['output'] = output

        # 记录执行历史
        self.execution_history.append({
            'code': code,
            'result': result
        })

        return result

    def get_variable(self, var_name: str) -> Any:
        """获取环境中的变量值"""
        return self.env_dict.get(var_name)

    def set_variable(self, var_name: str, value: Any):
        """手动设置环境变量(用于外部注入中间结果)"""
        self.env_dict[var_name] = value
        logger.info(f"手动注入变量: {var_name}")

    def get_execution_history(self):
        """获取完整执行历史(用于调试)"""
        return self.execution_history


# ============================================
# 便捷函数: 快速初始化REPL环境
# ============================================

def initialize_repl_env(context: str,
                        llm_query_func: Callable[[str], str]) -> REPLEnvironment:
    """
    快速初始化REPL环境

    Args:
        context: 长文本变量
        llm_query_func: 递归LLM调用函数

    Returns:
        REPLEnvironment实例

    Example:
        >>> env = initialize_repl_env(long_text, llm_query)
        >>> result = env.execute_code("print(context[:100])")
        >>> print(result['output'])
    """
    return REPLEnvironment(context, llm_query_func)


# ============================================
# 测试入口
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("测试REPL执行环境")
    print("=" * 60)

    # 测试1: 基础变量访问
    print("\n【测试1】访问context变量:")
    test_context = "这是一段测试文本,包含多个章节。\n第一章:引言\n第二章:正文"

    # Mock llm_query函数
    def mock_llm_query(prompt: str) -> str:
        return f"[Mock响应] 收到Prompt长度:{len(prompt)}字符"

    env = initialize_repl_env(test_context, mock_llm_query)

    code1 = """
            print("Context长度:", len(context))
            print("Context前50字符:", context[:50])
            """
    result1 = env.execute_code(code1)
    print("输出:", result1['output'])
    print("成功:", result1['success'])

    # 测试2: 正则表达式探测
    print("\n【测试2】正则表达式探测:")
    code2 = """
            # re模块已预注入,无需import
            chapters = re.findall(r'第.章', context)
            print("检测到章节:", chapters)
            """
    result2 = env.execute_code(code2)
    print("输出:", result2['output'])

    # 测试3: 调用llm_query函数
    print("\n【测试3】调用llm_query递归函数:")
    code3 = """
            chunk = context[:30]
            response = llm_query(f"总结这段文本:{chunk}")
            print("LLM响应:", response)
            """
    result3 = env.execute_code(code3)
    print("输出:", result3['output'])

    # 测试4: 变量持久化(模拟分块存储)
    print("\n【测试4】变量持久化(模拟分块存储):")
    code4 = """
chunks = context.split('\\n')
results = []
for i, chunk in enumerate(chunks[:2]):
    res = llm_query(f"处理块{i}: {chunk}")
    results.append(res)
print("处理结果:", results)
"""
    result4 = env.execute_code(code4)
    print("输出:", result4['output'])
    print("新增变量:", result4['updated_vars'].keys())

    # 测试5: 错误处理
    print("\n【测试5】错误处理:")
    code5 = """
undefined_var = some_undefined_variable  # 这会报错
"""
    result5 = env.execute_code(code5)
    print("成功:", result5['success'])
    print("错误:", result5['error'])

    print("\n" + "=" * 60)
    print("测试完成")
    print("=" * 60)
