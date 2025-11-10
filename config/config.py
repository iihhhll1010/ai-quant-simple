#!/usr/bin/env python3
"""
配置管理器
管理API密钥和基本配置
"""

import os
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv
from pathlib import Path


class ConfigManager:
    """简化版配置管理器"""
    
    def __init__(self):
        # 加载环境变量
        self._load_env_file()
        
        # 默认配置
        self.default_config = {
            # DeepSeek配置
            "deepseek_api_key": os.getenv("DEEPSEEK_API_KEY", ""),
            "deepseek_base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
            "deepseek_model": "deepseek-chat",
            
            # 日志配置
            "log_level": os.getenv("LOG_LEVEL", "INFO"),
            "log_file": os.getenv("LOG_FILE", "logs/app.log"),
            
            # 数据配置
            "data_cache_enabled": os.getenv("DATA_CACHE_ENABLED", "true").lower() == "true",
            "data_cache_expire": int(os.getenv("DATA_CACHE_EXPIRE", "3600")),
            
            # 分析配置
            "max_tokens": 4000,
            "temperature": 0.1,
        }
    
    def _load_env_file(self):
        """加载.env文件"""
        # 尝试从项目根目录加载.env文件
        project_root = Path(__file__).parent.parent
        env_file = project_root / ".env"
        
        if env_file.exists():
            load_dotenv(env_file, override=True)
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self.default_config.get(key, default)
    
    def get_deepseek_config(self) -> Dict[str, Any]:
        """获取DeepSeek配置"""
        return {
            "api_key": self.get("deepseek_api_key"),
            "base_url": self.get("deepseek_base_url"),
            "model": self.get("deepseek_model"),
            "max_tokens": self.get("max_tokens"),
            "temperature": self.get("temperature"),
        }
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return {
            "level": self.get("log_level", "INFO"),
            "file": self.get("log_file", "ai_quant.log"),
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        }
    
    def get_data_config(self) -> Dict[str, Any]:
        """获取数据配置"""
        return {
            "cache_enabled": self.get("cache_enabled", True),
            "cache_expiry": self.get("cache_expiry", 3600)
        }
    
    def validate_required_keys(self, keys: List[str] = None) -> bool:
        """验证必需的配置键"""
        if keys is None:
            keys = ["deepseek_api_key"]  # 默认必需的键
        return self.validate_config(keys)
    
    def validate_config(self, required_keys: List[str] = None) -> bool:
        """验证配置是否完整"""
        if required_keys is None:
            required_keys = ["deepseek_api_key"]
        
        for key in required_keys:
            if not self.get(key):
                print(f"❌ 缺少必要配置: {key}")
                return False
        
        return True


# 全局配置实例
config_manager = ConfigManager()