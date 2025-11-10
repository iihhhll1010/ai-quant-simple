#!/usr/bin/env python3
"""
基础智能体类
定义所有智能体的基本结构和接口
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from utils.logger import logger


class BaseAgent(ABC):
    """基础智能体抽象类"""
    
    def __init__(self, name: str, llm, tools: list = None):
        """
        初始化基础智能体
        
        Args:
            name: 智能体名称
            llm: 语言模型实例
            tools: 可用工具列表
        """
        self.name = name
        self.llm = llm
        self.tools = tools or []
        logger.info(f"🤖 初始化智能体: {self.name}")
    
    @abstractmethod
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析数据并返回结果
        
        Args:
            data: 输入数据
            
        Returns:
            Dict: 分析结果
        """
        pass
    
    def get_system_prompt(self) -> str:
        """
        获取系统提示词
        
        Returns:
            str: 系统提示词
        """
        return f"你是一个专业的{self.name}，请根据提供的数据进行专业分析。"
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """
        格式化输出结果
        
        Args:
            result: 分析结果
            
        Returns:
            str: 格式化的输出
        """
        return str(result)


class AgentState:
    """智能体状态管理类"""

    def __init__(self):
        """初始化智能体状态"""
        self._state: Dict[str, Any] = {
            "company_of_interest": "",
            "trade_date": "",
            "market_report": "",
            "fundamentals_report": "",
            "news_report": "",
            "investment_plan": "",
            "risk_assessment": "",
            "final_decision": "",
            "debate_history": [],
            "debate_turn": 0,
        }
        logger.debug("AgentState initialized with default keys.")

    def update_state(self, key: str, value: Any):
        """
        更新状态

        Args:
            key: 状态键
            value: 状态值
        """
        self._state[key] = value
        logger.debug(f"📊 更新状态: {key} = {value}")

    def get_state(self, key: str, default: Any = None) -> Any:
        """
        获取状态值

        Args:
            key: 状态键
            default: 默认值

        Returns:
            Any: 状态值
        """
        return self._state.get(key, default)

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典

        Returns:
            Dict: 状态字典
        """
        return self._state.copy()