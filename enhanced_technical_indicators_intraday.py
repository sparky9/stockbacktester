
#!/usr/bin/env python3
"""
Enhanced Technical Indicators for Intraday Trading

This module provides technical indicators optimized for intraday timeframes
with adaptive parameters and enhanced signal detection.

Author: AI Assistant
Date: September 2025
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import warnings

warnings.filterwarnings('ignore')

class IntradayTechnicalIndicators:
    """Enhanced technical indicators optimized for intraday trading"""
    
    @staticmethod
    def calculate_sma(data: pd.Series, window: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return data.rolling(window=window, min_periods=1).mean()
    
    @staticmethod
    def calculate_ema(data: pd.Series, window: int) -> pd.Series:
        """Calculate Exponential Moving Average"""
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data: pd.Series, window: int = 14) -> pd.Series:
        """Calculate Relative Strength Index optimized for intraday"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window, min_periods=1).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window, min_periods=1).mean()
        
        # Avoid division by zero
        rs = gain / loss.replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        return rsi.fillna(50)  # Fill NaN with neutral RSI
    
    @staticmethod
    def calculate_macd(data: pd.Series, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate MACD with intraday optimization"""
        ema_fast = IntradayTechnicalIndicators.calculate_ema(data, fast_period)
        ema_slow = IntradayTechnicalIndicators.calculate_ema(data, slow_period)
        macd_line = ema_fast - ema_slow
        signal_line = IntradayTechnicalIndicators.calculate_ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, window: int = 20, num_std_dev: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Bollinger Bands"""
        middle_band = IntradayTechnicalIndicators.calculate_sma(data, window)
        std_dev = data.rolling(window=window, min_periods=1).std()
        upper_band = middle_band + (std_dev * num_std_dev)
        lower_band = middle_band - (std_dev * num_std_dev)
        return upper_band, middle_band, lower_band
    
    @staticmethod
    def calculate_stochastic(data: pd.DataFrame, k_window: int = 14, d_window: int = 3) -> Tuple[pd.Series, pd.Series]:
        """Calculate Stochastic Oscillator"""
        lowest_low = data['Low'].rolling(window=k_window, min_periods=1).min()
        highest_high = data['High'].rolling(window=k_window, min_periods=1).max()
        
        # Avoid division by zero
        denominator = highest_high - lowest_low
        k_percent = 100 * ((data['Close'] - lowest_low) / denominator.replace(0, np.nan))
        k_percent = k_percent.fillna(50)  # Fill NaN with neutral value
        
        d_percent = k_percent.rolling(window=d_window, min_periods=1).mean()
        return k_percent, d_percent
    
    @staticmethod
    def calculate_atr(data: pd.DataFrame, window: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        atr = true_range.rolling(window=window, min_periods=1).mean()
        return atr
    
    @staticmethod
    def calculate_vwap(data: pd.DataFrame, window: int = 20) -> pd.Series:
        """Calculate Volume Weighted Average Price"""
        typical_price = (data['High'] + data['Low'] + data['Close']) / 3
        pv = typical_price * data['Volume']
        
        # Handle zero volume
        volume_sum = data['Volume'].rolling(window=window, min_periods=1).sum()
        pv_sum = pv.rolling(window=window, min_periods=1).sum()
        
        vwap = pv_sum / volume_sum.replace(0, np.nan)
        return vwap.fillna(method='ffill')
    
    @staticmethod
    def calculate_cmf(data: pd.DataFrame, window: int = 21) -> pd.Series:
        """Calculate Chaikin Money Flow"""
        # Avoid division by zero in money flow multiplier
        high_low_diff = data['High'] - data['Low']
        mf_multiplier = ((data['Close'] - data['Low']) - (data['High'] - data['Close'])) / high_low_diff.replace(0, np.nan)
        mf_multiplier = mf_multiplier.fillna(0)
        
        mf_volume = mf_multiplier * data['Volume']
        
        # Calculate CMF
        mf_sum = mf_volume.rolling(window=window, min_periods=1).sum()
        volume_sum = data['Volume'].rolling(window=window, min_periods=1).sum()
        
        cmf = mf_sum / volume_sum.replace(0, np.nan)
        return cmf.fillna(0)
    
    @staticmethod
    def calculate_williams_r(data: pd.DataFrame, window: int = 14) -> pd.Series:
        """Calculate Williams %R"""
        highest_high = data['High'].rolling(window=window, min_periods=1).max()
        lowest_low = data['Low'].rolling(window=window, min_periods=1).min()
        
        # Avoid division by zero
        denominator = highest_high - lowest_low
        williams_r = -100 * ((highest_high - data['Close']) / denominator.replace(0, np.nan))
        return williams_r.fillna(-50)  # Fill NaN with neutral value
    
    @staticmethod
    def calculate_momentum(data: pd.Series, window: int = 10) -> pd.Series:
        """Calculate Price Momentum"""
        return data.diff(window)
    
    @staticmethod
    def calculate_roc(data: pd.Series, window: int = 10) -> pd.Series:
        """Calculate Rate of Change"""
        shifted_data = data.shift(window)
        roc = ((data - shifted_data) / shifted_data.replace(0, np.nan)) * 100
        return roc.fillna(0)
    
    @staticmethod
    def calculate_cci(data: pd.DataFrame, window: int = 20) -> pd.Series:
        """Calculate Commodity Channel Index"""
        typical_price = (data['High'] + data['Low'] + data['Close']) / 3
        sma_tp = typical_price.rolling(window=window, min_periods=1).mean()
        
        # Calculate mean deviation
        mad = typical_price.rolling(window=window, min_periods=1).apply(
            lambda x: np.mean(np.abs(x - x.mean())), raw=True
        )
        
        cci = (typical_price - sma_tp) / (0.015 * mad.replace(0, np.nan))
        return cci.fillna(0)
    
    @staticmethod
    def calculate_adx(data: pd.DataFrame, window: int = 14) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculate Average Directional Index (ADX) with +DI and -DI"""
        # Calculate True Range
        atr = IntradayTechnicalIndicators.calculate_atr(data, window)
        
        # Calculate Directional Movement
        high_diff = data['High'].diff()
        low_diff = -data['Low'].diff()
        
        plus_dm = np.where((high_diff > low_diff) & (high_diff > 0), high_diff, 0)
        minus_dm = np.where((low_diff > high_diff) & (low_diff > 0), low_diff, 0)
        
        plus_dm = pd.Series(plus_dm, index=data.index)
        minus_dm = pd.Series(minus_dm, index=data.index)
        
        # Smooth the directional movements
        plus_dm_smooth = plus_dm.rolling(window=window, min_periods=1).mean()
        minus_dm_smooth = minus_dm.rolling(window=window, min_periods=1).mean()
        
        # Calculate Directional Indicators
        plus_di = 100 * (plus_dm_smooth / atr.replace(0, np.nan))
        minus_di = 100 * (minus_dm_smooth / atr.replace(0, np.nan))
        
        # Calculate ADX
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)
        adx = dx.rolling(window=window, min_periods=1).mean()
        
        return adx.fillna(0), plus_di.fillna(0), minus_di.fillna(0)
    
    @staticmethod
    def calculate_ichimoku(data: pd.DataFrame, 
                          conversion_window: int = 9,
                          base_window: int = 26,
                          span_b_window: int = 52,
                          displacement: int = 26) -> Dict[str, pd.Series]:
        """Calculate Ichimoku Cloud components"""
        # Conversion Line (Tenkan-sen)
        conversion_high = data['High'].rolling(window=conversion_window, min_periods=1).max()
        conversion_low = data['Low'].rolling(window=conversion_window, min_periods=1).min()
        conversion_line = (conversion_high + conversion_low) / 2
        
        # Base Line (Kijun-sen)
        base_high = data['High'].rolling(window=base_window, min_periods=1).max()
        base_low = data['Low'].rolling(window=base_window, min_periods=1).min()
        base_line = (base_high + base_low) / 2
        
        # Leading Span A (Senkou Span A)
        leading_span_a = ((conversion_line + base_line) / 2).shift(displacement)
        
        # Leading Span B (Senkou Span B)
        span_b_high = data['High'].rolling(window=span_b_window, min_periods=1).max()
        span_b_low = data['Low'].rolling(window=span_b_window, min_periods=1).min()
        leading_span_b = ((span_b_high + span_b_low) / 2).shift(displacement)
        
        # Lagging Span (Chikou Span)
        lagging_span = data['Close'].shift(-displacement)
        
        return {
            'conversion_line': conversion_line,
            'base_line': base_line,
            'leading_span_a': leading_span_a,
            'leading_span_b': leading_span_b,
            'lagging_span': lagging_span
        }
    
    @staticmethod
    def calculate_intraday_pivot_points(data: pd.DataFrame) -> Dict[str, float]:
        """Calculate intraday pivot points from previous day's data"""
        if len(data) == 0:
            return {}
        
        # Use the last complete day's data for pivot calculation
        prev_high = data['High'].iloc[-1] if len(data) > 0 else data['High'].max()
        prev_low = data['Low'].iloc[-1] if len(data) > 0 else data['Low'].min()
        prev_close = data['Close'].iloc[-1] if len(data) > 0 else data['Close'].iloc[-1]
        
        # Calculate pivot point
        pivot = (prev_high + prev_low + prev_close) / 3
        
        # Calculate support and resistance levels
        r1 = 2 * pivot - prev_low
        s1 = 2 * pivot - prev_high
        r2 = pivot + (prev_high - prev_low)
        s2 = pivot - (prev_high - prev_low)
        r3 = prev_high + 2 * (pivot - prev_low)
        s3 = prev_low - 2 * (prev_high - pivot)
        
        return {
            'pivot': pivot,
            'r1': r1, 'r2': r2, 'r3': r3,
            's1': s1, 's2': s2, 's3': s3
        }
    
    @staticmethod
    def add_all_indicators(data: pd.DataFrame, timeframe: str = '15m') -> pd.DataFrame:
        """
        Add all technical indicators to the dataframe with timeframe-optimized parameters
        
        Args:
            data: OHLCV DataFrame
            timeframe: Trading timeframe ('1m', '5m', '15m', '30m', '1h', '1d')
            
        Returns:
            DataFrame with all technical indicators added
        """
        if data.empty or len(data) < 10:
            return data
        
        df = data.copy()
        
        # Adjust parameters based on timeframe
        timeframe_multipliers = {
            '1m': 0.25,   # Very short-term
            '5m': 0.5,    # Short-term
            '15m': 1.0,   # Base timeframe
            '30m': 1.5,   # Medium-term
            '1h': 2.0,    # Longer-term
            '1d': 4.0     # Daily
        }
        
        multiplier = timeframe_multipliers.get(timeframe, 1.0)
        
        # Adjust window sizes based on timeframe
        rsi_window = max(5, int(14 * multiplier))
        macd_fast = max(3, int(12 * multiplier))
        macd_slow = max(6, int(26 * multiplier))
        macd_signal = max(3, int(9 * multiplier))
        bb_window = max(5, int(20 * multiplier))
        stoch_k = max(5, int(14 * multiplier))
        atr_window = max(5, int(14 * multiplier))
        vwap_window = max(5, int(20 * multiplier))
        
        try:
            # Moving Averages
            df['SMA_10'] = IntradayTechnicalIndicators.calculate_sma(df['Close'], max(3, int(10 * multiplier)))
            df['SMA_20'] = IntradayTechnicalIndicators.calculate_sma(df['Close'], max(5, int(20 * multiplier)))
            df['SMA_50'] = IntradayTechnicalIndicators.calculate_sma(df['Close'], max(10, int(50 * multiplier)))
            df['EMA_12'] = IntradayTechnicalIndicators.calculate_ema(df['Close'], macd_fast)
            df['EMA_26'] = IntradayTechnicalIndicators.calculate_ema(df['Close'], macd_slow)
            
            # RSI
            df['RSI'] = IntradayTechnicalIndicators.calculate_rsi(df['Close'], rsi_window)
            
            # MACD
            df['MACD'], df['MACD_Signal'], df['MACD_Histogram'] = IntradayTechnicalIndicators.calculate_macd(
                df['Close'], macd_fast, macd_slow, macd_signal
            )
            
            # Bollinger Bands
            df['BB_Upper'], df['BB_Middle'], df['BB_Lower'] = IntradayTechnicalIndicators.calculate_bollinger_bands(
                df['Close'], bb_window
            )
            df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Middle']
            df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
            
            # Stochastic
            df['Stoch_K'], df['Stoch_D'] = IntradayTechnicalIndicators.calculate_stochastic(
                df, stoch_k, max(2, int(3 * multiplier))
            )
            
            # ATR
            df['ATR'] = IntradayTechnicalIndicators.calculate_atr(df, atr_window)
            df['ATR_Percent'] = (df['ATR'] / df['Close']) * 100
            
            # VWAP
            df['VWAP'] = IntradayTechnicalIndicators.calculate_vwap(df, vwap_window)
            df['VWAP_Distance'] = ((df['Close'] - df['VWAP']) / df['VWAP']) * 100
            
            # Volume indicators
            df['Volume_SMA'] = IntradayTechnicalIndicators.calculate_sma(df['Volume'], max(5, int(20 * multiplier)))
            df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
            df['CMF'] = IntradayTechnicalIndicators.calculate_cmf(df, max(5, int(21 * multiplier)))
            
            # Additional oscillators
            df['Williams_R'] = IntradayTechnicalIndicators.calculate_williams_r(df, rsi_window)
            df['CCI'] = IntradayTechnicalIndicators.calculate_cci(df, bb_window)
            df['ROC'] = IntradayTechnicalIndicators.calculate_roc(df['Close'], max(3, int(10 * multiplier)))
            
            # ADX
            df['ADX'], df['Plus_DI'], df['Minus_DI'] = IntradayTechnicalIndicators.calculate_adx(df, rsi_window)
            
            # Price action indicators
            df['Price_Change'] = df['Close'].pct_change() * 100
            df['High_Low_Ratio'] = ((df['High'] - df['Low']) / df['Close']) * 100
            df['Close_Position'] = ((df['Close'] - df['Low']) / (df['High'] - df['Low'])).fillna(0.5)
            
            # Trend indicators
            df['SMA_Slope'] = df['SMA_20'].diff(5)
            df['EMA_Cross'] = np.where(df['EMA_12'] > df['EMA_26'], 1, -1)
            df['Price_vs_SMA20'] = ((df['Close'] - df['SMA_20']) / df['SMA_20']) * 100
            
            # Volatility indicators
            df['Price_Volatility'] = df['Close'].rolling(window=max(5, int(20 * multiplier))).std()
            df['Volume_Volatility'] = df['Volume'].rolling(window=max(5, int(20 * multiplier))).std()
            
        except Exception as e:
            print(f"Error calculating indicators: {e}")
            # Return original data if indicator calculation fails
            return data
        
        return df


def get_timeframe_optimized_parameters(timeframe: str) -> Dict[str, int]:
    """
    Get optimized indicator parameters for different timeframes
    
    Args:
        timeframe: Trading timeframe ('1m', '5m', '15m', '30m', '1h', '1d')
        
    Returns:
        Dictionary of optimized parameters
    """
    base_params = {
        'rsi_window': 14,
        'macd_fast': 12,
        'macd_slow': 26,
        'macd_signal': 9,
        'bb_window': 20,
        'stoch_k': 14,
        'stoch_d': 3,
        'atr_window': 14,
        'vwap_window': 20,
        'adx_window': 14
    }
    
    # Timeframe multipliers
    multipliers = {
        '1m': 0.25,
        '5m': 0.5,
        '15m': 1.0,
        '30m': 1.5,
        '1h': 2.0,
        '1d': 4.0
    }
    
    multiplier = multipliers.get(timeframe, 1.0)
    
    # Apply multiplier and ensure minimum values
    optimized_params = {}
    for param, value in base_params.items():
        optimized_params[param] = max(3, int(value * multiplier))
    
    return optimized_params


if __name__ == "__main__":
    # Test the indicators with sample data
    import yfinance as yf
    
    # Fetch sample data
    data = yf.download('AAPL', period='5d', interval='15m', progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
    
    print("Original data shape:", data.shape)
    
    # Add indicators
    data_with_indicators = IntradayTechnicalIndicators.add_all_indicators(data, '15m')
    
    print("Data with indicators shape:", data_with_indicators.shape)
    print("New columns added:", len(data_with_indicators.columns) - len(data.columns))
    print("\nSample indicators:")
    print(data_with_indicators[['Close', 'RSI', 'MACD', 'BB_Upper', 'BB_Lower', 'ATR']].tail())
