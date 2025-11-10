#!/usr/bin/env python3
"""
AI量化交易系统 - 简化版
主入口文件，整合数据获取、多智能体协作和AI分析功能
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.config import ConfigManager
from utils.logger import logger
from data.akshare_provider import AKShareProvider
from llm.deepseek_adapter import get_deepseek_llm
from agents.multi_agent_system import MultiAgentSystem


class AIQuantSystem:
    """AI量化交易系统主类"""
    
    def __init__(self):
        """初始化系统"""
        logger.info("🚀 初始化AI量化交易系统...")
        
        # 初始化配置管理器
        self.config = ConfigManager()
        
        # 验证必要的配置
        if not self.config.validate_required_keys():
            logger.error("❌ 配置验证失败，请检查环境变量设置")
            sys.exit(1)
        
        # 初始化数据提供器
        logger.info("📊 初始化数据提供器...")
        self.data_provider = AKShareProvider()
        
        # 初始化LLM
        logger.info("🤖 初始化DeepSeek LLM...")
        self.llm = get_deepseek_llm()
        
        # 初始化多智能体系统
        logger.info("👥 初始化多智能体系统...")
        self.multi_agent_system = MultiAgentSystem(self.llm, self.data_provider)
        
        logger.info("✅ 系统初始化完成！")
    
    def analyze_stock(
        self, 
        symbol: str, 
        days: int = 90,
        end_date: Optional[str] = None
    ) -> dict:
        """
        分析指定股票
        
        Args:
            symbol: 股票代码（如：000001.SZ, 600000.SH）
            days: 分析天数，默认90天
            end_date: 结束日期，默认为今天
            
        Returns:
            dict: 分析结果
        """
        logger.info(f"🎯 开始分析股票: {symbol}")
        
        # 设置日期范围
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        start_date = (datetime.strptime(end_date, '%Y-%m-%d') - timedelta(days=days)).strftime('%Y-%m-%d')
        
        try:
            # 执行多智能体分析
            result = self.multi_agent_system.analyze_stock(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date
            )
            
            logger.info(f"✅ 股票分析完成: {symbol}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 股票分析失败: {e}")
            raise
    
    def generate_report(self, analysis_result: dict) -> str:
        """
        生成分析报告
        
        Args:
            analysis_result: 分析结果
            
        Returns:
            str: 格式化的报告
        """
        return self.multi_agent_system.format_report(analysis_result)
    
    def quick_analysis(self, symbol: str) -> None:
        """
        快速分析并打印报告
        
        Args:
            symbol: 股票代码
        """
        try:
            # 执行分析
            result = self.analyze_stock(symbol)
            
            # 生成并打印报告
            report = self.generate_report(result)
            print(report)
            
            # 保存报告到文件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"analysis_report_{symbol}_{timestamp}.md"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report)
            
            logger.info(f"📄 报告已保存到: {filename}")
            
        except Exception as e:
            logger.error(f"❌ 快速分析失败: {e}")
            print(f"分析失败: {e}")


def validate_stock_code(stock_code: str) -> bool:
    """
    验证股票代码格式
    
    Args:
        stock_code: 股票代码
        
    Returns:
        bool: 是否为有效格式
    """
    import re
    
    # A股股票代码格式：6位数字.SH/SZ
    pattern = r'^\d{6}$'
    return bool(re.match(pattern, stock_code.upper()))


def get_stock_input() -> str:
    """
    获取用户输入的股票代码
    
    Returns:
        str: 验证后的股票代码
    """
    print("\n📝 请输入股票代码")
    print("💡 支持格式：")
    print("   - 上海证券交易所：600000.SH")
    print("   - 深圳证券交易所：000001.SZ")
    print("   - 输入 'quit' 或 'exit' 退出程序")
    
    while True:
        stock_code = input("\n🔍 请输入股票代码: ").strip()
        
        # 检查退出命令
        if stock_code.lower() in ['quit', 'exit', 'q']:
            print("👋 程序退出")
            sys.exit(0)
        
        # 验证股票代码格式
        if validate_stock_code(stock_code):
            return stock_code.upper()
        else:
            print("❌ 股票代码格式不正确！")
            print("   请输入正确格式，例如：000001.SZ 或 600000.SH")


def show_menu():
    """显示主菜单"""
    print("\n" + "=" * 60)
    print("🤖 AI量化交易系统 - 简化版")
    print("=" * 60)
    print("📊 功能菜单：")
    print("   1. 快速分析 - 分析指定股票（默认90天数据）")
    print("   2. 详细分析 - 自定义分析时间范围")
    print("   3. 退出程序")
    print("-" * 60)


def main():
    """主函数"""
    try:
        # 初始化系统
        print("🚀 正在初始化AI量化交易系统...")
        system = AIQuantSystem()
        print("✅ 系统初始化完成！")
        
        while True:
            show_menu()
            
            try:
                choice = input("\n🔢 请选择功能 (1-3): ").strip()
                
                if choice == '1':
                    # 快速分析
                    stock_code = get_stock_input()
                    print(f"\n📊 开始分析股票：{stock_code}")
                    print("-" * 40)
                    system.quick_analysis(stock_code)
                    print(f"\n🎉 {stock_code} 分析完成！")
                    
                elif choice == '2':
                    # 详细分析
                    stock_code = get_stock_input()
                    
                    print("\n📅 请设置分析参数：")
                    try:
                        days = input("分析天数 (默认90天，直接回车使用默认值): ").strip()
                        days = int(days) if days else 90
                        
                        end_date = input("结束日期 (格式：YYYY-MM-DD，直接回车使用今天): ").strip()
                        end_date = end_date if end_date else None
                        
                        print(f"\n📊 开始详细分析股票：{stock_code}")
                        print(f"📅 分析天数：{days}天")
                        print(f"📅 结束日期：{end_date or '今天'}")
                        print("-" * 40)
                        
                        result = system.analyze_stock(stock_code, days, end_date)
                        report = system.generate_report(result)
                        
                        # 保存报告
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"analysis_report_{stock_code}_{timestamp}.md"
                        
                        with open(filename, 'w', encoding='utf-8') as f:
                            f.write(report)
                        
                        print(f"\n🎉 {stock_code} 详细分析完成！")
                        print(f"📄 报告已保存至：{filename}")
                        
                    except ValueError:
                        print("❌ 输入格式错误，请输入有效的数字")
                        continue
                    except Exception as e:
                        print(f"❌ 分析过程中出现错误：{e}")
                        continue
                
                elif choice == '3':
                    print("👋 感谢使用AI量化交易系统，再见！")
                    break
                    
                else:
                    print("❌ 无效选择，请输入 1-3 之间的数字")
                    
            except KeyboardInterrupt:
                print("\n👋 用户中断，程序退出")
                break
                
    except KeyboardInterrupt:
        print("\n👋 用户中断，程序退出")
    except Exception as e:
        logger.error(f"❌ 程序运行失败: {e}")
        print(f"❌ 程序运行失败: {e}")
        print("\n💡 使用说明：")
        print("   1. 请确保已正确配置 .env 文件中的 DEEPSEEK_API_KEY")
        print("   2. 检查网络连接是否正常")
        print("   3. 如问题持续，请查看日志文件获取详细信息")


if __name__ == "__main__":
    main()