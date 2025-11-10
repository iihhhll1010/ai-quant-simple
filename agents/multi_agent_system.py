#!/usr/bin/env python3
"""
多智能体协作系统
管理各智能体的协作和数据流转，实现简化版的多智能体分析流程
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from .base_agent import AgentState
from .fundamentals_analyst import FundamentalsAnalyst
from .market_analyst import MarketAnalyst
from .investment_advisor import InvestmentAdvisor
from .bullish_researcher import create_bullish_researcher
from .bearish_researcher import create_bearish_researcher
from .debate_manager import DebateManager
from utils.logger import logger


class MultiAgentSystem:
    """多智能体协作系统"""
    
    def __init__(self, llm, data_provider, max_debate_rounds=2):
        """
        初始化多智能体系统
        
        Args:
            llm: 语言模型实例
            data_provider: 数据提供器
            max_debate_rounds (int): 最大辩论轮数
        """
        self.llm = llm
        self.data_provider = data_provider
        self.max_debate_rounds = max_debate_rounds
        
        # 初始化各智能体
        self.fundamentals_analyst = FundamentalsAnalyst(llm, data_provider)
        self.market_analyst = MarketAnalyst(llm, data_provider)
        self.bullish_researcher = create_bullish_researcher(llm)
        self.bearish_researcher = create_bearish_researcher(llm)
        self.investment_advisor = InvestmentAdvisor(llm)
        self.debate_manager = DebateManager(max_rounds=self.max_debate_rounds)
        
        # 智能体列表（按执行顺序）
        self.analysts = [
            self.fundamentals_analyst,
            self.market_analyst
        ]
        
        logger.info("🤖 多智能体系统初始化完成")
        logger.info(f"   - 基本面分析师: {self.fundamentals_analyst.name}")
        logger.info(f"   - 市场分析师: {self.market_analyst.name}")
        logger.info(f"   - 看涨研究员: Bullish Researcher")
        logger.info(f"   - 看跌研究员: Bearish Researcher")
        logger.info(f"   - 投资顾问: {self.investment_advisor.name}")
        logger.info(f"   - 辩论管理器已配置，最大轮数: {self.max_debate_rounds}")
    
    def analyze_stock(
        self, 
        symbol: str, 
        start_date: str = None, 
        end_date: str = None
    ) -> Dict[str, Any]:
        """
        对股票进行多智能体协作分析
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            Dict: 完整的分析结果
        """
        # 设置默认日期
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            # 默认分析最近3个月的数据
            start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
        
        logger.info(f"🚀 开始多智能体协作分析: {symbol} ({start_date} 到 {end_date})")
        
        # 初始化状态
        state = AgentState()
        state.update_state('company_of_interest', symbol)
        state.update_state('trade_date', end_date)
        
        # 准备分析数据
        analysis_data = {
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date
        }
        
        # 存储各智能体的分析结果
        analysis_results = []
        
        # 第一阶段：并行分析（各专业分析师独立分析）
        logger.info("📊 第一阶段：专业分析师并行分析")
        
        for analyst in self.analysts:
            try:
                logger.info(f"   正在执行: {analyst.name}")
                result = analyst.analyze(analysis_data)
                analysis_results.append(result)
                
                # 更新状态
                if result.get('analysis_type') == 'fundamentals':
                    state.update_state('fundamentals_report', result.get('analysis', ''))
                elif result.get('analysis_type') == 'market':
                    state.update_state('market_report', result.get('analysis', ''))
                
                logger.info(f"   ✅ {analyst.name}分析完成")
                
            except Exception as e:
                logger.error(f"   ❌ {analyst.name}分析失败: {e}")
                analysis_results.append({
                    'analysis_type': analyst.name.replace('分析师', '').lower(),
                    'symbol': symbol,
                    'error': f'{analyst.name}分析失败: {str(e)}',
                    'confidence': 0.0
                })

        # 第二阶段：多空辩论
        logger.info("⚔️ 第二阶段：多空辩论")
        debate_history = []
        state.update_state('debate_history', debate_history)
        state.update_state('debate_turn', 0)
        
        last_speaker = "Bullish Researcher" # 辩论由看涨方发起

        while self.debate_manager.should_continue_debate(state):
            current_turn = state.get_state('debate_turn', 0)
            logger.info(f"   - 辩论第 {current_turn + 1} 回合")

            try:
                if last_speaker == "Bearish Researcher":
                    # 看涨方发言
                    logger.info("     - 看涨研究员发言")
                    bull_argument = self.bullish_researcher(state.to_dict())
                    debate_history.append(bull_argument)
                    state.update_state('debate_history', debate_history)
                    last_speaker = "Bullish Researcher"
                else:
                    # 看跌方发言
                    logger.info("     - 看跌研究员发言")
                    bear_argument = self.bearish_researcher(state.to_dict())
                    debate_history.append(bear_argument)
                    state.update_state('debate_history', debate_history)
                    last_speaker = "Bearish Researcher"

            except Exception as e:
                error_message = f"   ❌ 在辩论的第 {current_turn + 1} 回合发生错误: {e}"
                logger.error(error_message)
                debate_history.append({"error": error_message})
                state.update_state('debate_history', debate_history)
                break # 发生错误时终止辩论

            state.update_state('debate_turn', current_turn + 1)
        
        logger.info("   ✅ 辩论结束")

        # 第三阶段：综合决策（投资顾问整合所有分析和辩论）
        logger.info("💼 第三阶段：投资顾问综合决策")
        
        try:
            comprehensive_data = {
                'symbol': symbol,
                'analyses': analysis_results,
                'debate_history': debate_history
            }
            
            investment_advice = self.investment_advisor.analyze(comprehensive_data)
            state.update_state('investment_plan', investment_advice.get('comprehensive_analysis', ''))
            state.update_state('final_decision', investment_advice.get('comprehensive_analysis', ''))
            
            logger.info("   ✅ 投资顾问综合分析完成")
            
        except Exception as e:
            logger.error(f"   ❌ 投资顾问分析失败: {e}")
            investment_advice = {
                'analysis_type': 'investment_advice',
                'symbol': symbol,
                'error': f'综合分析失败: {str(e)}',
                'confidence': 0.0
            }
        
        # 汇总结果
        final_result = {
            'symbol': symbol,
            'analysis_period': f"{start_date} 到 {end_date}",
            'timestamp': datetime.now().isoformat(),
            'individual_analyses': analysis_results,
            'debate': debate_history,
            'investment_advice': investment_advice,
            'state': state.to_dict(),
            'summary': self._generate_summary(symbol, analysis_results, investment_advice)
        }
        
        logger.info(f"🎉 多智能体协作分析完成: {symbol}")
        return final_result
    
    def _generate_summary(
        self, 
        symbol: str, 
        analyses: List[Dict[str, Any]], 
        investment_advice: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        生成分析摘要
        
        Args:
            symbol: 股票代码
            analyses: 各智能体分析结果
            investment_advice: 投资建议
            
        Returns:
            Dict: 分析摘要
        """
        summary = {
            'symbol': symbol,
            'total_analysts': len(analyses),
            'successful_analyses': len([a for a in analyses if 'error' not in a]),
            'failed_analyses': len([a for a in analyses if 'error' in a]),
            'overall_confidence': 0.0,
            'key_findings': []
        }
        
        # 计算整体置信度
        confidences = [a.get('confidence', 0.0) for a in analyses if 'error' not in a]
        if confidences:
            summary['overall_confidence'] = sum(confidences) / len(confidences)
        
        # 提取关键发现
        for analysis in analyses:
            if 'error' not in analysis:
                summary['key_findings'].append({
                    'analyst': analysis.get('analysis_type', 'unknown'),
                    'confidence': analysis.get('confidence', 0.0),
                    'has_analysis': bool(analysis.get('analysis'))
                })
        
        # 添加投资建议摘要
        if 'error' not in investment_advice:
            summary['has_investment_advice'] = True
            summary['advice_confidence'] = investment_advice.get('confidence', 0.0)
        else:
            summary['has_investment_advice'] = False
            summary['advice_error'] = investment_advice.get('error', '未知错误')
        
        return summary
    
    def format_report(self, result: Dict[str, Any]) -> str:
        """
        格式化完整的分析报告
        
        Args:
            result: 分析结果
            
        Returns:
            str: 格式化的报告
        """
        report = f"""
🤖 多智能体股票分析报告
========================

股票信息：{result['symbol']}
分析时间：{result['timestamp']}
分析期间：{result['analysis_period']}

📊 分析概况
-----------
总分析师数：{result['summary']['total_analysts']}
成功分析：{result['summary']['successful_analyses']}
失败分析：{result['summary']['failed_analyses']}
整体置信度：{result['summary']['overall_confidence']:.1%}

"""
        
        # 添加各智能体分析结果
        report += "📋 各智能体分析结果\n"
        report += "-" * 20 + "\n\n"
        
        for i, analysis in enumerate(result['individual_analyses'], 1):
            if 'error' not in analysis:
                report += f"{i}. {analysis.get('analysis_type', 'unknown')}分析师\n"
                report += f"   置信度：{analysis.get('confidence', 0.0):.1%}\n"
                report += f"   分析结果：\n{analysis.get('analysis', '无分析内容')}\n\n"
            else:
                report += f"{i}. {analysis.get('analysis_type', 'unknown')}分析师\n"
                report += f"   状态：❌ 分析失败\n"
                report += f"   错误：{analysis.get('error', '未知错误')}\n\n"
        
        # 添加投资建议
        report += "💼 综合投资建议\n"
        report += "-" * 15 + "\n\n"
        
        investment_advice = result['investment_advice']
        if 'error' not in investment_advice:
            report += f"置信度：{investment_advice.get('confidence', 0.0):.1%}\n\n"
            report += f"{investment_advice.get('comprehensive_analysis', '无投资建议')}\n\n"
        else:
            report += f"❌ 投资建议生成失败：{investment_advice.get('error', '未知错误')}\n\n"
        
        report += "=" * 50 + "\n"
        report += "报告生成完成\n"
        
        return report