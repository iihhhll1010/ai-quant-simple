#!/usr/bin/env python3
"""
市场分析师智能体
负责技术分析和市场趋势分析
"""

from typing import Dict, Any
from .base_agent import BaseAgent
from utils.logger import logger
from utils.technical_indicators import TechnicalIndicators
import pandas as pd


class MarketAnalyst(BaseAgent):
    """市场分析师智能体"""
    
    def __init__(self, llm, data_provider):
        """
        初始化市场分析师
        
        Args:
            llm: 语言模型实例
            data_provider: 数据提供器
        """
        super().__init__("市场分析师", llm)
        self.data_provider = data_provider
    
    def get_system_prompt(self) -> str:
        """获取市场分析师的系统提示词"""
        return """你是一位专业的股票技术分析师。你的任务是分析股票的技术面，包括价格趋势、技术指标、成交量等，并提供基于技术分析的投资建议。

📊 **技术分析要求**：
1. **趋势分析**：分析股价的短期、中期和长期趋势
2. **技术指标分析**：
   - 移动平均线（MA5、MA10、MA20、MA60）
   - 相对强弱指数（RSI）
   - MACD指标
   - 成交量分析
   - 布林带分析
3. **支撑阻力位**：识别关键的支撑位和阻力位
4. **价格形态**：分析K线形态和价格模式
5. **成交量分析**：分析成交量与价格的关系

📝 **输出格式要求**：
请按以下格式输出分析结果（使用中文）：

## 技术分析报告

### 基本信息
- 股票代码：[股票代码]
- 分析日期：[当前日期]
- 当前价格：[最新价格]

### 趋势分析
[分析股价的整体趋势，包括短期、中期、长期趋势]

### 技术指标分析
[详细分析各项技术指标的表现和信号]

### 支撑阻力位
[识别关键的支撑位和阻力位]

### 成交量分析
[分析成交量的变化和意义]

### 技术面总结
[综合技术分析的结论]

### 投资建议
- **操作建议**：买入/持有/卖出
- **风险提示**：[相关风险提醒]

请确保分析客观、专业，基于实际数据进行分析。"""
    
    def calculate_technical_indicators(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        计算技术指标 - 使用标准技术指标计算模块
        
        Args:
            data: 股票数据DataFrame
            
        Returns:
            Dict: 技术指标字典
        """
        logger.info("📊 开始计算技术指标...")
        
        # 使用标准技术指标计算模块
        indicators = TechnicalIndicators.calculate_all_indicators(data)
        
        logger.info(f"✅ 技术指标计算完成，共 {len(indicators)} 个指标")
        return indicators
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        进行市场技术分析
        
        Args:
            data: 包含股票代码、日期等信息的数据字典
            
        Returns:
            Dict: 市场分析结果
        """
        symbol = data.get('symbol', '')
        start_date = data.get('start_date', '2024-01-01')
        end_date = data.get('end_date', '2024-12-31')
        
        logger.info(f"📈 市场分析师开始分析: {symbol}")
        
        try:
            # 获取股票数据
            stock_data = self.data_provider.get_stock_data(symbol, start_date, end_date)
            stock_info = self.data_provider.get_stock_info(symbol)
            
            if stock_data is None or stock_data.empty:
                logger.warning(f"⚠️ 无法获取股票数据: {symbol}")
                return {
                    'analysis_type': 'market',
                    'symbol': symbol,
                    'company_name': stock_info.get('name', f'股票{symbol}'),
                    'error': '无法获取股票数据',
                    'recommendation': '暂停',
                    'confidence': 0.0
                }
            
            # 计算技术指标
            indicators = self.calculate_technical_indicators(stock_data)
            
            # 格式化股票数据
            formatted_data = self.data_provider.format_stock_data(symbol, stock_data, start_date, end_date)
            
            # 构建技术指标摘要
            tech_summary = TechnicalIndicators.format_indicators_summary(indicators)
            
            # 构建分析提示
            analysis_prompt = f"""
请对以下股票进行市场技术分析：

公司信息：
- 股票代码：{symbol}
- 公司名称：{stock_info.get('name', f'股票{symbol}')}

{tech_summary}

历史数据：
{formatted_data}

请提供详细的市场技术分析，包括：
1. 价格趋势分析（上升/下降/横盘）
2. 技术指标解读（MA、RSI、MACD、KDJ、布林带等）
3. 支撑位和阻力位分析
4. 成交量分析
5. 短期和中期交易建议
6. 买卖时机判断
7. 风险提示和止损建议

请确保分析客观、专业，并提供具体的交易建议。
"""
            
            # 调用LLM进行分析
            response = self.llm.invoke([
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ])
            
            analysis_result = response.content if hasattr(response, 'content') else str(response)
            
            logger.info(f"✅ 市场分析完成: {symbol}")
            
            return {
                'analysis_type': 'market',
                'symbol': symbol,
                'company_name': stock_info.get('name', f'股票{symbol}'),
                'analysis': analysis_result,
                'technical_indicators': indicators,
                'data_summary': f"分析了{len(stock_data)}条数据记录",
                'confidence': 0.8
            }
            
        except Exception as e:
            logger.error(f"❌ 市场分析失败: {e}")
            return {
                'analysis_type': 'market',
                'symbol': symbol,
                'company_name': stock_info.get('name', f'股票{symbol}') if 'stock_info' in locals() else f'股票{symbol}',
                'error': f'分析失败: {str(e)}',
                'recommendation': '暂停',
                'confidence': 0.0
            }
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """
        格式化市场分析输出
        
        Args:
            result: 分析结果
            
        Returns:
            str: 格式化的输出
        """
        if 'error' in result:
            return f"❌ 市场分析失败: {result['error']}"
        
        output = f"""
📈 市场技术分析报告
==================

股票信息：
- 代码：{result['symbol']}
- 名称：{result['company_name']}
- 数据：{result.get('data_summary', '无数据摘要')}

技术指标：
"""
        
        # 添加技术指标信息
        indicators = result.get('technical_indicators', {})
        if indicators.get('current_price'):
            output += f"- 当前价格：¥{indicators['current_price']:.2f}\n"
        if indicators.get('price_change_pct'):
            change_symbol = "+" if indicators['price_change_pct'] > 0 else ""
            output += f"- 日涨跌幅：{change_symbol}{indicators['price_change_pct']:.2f}%\n"
        if indicators.get('RSI'):
            rsi_status = "超买" if indicators['RSI'] > 70 else "超卖" if indicators['RSI'] < 30 else "中性"
            output += f"- RSI指标：{indicators['RSI']:.1f} ({rsi_status})\n"
        if indicators.get('MACD'):
            macd_trend = "看涨" if indicators['MACD'] > 0 else "看跌"
            output += f"- MACD：{indicators['MACD']:.4f} ({macd_trend})\n"
        if indicators.get('KDJ_K'):
            output += f"- KDJ：K={indicators['KDJ_K']:.1f}, D={indicators['KDJ_D']:.1f}, J={indicators['KDJ_J']:.1f}\n"
        
        output += f"""
分析结果：
{result['analysis']}

置信度：{result['confidence']:.1%}
"""
        return output