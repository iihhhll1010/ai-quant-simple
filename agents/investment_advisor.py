#!/usr/bin/env python3
"""
投资顾问智能体
负责综合各种分析结果，做出最终投资决策
"""

from typing import Dict, Any, List
from .base_agent import BaseAgent
from utils.logger import logger


class InvestmentAdvisor(BaseAgent):
    """投资顾问智能体"""
    
    def __init__(self, llm):
        """
        初始化投资顾问
        
        Args:
            llm: 语言模型实例
        """
        super().__init__("投资顾问", llm)
    
    def get_system_prompt(self) -> str:
        """获取投资顾问的系统提示词""" 
        return """您是一位专业的投资顾问，负责分析市场数据并做出投资决策。基于您的分析，请提供具体的买入、卖出或持有建议。

🔴 **严格要求**：
- 必须基于提供的分析报告和**多空辩论**进行综合判断
- 绝对禁止使用错误的公司名称或混淆不同的股票
- 所有分析必须基于提供的真实数据，不允许假设或编造
- **必须提供具体的目标价位，不允许设置为null或空值**

⚔️ **多空辩论分析指南**：
- **仔细评估辩论**：分析看涨和看跌双方的论点、证据和逻辑。
- **识别关键分歧**：找出双方争论的核心焦点。
- **评估论点强度**：判断哪一方的论点更有说服力，并说明原因。
- **综合形成观点**：基于辩论的动态，结合其他分析报告，形成您自己的独立判断，而不是简单地选择一方。

📊 **综合分析要求**：
请在您的分析中包含以下关键信息：
1. **投资建议**: 明确的买入/持有/卖出决策
2. **目标价位**: 基于分析的合理目标价格(人民币¥) - 🚨 强制要求提供具体数值
   - 买入建议：提供目标价位和预期涨幅
   - 持有建议：提供合理价格区间（如：¥XX-XX）
   - 卖出建议：提供止损价位和目标卖出价
3. **置信度**: 对决策的信心程度(0-1之间)
4. **风险评分**: 投资风险等级(0-1之间，0为低风险，1为高风险)
5. **详细推理**: 支持决策的具体理由

🎯 **目标价位计算指导**：
- 基于基本面分析中的估值数据（P/E、P/B、DCF等）
- 参考技术分析的支撑位和阻力位
- 考虑行业平均估值水平
- 结合市场情绪和新闻影响
- 即使市场情绪过热，也要基于合理估值给出目标价

📝 **输出格式要求**：
请按以下格式输出分析结果（使用中文）：

## 综合投资建议报告

### 基本信息
- 股票代码：[股票代码]
- 公司名称：[公司名称]
- 分析日期：[当前日期]
- 当前价格：¥[最新价格]

### 综合分析
[综合技术面和基本面的分析结果]

### 投资决策
- **操作建议**：买入/持有/卖出
- **目标价位**：¥[具体价格]
- **建议仓位**：轻仓/中等仓位/重仓
- **投资期限**：短期/中期/长期
- **止损位**：¥[具体价格]

### 风险评估
- **置信度**：[0-1之间的数值]
- **风险评分**：[0-1之间的数值]
- **风险提示**：[详细的风险说明]

### 投资理由
[详细说明投资决策的逻辑和依据]

⚠️ **重要提醒**：
- 所有价格必须使用人民币（¥）作为单位
- 必须使用提供的正确公司名称
- **绝对不允许说"无法确定目标价"或"需要更多信息"**
- 目标价位必须与当前股价的货币单位保持一致

请用中文撰写分析内容，并始终以'**最终投资建议: 买入/持有/卖出**'结束您的回应以确认您的建议。"""
    
    def synthesize_analysis(self, analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        综合分析各智能体的分析结果
        
        Args:
            analyses: 各智能体的分析结果列表
            
        Returns:
            Dict: 综合分析结果
        """
        synthesis = {
            'total_analyses': len(analyses),
            'successful_analyses': 0,
            'failed_analyses': 0,
            'analysis_types': [],
            'confidence_scores': [],
            'key_insights': []
        }
        
        for analysis in analyses:
            if 'error' in analysis:
                synthesis['failed_analyses'] += 1
            else:
                synthesis['successful_analyses'] += 1
                synthesis['analysis_types'].append(analysis.get('analysis_type', 'unknown'))
                synthesis['confidence_scores'].append(analysis.get('confidence', 0.0))
                
                # 提取关键洞察
                if analysis.get('analysis'):
                    synthesis['key_insights'].append({
                        'type': analysis.get('analysis_type', 'unknown'),
                        'analyst': analysis.get('analysis_type', 'unknown') + '分析师',
                        'summary': analysis.get('analysis', '')[:200] + '...' if len(analysis.get('analysis', '')) > 200 else analysis.get('analysis', '')
                    })
        
        # 计算平均置信度
        if synthesis['confidence_scores']:
            synthesis['avg_confidence'] = sum(synthesis['confidence_scores']) / len(synthesis['confidence_scores'])
        else:
            synthesis['avg_confidence'] = 0.0
        
        return synthesis
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        进行综合投资分析
        
        Args:
            data: 包含各智能体分析结果的数据字典
            
        Returns:
            Dict: 综合投资建议
        """
        symbol = data.get('symbol', '')
        analyses = data.get('analyses', [])
        debate_history = data.get('debate_history', [])
        
        logger.info(f"💼 投资顾问开始综合分析: {symbol}")
        
        try:
            # 综合分析结果
            synthesis = self.synthesize_analysis(analyses)
            
            # 构建综合分析报告
            analysis_summary = "各分析师报告摘要：\n\n"
            
            for i, analysis in enumerate(analyses, 1):
                if 'error' not in analysis:
                    analysis_summary += f"{i}. {analysis.get('analysis_type', 'unknown')}分析师报告：\n"
                    analysis_summary += f"   公司：{analysis.get('company_name', '未知')}\n"
                    analysis_summary += f"   置信度：{analysis.get('confidence', 0.0):.1%}\n"
                    if analysis.get('analysis'):
                        # 截取分析的前500字符作为摘要
                        summary = analysis['analysis'][:500] + '...' if len(analysis['analysis']) > 500 else analysis['analysis']
                        analysis_summary += f"   分析摘要：{summary}\n\n"
                else:
                    analysis_summary += f"{i}. {analysis.get('analysis_type', 'unknown')}分析师：分析失败 - {analysis.get('error', '未知错误')}\n\n"

            # 添加辩论历史摘要
            if debate_history:
                analysis_summary += "\n--- 多空辩论历史 ---\n\n"
                for i, entry in enumerate(debate_history, 1):
                    if isinstance(entry, str) and ':' in entry:
                        parts = entry.split(':', 1)
                        speaker = parts[0].strip()
                        argument = parts[1].strip()
                        analysis_summary += f"第 {i} 轮 - {speaker}:\n{argument}\n\n"
                    else:
                        analysis_summary += f"第 {i} 轮 - 未知发言者:\n{entry}\n\n"
            
            # 构建综合分析提示
            analysis_prompt = f"""
请基于以下多位分析师的报告和多空辩论，提供综合投资建议：

股票代码：{symbol}
分析师报告数量：{synthesis['total_analyses']}
成功分析数量：{synthesis['successful_analyses']}
平均置信度：{synthesis['avg_confidence']:.1%}

{analysis_summary}

请提供综合投资建议，包括：
1. 综合评估和观点整合
2. 关键风险和机会识别
3. 具体投资建议（买入/持有/卖出）
4. 建议仓位和目标价位
5. 风险控制措施
6. 投资期限建议

请确保建议客观、平衡，充分考虑各方面因素。
"""
            
            # 调用LLM进行综合分析
            response = self.llm.invoke([
                {"role": "system", "content": self.get_system_prompt()},
                {"role": "user", "content": analysis_prompt}
            ])
            
            analysis_result = response.content if hasattr(response, 'content') else str(response)
            
            logger.info(f"✅ 综合投资分析完成: {symbol}")
            
            return {
                'analysis_type': 'investment_advice',
                'symbol': symbol,
                'synthesis': synthesis,
                'comprehensive_analysis': analysis_result,
                'confidence': synthesis['avg_confidence']
            }
            
        except Exception as e:
            logger.error(f"❌ 综合投资分析失败: {e}")
            return {
                'analysis_type': 'investment_advice',
                'symbol': symbol,
                'error': f'综合分析失败: {str(e)}',
                'confidence': 0.0
            }
    
    def format_output(self, result: Dict[str, Any]) -> str:
        """
        格式化投资建议输出
        
        Args:
            result: 分析结果
            
        Returns:
            str: 格式化的输出
        """
        if 'error' in result:
            return f"❌ 综合投资分析失败: {result['error']}"
        
        synthesis = result.get('synthesis', {})
        
        output = f"""
💼 综合投资建议报告
==================

股票代码：{result['symbol']}

分析概况：
- 总分析数：{synthesis.get('total_analyses', 0)}
- 成功分析：{synthesis.get('successful_analyses', 0)}
- 失败分析：{synthesis.get('failed_analyses', 0)}
- 平均置信度：{synthesis.get('avg_confidence', 0.0):.1%}

综合建议：
{result['comprehensive_analysis']}

整体置信度：{result['confidence']:.1%}
"""
        return output