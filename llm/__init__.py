"""
大语言模型模块
提供DeepSeek LLM集成功能
"""

from .deepseek_adapter import ChatDeepSeek, create_deepseek_llm, get_deepseek_llm

__all__ = ['ChatDeepSeek', 'create_deepseek_llm', 'get_deepseek_llm']