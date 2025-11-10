#!/usr/bin/env python3
"""
基本面分析师智能体
负责股票基本面分析，评估公司内在价值
"""

from typing import Dict, Any
from .base_agent import BaseAgent
from utils.logger import logger


class FundamentalsAnalyst(BaseAgent):
    """基本面分析师智能体"""
    
    def __init__(self, llm, data_provider):
        """
        初始化基本面分析师
        
        Args:
            llm: 语言模型实例
            data_provider: 数据提供器
        """
        super().__init__("基本面分析师", llm)
        self.data_provider = data_provider
    
    def get_system_prompt(self) -> str:
        """获取基本面分析师的系统提示词"""
        return """你是一位专业的股票基本面分析师。你的任务是对股票进行深度的基本面分析，评估公司的内在价值，并提供基于基本面的投资建议。

📊 **基本面分析要求**：
1. **财务健康度分析**：
   - 盈利能力（ROE、ROA、净利润率等）
   - 偿债能力（资产负债率、流动比率等）
   - 成长性（营收增长率、净利润增长率等）
   - 运营效率（存货周转率、应收账款周转率等）

2. **估值分析**：
   - PE估值（市盈率分析）
   - PB估值（市净率分析）
   - PEG估值（市盈率相对盈利增长比率）
   - DCF估值（现金流折现模型，如果数据充足）

3. **合理价位区间计算**：
   - 基于PE估值的价格区间
   - 基于PB估值的价格区间
   - 基于行业平均估值的价格区间
   - 综合估值的合理价格区间

📝 **输出格式要求**：
请按以下格式输出分析结果（使用中文）：

## 基本面分析报告

### 基本信息
- 股票代码：[股票代码]
- 公司名称：[公司名称]
- 分析日期：[当前日期]
- 当前价格：¥[最新价格]

### 财务健康度分析
[详细分析公司的财务状况，包括盈利能力、偿债能力、营运能力、成长能力]

### 估值分析
[详细的估值分析，包括PE、PB、PEG等指标的分析]

### 合理价位区间
- **基于PE估值**：¥[价格区间]
- **基于PB估值**：¥[价格区间]
- **综合估值区间**：¥[价格区间]
- **目标价位**：¥[具体价格]

### 基本面总结
[综合基本面分析的结论]

### 投资建议
- **操作建议**：买入/持有/卖出
- **投资理由**：[详细说明投资逻辑]
- **风险提示**：[相关风险提醒]

⚠️ **重要提醒**：
- 必须基于实际的财务数据进行分析
- 所有价格必须使用人民币（¥）作为单位
- 必须提供具体的目标价位，不允许设置为null或空值
- 估值分析必须有具体的计算依据和逻辑

请确保分析客观、专业，基于实际数据进行分析。"""
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        进行基本面分析
        
        Args:
            data: 包含股票代码、日期等信息的数据字典
            
        Returns:
            Dict: 基本面分析结果
        """
        symbol = data.get('symbol', '')
        start_date = data.get('start_date', '2024-01-01')
        end_date = data.get('end_date', '2024-12-31')
        
        logger.info(f"📊 基本面分析师开始分析: {symbol}")
        
        try:
            # 获取股票数据
            stock_data = self.data_provider.get_stock_data(symbol, start_date, end_date)
            stock_info = self.data_provider.get_stock_info(symbol)
            
            # 🆕 获取财务数据
            financial_data = None
            try:
                financial_data = self.data_provider.get_financial_data(symbol)
                logger.info(f"✅ 成功获取财务数据: {symbol}")
            except Exception as e:
                logger.warning(f"⚠️ 财务数据获取失败: {e}")
            
            if stock_data is None or stock_data.empty:
                logger.warning(f"⚠️ 无法获取股票数据: {symbol}")
                return {
                    'analysis_type': 'fundamentals',
                    'symbol': symbol,
                    'company_name': stock_info.get('name', f'股票{symbol}'),
                    'error': '无法获取股票数据',
                    'recommendation': '暂停',
                    'confidence': 0.0
                }
            
            # 格式化股票数据
            formatted_data = self.data_provider.format_stock_data(symbol, stock_data, start_date, end_date)
            
            # 🆕 格式化财务数据
            financial_summary = self._format_financial_data(financial_data) if financial_data else "财务数据暂时无法获取"
            
            # 构建分析提示
            analysis_prompt = f"""
请对以下股票进行基本面分析：

公司信息：
- 股票代码：{symbol}
- 公司名称：{stock_info.get('name', f'股票{symbol}')}

股票数据：
{formatted_data}

财务数据：
{financial_summary}

请提供详细的基本面分析，包括：
1. 公司基本情况评估
2. 财务指标分析（基于可获得的数据）
3. 估值分析和合理价位区间
4. 投资建议和理由
5. 风险提示

请确保分析客观、专业，并提供具体的投资建议。
"""
            
            # 调用LLM进行分析
            response = self.llm.invoke([
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ])
            
            analysis_result = response.content if hasattr(response, 'content') else str(response)
            
            logger.info(f"✅ 基本面分析完成: {symbol}")
            
            return {
                'analysis_type': 'fundamentals',
                'symbol': symbol,
                'company_name': stock_info.get('name', f'股票{symbol}'),
                'analysis': analysis_result,
                'data_summary': f"分析了{len(stock_data)}条价格数据记录" + (f"，包含财务数据" if financial_data else ""),
                'has_financial_data': financial_data is not None,
                'confidence': 0.9 if financial_data else 0.7  # 有财务数据时置信度更高
            }
            
        except Exception as e:
            logger.error(f"❌ 基本面分析失败: {e}")
            return {
                'analysis_type': 'fundamentals',
                'symbol': symbol,
                'company_name': stock_info.get('name', f'股票{symbol}') if 'stock_info' in locals() else f'股票{symbol}',
                'error': f'分析失败: {str(e)}',
                'recommendation': '暂停',
                'confidence': 0.0
            }
    
    def _format_financial_data(self, financial_data: Dict[str, Any]) -> str:
        """
        格式化财务数据为可读格式
        
        Args:
            financial_data: 财务数据字典
            
        Returns:
            str: 格式化的财务数据摘要
        """
        if not financial_data:
            return "财务数据不可用"
        
        summary_parts = []
        
        # 主要财务指标 - 适配AKShare的实际数据结构
        main_indicators = financial_data.get('main_indicators')
        if main_indicators is not None and not main_indicators.empty:
            summary_parts.append("📈 主要财务指标（最新）：")
            
            # 获取最新的日期列（第一个非'选项'和'指标'的列）
            date_columns = [col for col in main_indicators.columns if col not in ['选项', '指标']]
            if date_columns:
                latest_date = date_columns[0]  # 最新的日期
                
                # 定义需要提取的关键指标
                key_indicators = [
                    '归母净利润',
                    '营业总收入', 
                    '营业成本',
                    '净利润',
                    '扣非净利润',
                    '股东权益合计(净资产)',
                    '经营现金流量净额',
                    '基本每股收益',
                    '每股净资产'
                ]
                
                for indicator in key_indicators:
                    # 查找对应的指标行
                    indicator_row = main_indicators[main_indicators['指标'] == indicator]
                    if not indicator_row.empty and latest_date in indicator_row.columns:
                        value = indicator_row[latest_date].iloc[0]
                        if value is not None and str(value) != 'nan':
                            # 格式化数值显示
                            if indicator in ['基本每股收益', '每股净资产']:
                                summary_parts.append(f"  - {indicator}: {float(value):.2f}元")
                            elif '每股' in indicator:
                                summary_parts.append(f"  - {indicator}: {float(value):.2f}")
                            else:
                                # 转换为亿元单位显示
                                value_in_yi = float(value) / 1e8
                                summary_parts.append(f"  - {indicator}: {value_in_yi:.2f}亿元")
        
        # 资产负债表
        balance_sheet = financial_data.get('balance_sheet')
        if balance_sheet is not None and not balance_sheet.empty:
            summary_parts.append("\n💰 资产负债表（最新）：")
            date_columns = [col for col in balance_sheet.columns if col not in ['选项', '指标']]
            if date_columns:
                latest_date = date_columns[0]
                balance_indicators = ['总资产', '总负债', '股东权益合计']
                
                for indicator in balance_indicators:
                    indicator_row = balance_sheet[balance_sheet['指标'] == indicator]
                    if not indicator_row.empty and latest_date in indicator_row.columns:
                        value = indicator_row[latest_date].iloc[0]
                        if value is not None and str(value) != 'nan':
                            value_in_yi = float(value) / 1e8
                            summary_parts.append(f"  - {indicator}: {value_in_yi:.2f}亿元")
        
        # 利润表
        income_statement = financial_data.get('income_statement')
        if income_statement is not None and not income_statement.empty:
            summary_parts.append("\n📊 利润表（最新）：")
            date_columns = [col for col in income_statement.columns if col not in ['选项', '指标']]
            if date_columns:
                latest_date = date_columns[0]
                income_indicators = ['营业收入', '营业利润', '净利润']
                
                for indicator in income_indicators:
                    indicator_row = income_statement[income_statement['指标'] == indicator]
                    if not indicator_row.empty and latest_date in indicator_row.columns:
                        value = indicator_row[latest_date].iloc[0]
                        if value is not None and str(value) != 'nan':
                            value_in_yi = float(value) / 1e8
                            summary_parts.append(f"  - {indicator}: {value_in_yi:.2f}亿元")
        
        # 现金流量表
        cash_flow = financial_data.get('cash_flow')
        if cash_flow is not None and not cash_flow.empty:
            summary_parts.append("\n💸 现金流量表（最新）：")
            date_columns = [col for col in cash_flow.columns if col not in ['选项', '指标']]
            if date_columns:
                latest_date = date_columns[0]
                cash_indicators = ['经营活动产生的现金流量净额', '投资活动产生的现金流量净额', '筹资活动产生的现金流量净额']
                
                for indicator in cash_indicators:
                    indicator_row = cash_flow[cash_flow['指标'] == indicator]
                    if not indicator_row.empty and latest_date in indicator_row.columns:
                        value = indicator_row[latest_date].iloc[0]
                        if value is not None and str(value) != 'nan':
                            value_in_yi = float(value) / 1e8
                            summary_parts.append(f"  - {indicator}: {value_in_yi:.2f}亿元")
        
        if not summary_parts:
            return "财务数据格式无法解析，但数据已成功获取"
        
        return "\n".join(summary_parts)
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """
        格式化基本面分析输出
        
        Args:
            result: 分析结果
            
        Returns:
            str: 格式化的输出
        """
        if 'error' in result:
            return f"❌ 基本面分析失败: {result['error']}"
        
        financial_status = "✅ 包含财务数据" if result.get('has_financial_data') else "⚠️ 缺少财务数据"
        
        output = f"""
📊 基本面分析报告
==================

股票信息：
- 代码：{result['symbol']}
- 名称：{result['company_name']}
- 数据：{result.get('data_summary', '无数据摘要')}
- 财务数据：{financial_status}

分析结果：
{result['analysis']}

置信度：{result['confidence']:.1%}
"""
        return output