#!/usr/bin/env python3
"""
技术指标计算模块
提供标准的股票技术指标计算方法
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional
from utils.logger import logger


class TechnicalIndicators:
    """技术指标计算类"""
    
    @staticmethod
    def sma(data: pd.Series, window: int) -> pd.Series:
        """
        简单移动平均线 (Simple Moving Average)
        
        Args:
            data: 价格序列
            window: 窗口期
            
        Returns:
            pd.Series: SMA序列
        """
        return data.rolling(window=window).mean()
    
    @staticmethod
    def ema(data: pd.Series, window: int) -> pd.Series:
        """
        指数移动平均线 (Exponential Moving Average)
        
        Args:
            data: 价格序列
            window: 窗口期
            
        Returns:
            pd.Series: EMA序列
        """
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def rsi(data: pd.Series, window: int = 14) -> pd.Series:
        """
        相对强弱指数 (Relative Strength Index)
        标准RSI计算方法，使用指数移动平均
        
        Args:
            data: 价格序列
            window: 窗口期，默认14
            
        Returns:
            pd.Series: RSI序列
        """
        delta = data.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)
        
        # 使用指数移动平均计算平均收益和损失
        avg_gain = gain.ewm(span=window, adjust=False).mean()
        avg_loss = loss.ewm(span=window, adjust=False).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def macd(data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        MACD指标 (Moving Average Convergence Divergence)
        
        Args:
            data: 价格序列
            fast: 快线周期，默认12
            slow: 慢线周期，默认26
            signal: 信号线周期，默认9
            
        Returns:
            Tuple[pd.Series, pd.Series, pd.Series]: (MACD线, 信号线, 柱状图)
        """
        ema_fast = TechnicalIndicators.ema(data, fast)
        ema_slow = TechnicalIndicators.ema(data, slow)
        
        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.ema(macd_line, signal)
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(data: pd.Series, window: int = 20, std_dev: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        布林带 (Bollinger Bands)
        
        Args:
            data: 价格序列
            window: 窗口期，默认20
            std_dev: 标准差倍数，默认2.0
            
        Returns:
            Tuple[pd.Series, pd.Series, pd.Series]: (上轨, 中轨, 下轨)
        """
        middle = TechnicalIndicators.sma(data, window)
        std = data.rolling(window=window).std()
        
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return upper, middle, lower
    
    @staticmethod
    def kdj(high: pd.Series, low: pd.Series, close: pd.Series, 
            k_period: int = 9, d_period: int = 3, j_period: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        KDJ随机指标
        
        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            k_period: K值周期，默认9
            d_period: D值周期，默认3
            j_period: J值周期，默认3
            
        Returns:
            Tuple[pd.Series, pd.Series, pd.Series]: (K值, D值, J值)
        """
        # 计算RSV (Raw Stochastic Value)
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        
        rsv = (close - lowest_low) / (highest_high - lowest_low) * 100
        
        # 计算K值 (使用指数移动平均)
        k = rsv.ewm(span=d_period, adjust=False).mean()
        
        # 计算D值 (K值的指数移动平均)
        d = k.ewm(span=j_period, adjust=False).mean()
        
        # 计算J值
        j = 3 * k - 2 * d
        
        return k, d, j
    
    @staticmethod
    def williams_r(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 14) -> pd.Series:
        """
        威廉指标 (Williams %R)
        
        Args:
            high: 最高价序列
            low: 最低价序列
            close: 收盘价序列
            window: 窗口期，默认14
            
        Returns:
            pd.Series: Williams %R序列
        """
        highest_high = high.rolling(window=window).max()
        lowest_low = low.rolling(window=window).min()
        
        wr = (highest_high - close) / (highest_high - lowest_low) * -100
        
        return wr
    
    @staticmethod
    def calculate_all_indicators(data: pd.DataFrame) -> Dict[str, Any]:
        """
        计算所有技术指标
        
        Args:
            data: 包含OHLCV数据的DataFrame
            
        Returns:
            Dict: 所有技术指标的字典
        """
        indicators = {}
        
        try:
            # 确保数据按日期排序
            if '日期' in data.columns:
                data = data.sort_values('日期').reset_index(drop=True)
            
            # 转换数据类型
            close = pd.to_numeric(data['收盘'], errors='coerce')
            high = pd.to_numeric(data['最高'], errors='coerce') if '最高' in data.columns else close
            low = pd.to_numeric(data['最低'], errors='coerce') if '最低' in data.columns else close
            volume = pd.to_numeric(data['成交量'], errors='coerce') if '成交量' in data.columns else None
            
            # 基本价格信息
            indicators['current_price'] = close.iloc[-1] if len(close) > 0 else None
            
            if len(close) >= 2:
                indicators['price_change'] = close.iloc[-1] - close.iloc[-2]
                indicators['price_change_pct'] = (indicators['price_change'] / close.iloc[-2]) * 100
            
            # 移动平均线
            if len(close) >= 5:
                indicators['MA5'] = TechnicalIndicators.sma(close, 5).iloc[-1]
            if len(close) >= 10:
                indicators['MA10'] = TechnicalIndicators.sma(close, 10).iloc[-1]
            if len(close) >= 20:
                indicators['MA20'] = TechnicalIndicators.sma(close, 20).iloc[-1]
                indicators['MA30'] = TechnicalIndicators.sma(close, 30).iloc[-1] if len(close) >= 30 else None
                indicators['MA60'] = TechnicalIndicators.sma(close, 60).iloc[-1] if len(close) >= 60 else None
            
            # 指数移动平均线
            if len(close) >= 12:
                indicators['EMA12'] = TechnicalIndicators.ema(close, 12).iloc[-1]
            if len(close) >= 26:
                indicators['EMA26'] = TechnicalIndicators.ema(close, 26).iloc[-1]
            
            # RSI指标
            if len(close) >= 14:
                rsi_series = TechnicalIndicators.rsi(close, 14)
                indicators['RSI'] = rsi_series.iloc[-1]
                indicators['RSI_6'] = TechnicalIndicators.rsi(close, 6).iloc[-1] if len(close) >= 6 else None
                indicators['RSI_24'] = TechnicalIndicators.rsi(close, 24).iloc[-1] if len(close) >= 24 else None
            
            # MACD指标
            if len(close) >= 26:
                macd_line, signal_line, histogram = TechnicalIndicators.macd(close)
                indicators['MACD'] = macd_line.iloc[-1]
                indicators['MACD_signal'] = signal_line.iloc[-1]
                indicators['MACD_histogram'] = histogram.iloc[-1]
            
            # 布林带
            if len(close) >= 20:
                bb_upper, bb_middle, bb_lower = TechnicalIndicators.bollinger_bands(close)
                indicators['BB_upper'] = bb_upper.iloc[-1]
                indicators['BB_middle'] = bb_middle.iloc[-1]
                indicators['BB_lower'] = bb_lower.iloc[-1]
                indicators['BB_width'] = (bb_upper.iloc[-1] - bb_lower.iloc[-1]) / bb_middle.iloc[-1] * 100
            
            # KDJ指标
            if len(close) >= 9:
                k, d, j = TechnicalIndicators.kdj(high, low, close)
                indicators['KDJ_K'] = k.iloc[-1]
                indicators['KDJ_D'] = d.iloc[-1]
                indicators['KDJ_J'] = j.iloc[-1]
            
            # 威廉指标
            if len(close) >= 14:
                wr = TechnicalIndicators.williams_r(high, low, close)
                indicators['Williams_R'] = wr.iloc[-1]
            
            # 成交量分析
            if volume is not None and len(volume) > 0:
                indicators['current_volume'] = volume.iloc[-1]
                indicators['avg_volume'] = volume.mean()
                indicators['volume_ratio'] = indicators['current_volume'] / indicators['avg_volume'] if indicators['avg_volume'] > 0 else 1
                
                # 成交量移动平均
                if len(volume) >= 5:
                    indicators['volume_MA5'] = volume.rolling(window=5).mean().iloc[-1]
                if len(volume) >= 10:
                    indicators['volume_MA10'] = volume.rolling(window=10).mean().iloc[-1]
            
            # 计算趋势强度
            if 'MA5' in indicators and 'MA10' in indicators and 'MA20' in indicators:
                ma5, ma10, ma20 = indicators['MA5'], indicators['MA10'], indicators['MA20']
                if ma5 > ma10 > ma20:
                    indicators['trend_strength'] = '强势上涨'
                elif ma5 < ma10 < ma20:
                    indicators['trend_strength'] = '强势下跌'
                else:
                    indicators['trend_strength'] = '震荡整理'
            
            logger.info(f"✅ 技术指标计算完成，共计算 {len(indicators)} 个指标")
            
        except Exception as e:
            logger.error(f"❌ 技术指标计算失败: {e}")
            indicators['error'] = str(e)
        
        return indicators
    
    @staticmethod
    def format_indicators_summary(indicators: Dict[str, Any]) -> str:
        """
        格式化技术指标摘要
        
        Args:
            indicators: 技术指标字典
            
        Returns:
            str: 格式化的技术指标摘要
        """
        if 'error' in indicators:
            return f"技术指标计算失败: {indicators['error']}"
        
        summary = "技术指标摘要：\n"
        
        # 价格信息
        if indicators.get('current_price'):
            summary += f"- 当前价格：¥{indicators['current_price']:.2f}\n"
        if indicators.get('price_change_pct'):
            change_symbol = "+" if indicators['price_change_pct'] > 0 else ""
            summary += f"- 日涨跌幅：{change_symbol}{indicators['price_change_pct']:.2f}%\n"
        
        # 移动平均线
        summary += "\n移动平均线：\n"
        for ma in ['MA5', 'MA10', 'MA20', 'MA30', 'MA60']:
            if indicators.get(ma):
                summary += f"- {ma}：¥{indicators[ma]:.2f}\n"
        
        # 技术指标
        summary += "\n技术指标：\n"
        if indicators.get('RSI'):
            rsi_status = "超买" if indicators['RSI'] > 70 else "超卖" if indicators['RSI'] < 30 else "中性"
            summary += f"- RSI(14)：{indicators['RSI']:.1f} ({rsi_status})\n"
        
        if indicators.get('MACD'):
            macd_trend = "看涨" if indicators['MACD'] > 0 else "看跌"
            summary += f"- MACD：{indicators['MACD']:.4f} ({macd_trend})\n"
        
        if indicators.get('KDJ_K'):
            summary += f"- KDJ：K={indicators['KDJ_K']:.1f}, D={indicators['KDJ_D']:.1f}, J={indicators['KDJ_J']:.1f}\n"
        
        if indicators.get('BB_upper'):
            bb_position = "上轨附近" if indicators['current_price'] > indicators['BB_upper'] * 0.98 else \
                         "下轨附近" if indicators['current_price'] < indicators['BB_lower'] * 1.02 else "中轨区间"
            summary += f"- 布林带：{bb_position}\n"
        
        # 成交量
        if indicators.get('volume_ratio'):
            volume_status = "放量" if indicators['volume_ratio'] > 1.5 else "缩量" if indicators['volume_ratio'] < 0.5 else "正常"
            summary += f"- 成交量：{volume_status} (比率: {indicators['volume_ratio']:.2f})\n"
        
        # 趋势强度
        if indicators.get('trend_strength'):
            summary += f"- 趋势强度：{indicators['trend_strength']}\n"
        
        return summary