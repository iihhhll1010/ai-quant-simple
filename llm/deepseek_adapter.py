#!/usr/bin/env python3
"""
DeepSeek LLM适配器
"""

import os
from typing import Any, Dict, List, Optional, Union
from utils.logger import logger


class ChatDeepSeek:
    """
    简化版DeepSeek聊天模型适配器
    
    提供与DeepSeek API的接口，支持基本的聊天功能
    """
    
    def __init__(
        self,
        model: str = "deepseek-chat",
        api_key: Optional[str] = None,
        base_url: str = "https://api.deepseek.com",
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        """
        初始化DeepSeek适配器
        
        Args:
            model: 模型名称，默认为deepseek-chat
            api_key: API密钥，如果不提供则从环境变量DEEPSEEK_API_KEY获取
            base_url: API基础URL
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数
        """
        
        # 获取API密钥
        if api_key is None:
            api_key = os.getenv("DEEPSEEK_API_KEY")
            if not api_key:
                raise ValueError("DeepSeek API密钥未找到。请设置DEEPSEEK_API_KEY环境变量或传入api_key参数。")
        
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # 初始化OpenAI客户端（DeepSeek兼容OpenAI API）
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=api_key,
                base_url=base_url
            )
            logger.info(f"✅ DeepSeek适配器初始化成功: {model}")
        except ImportError:
            logger.error("❌ 请安装openai库: pip install openai")
            raise
        except Exception as e:
            logger.error(f"❌ DeepSeek适配器初始化失败: {e}")
            raise
    
    def invoke(self, messages: List[Dict[str, str]]) -> Any:
        """
        调用DeepSeek模型生成响应
        
        Args:
            messages: 消息列表，格式为[{"role": "user", "content": "..."}]
            
        Returns:
            响应对象
        """
        try:
            # 转换消息格式
            formatted_messages = []
            for msg in messages:
                if isinstance(msg, dict):
                    formatted_messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", "")
                    })
                else:
                    # 如果是字符串，默认作为用户消息
                    formatted_messages.append({
                        "role": "user",
                        "content": str(msg)
                    })
            
            # 调用DeepSeek API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # 创建响应对象
            class Response:
                def __init__(self, content):
                    self.content = content
            
            return Response(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"❌ DeepSeek API调用失败: {e}")
            # 返回错误响应
            class ErrorResponse:
                def __init__(self, error_msg):
                    self.content = f"抱歉，AI分析服务暂时不可用。错误信息: {error_msg}"
            
            return ErrorResponse(str(e))
    
    def __call__(self, messages: List[Dict[str, str]]) -> Any:
        """
        使对象可调用
        
        Args:
            messages: 消息列表
            
        Returns:
            响应对象
        """
        return self.invoke(messages)


def create_deepseek_llm(
    model: str = "deepseek-chat",
    temperature: float = 0.1,
    max_tokens: Optional[int] = None
) -> ChatDeepSeek:
    """
    创建DeepSeek LLM实例
    
    Args:
        model: 模型名称
        temperature: 温度参数
        max_tokens: 最大token数
        
    Returns:
        ChatDeepSeek: DeepSeek实例
    """
    try:
        return ChatDeepSeek(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )
    except Exception as e:
        logger.error(f"❌ 创建DeepSeek LLM失败: {e}")
        raise


# 兼容性函数
def get_deepseek_llm() -> ChatDeepSeek:
    """
    获取DeepSeek LLM实例（兼容性函数）
    
    Returns:
        ChatDeepSeek: DeepSeek实例
    """
    return create_deepseek_llm()