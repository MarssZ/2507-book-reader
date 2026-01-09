"""
阿里云qwen-long API封装
====================
基于OpenAI兼容接口,支持流式/非流式调用

设计原则:
- 简洁的调用接口,隐藏底层细节
- 完善的错误处理和重试机制
- 调用日志记录,方便递归轨迹追踪
"""
import os
import time
import logging
from typing import Optional, Iterator

# ⚠️ 处理SOCKS代理问题(必须在import openai之前)
_proxy_backup = {}
for key in ['http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY']:
    if key in os.environ:
        _proxy_backup[key] = os.environ.pop(key)

from openai import OpenAI, BadRequestError

# 配置日志(用于追踪递归调用)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)


class QwenClient:
    """阿里云qwen-long客户端封装"""

    def __init__(self,
                 api_key: str = "sk-0e687ddcf0164a6fb66c1096447223c4",
                 base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1",
                 model: str = "qwen-long",
                 max_retries: int = 3):
        """
        初始化Qwen客户端

        Args:
            api_key: 阿里云API密钥
            base_url: API基础URL
            model: 模型名称
            max_retries: 最大重试次数
        """
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.max_retries = max_retries

        # 统计信息(用于成本追踪)
        self.total_calls = 0
        self.total_tokens = 0

    def chat(self,
             user_prompt: str,
             system_prompt: Optional[str] = None,
             stream: bool = False,
             temperature: float = 0.7,
             max_tokens: Optional[int] = None) -> str:
        """
        调用qwen-long生成响应

        Args:
            user_prompt: 用户输入
            system_prompt: 系统提示(可选)
            stream: 是否流式输出
            temperature: 温度参数(0-1)
            max_tokens: 最大生成token数

        Returns:
            模型响应文本
        """
        # 构建消息
        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': user_prompt})

        # 记录调用信息
        self.total_calls += 1
        prompt_len = len(user_prompt)
        logger.info(f"API调用 #{self.total_calls} | Prompt长度:{prompt_len}字符 | 流式:{stream}")

        # 重试逻辑
        for attempt in range(self.max_retries):
            try:
                if stream:
                    return self._chat_stream(messages, temperature, max_tokens)
                else:
                    return self._chat_sync(messages, temperature, max_tokens)

            except BadRequestError as e:
                logger.error(f"请求错误(尝试{attempt+1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(2 ** attempt)  # 指数退避

            except Exception as e:
                logger.error(f"未知错误(尝试{attempt+1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(2 ** attempt)

        raise RuntimeError("API调用失败,已达最大重试次数")

    def _chat_sync(self, messages, temperature, max_tokens) -> str:
        """同步调用(非流式)"""
        params = {
            'model': self.model,
            'messages': messages,
            'temperature': temperature
        }
        if max_tokens:
            params['max_tokens'] = max_tokens

        response = self.client.chat.completions.create(**params)

        # 提取响应
        content = response.choices[0].message.content

        # 统计token使用
        if hasattr(response, 'usage') and response.usage:
            tokens = response.usage.total_tokens
            self.total_tokens += tokens
            logger.info(f"响应长度:{len(content)}字符 | 消耗tokens:{tokens}")

        return content

    def _chat_stream(self, messages, temperature, max_tokens) -> str:
        """流式调用(实时输出)"""
        params = {
            'model': self.model,
            'messages': messages,
            'temperature': temperature,
            'stream': True,
            'stream_options': {"include_usage": True}
        }
        if max_tokens:
            params['max_tokens'] = max_tokens

        completion = self.client.chat.completions.create(**params)

        full_content = ""
        for chunk in completion:
            # 提取文本片段
            if chunk.choices and chunk.choices[0].delta.content:
                piece = chunk.choices[0].delta.content
                full_content += piece
                print(piece, end='', flush=True)

            # 提取token统计(流式最后一个chunk包含)
            if hasattr(chunk, 'usage') and chunk.usage:
                tokens = chunk.usage.total_tokens
                self.total_tokens += tokens
                logger.info(f"\n响应长度:{len(full_content)}字符 | 消耗tokens:{tokens}")

        return full_content

    def get_stats(self) -> dict:
        """获取调用统计信息"""
        return {
            'total_calls': self.total_calls,
            'total_tokens': self.total_tokens,
            'estimated_cost_cny': self.total_tokens / 1000 * 0.02  # qwen-long定价
        }


# ============================================
# 便捷函数: 全局单例客户端
# ============================================

_global_client: Optional[QwenClient] = None

def get_client() -> QwenClient:
    """获取全局Qwen客户端(单例模式)"""
    global _global_client
    if _global_client is None:
        _global_client = QwenClient()
    return _global_client


def qwen_call(user_prompt: str,
              system_prompt: Optional[str] = None,
              stream: bool = False) -> str:
    """
    便捷函数: 调用qwen-long API

    Args:
        user_prompt: 用户输入
        system_prompt: 系统提示(可选)
        stream: 是否流式输出

    Returns:
        模型响应文本

    Example:
        >>> response = qwen_call("你好,介绍一下Python")
        >>> print(response)
    """
    client = get_client()
    return client.chat(user_prompt, system_prompt, stream)


# ============================================
# 测试入口
# ============================================

if __name__ == "__main__":
    print("=" * 60)
    print("测试qwen-long API调用")
    print("=" * 60)

    # 测试1: 简单调用
    print("\n【测试1】非流式调用:")
    response = qwen_call("用一句话解释什么是递归?")
    print(f"回答: {response}\n")

    # 测试2: 流式调用
    print("\n【测试2】流式调用:")
    response = qwen_call(
        "列举Python的3个优点,每个优点一句话",
        stream=True
    )
    print("\n")

    # 测试3: 带system prompt
    print("\n【测试3】带系统提示:")
    response = qwen_call(
        "如何优化代码性能?",
        system_prompt="你是一位资深Python工程师,回答要简洁专业",
        stream=False
    )
    print(f"回答: {response}\n")

    # 输出统计
    print("\n" + "=" * 60)
    stats = get_client().get_stats()
    print("调用统计:")
    print(f"  总调用次数: {stats['total_calls']}")
    print(f"  总token数: {stats['total_tokens']}")
    print(f"  预估成本: ¥{stats['estimated_cost_cny']:.2f}")
    print("=" * 60)
