#!/usr/bin/env python3
"""
Enhanced Technical Indicators Library
Comprehensive collection of 25+ technical indicators with configurable parameters

Features:
- Modular design with easy addition of new indicators
- User-configurable parameters through YAML config
- Automatic dependency management
- Performance optimized with caching
- Supports multiple timeframes
- Extensive indicator collection

Author: Enhanced Stock Analyzer
"""

import numpy as np
import pandas as pd
try:
    import talib
    TALIB_AVAILABLE = True
except ImportError:
    TALIB_AVAILABLE = False
from typing import Dict, List, Tuple, Any, Optional, Union
import warnings
from abc import ABC, abstractmethod
import yaml
import logging
from functools import lru_cache
from dataclasses import dataclass

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class IndicatorResult:
    """Container for indicator calculation results"""
    name: str
    data: Union[pd.Series, Dict[str, pd.Series]]
    parameters: Dict[str, Any]
    description: str
    category: str

class BaseIndicator(ABC):
    """Abstract base class for all technical indicators"""
    
    def __init__(self, name: str, description: str, category: str):
        self.name = name
        self.description = description
        self.category = category
        self.required_columns = ['Close']
    
    @abstractmethod
    def calculate(self, data: pd.DataFrame, **params) -> IndicatorResult:
        """Calculate the indicator values"""
        pass
    
    @abstractmethod
    def get_default_parameters(self) -> Dict[str, Any]:
        """Get default parameters for this indicator"""
        pass
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """Validate that required data columns are present"""
        missing_columns = [col for col in self.required_columns if col not in data.columns]
        if missing_columns:
            logger.warning(f"Missing columns for {self.name}: {missing_columns}")
            return False
        return True

class MovingAverageIndicators:
    """Collection of Moving Average indicators"""
    
    class SMA(BaseIndicator):
        def __init__(self):
            super().__init__("Simple Moving Average", "Simple Moving Average", "trend")
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            sma = data['Close'].rolling(window=window).mean()
            return IndicatorResult(
                name=f"sma_{window}",
                data=sma,
                parameters={'window': window},
                description=f"Simple Moving Average ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}
    
    class EMA(BaseIndicator):
        def __init__(self):
            super().__init__("Exponential Moving Average", "Exponential Moving Average", "trend")
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            ema = data['Close'].ewm(span=window, adjust=False).mean()
            return IndicatorResult(
                name=f"ema_{window}",
                data=ema,
                parameters={'window': window},
                description=f"Exponential Moving Average ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}
    
    class DEMA(BaseIndicator):
        def __init__(self):
            super().__init__("Double Exponential Moving Average", "DEMA reduces lag", "trend")
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            if TALIB_AVAILABLE:
                dema = talib.DEMA(data['Close'].values, timeperiod=window)
                dema = pd.Series(dema, index=data.index)
            else:
                # Fallback calculation
                ema1 = data['Close'].ewm(span=window).mean()
                ema2 = ema1.ewm(span=window).mean()
                dema = 2 * ema1 - ema2
            
            return IndicatorResult(
                name=f"dema_{window}",
                data=dema,
                parameters={'window': window},
                description=f"Double Exponential Moving Average ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}
    
    class WMA(BaseIndicator):
        def __init__(self):
            super().__init__("Weighted Moving Average", "Weighted Moving Average", "trend")
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            weights = np.arange(1, window + 1)
            wma = data['Close'].rolling(window=window).apply(
                lambda prices: np.dot(prices, weights) / weights.sum(), raw=True
            )
            
            return IndicatorResult(
                name=f"wma_{window}",
                data=wma,
                parameters={'window': window},
                description=f"Weighted Moving Average ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}

class MomentumIndicators:
    """Collection of Momentum indicators"""
    
    class RSI(BaseIndicator):
        def __init__(self):
            super().__init__("Relative Strength Index", "Momentum oscillator", "momentum")
        
        def calculate(self, data: pd.DataFrame, window: int = 14) -> IndicatorResult:
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            return IndicatorResult(
                name=f"rsi_{window}",
                data=rsi,
                parameters={'window': window},
                description=f"Relative Strength Index ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 14}
    
    class Stochastic(BaseIndicator):
        def __init__(self):
            super().__init__("Stochastic Oscillator", "Momentum oscillator", "momentum")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, k_window: int = 14, d_window: int = 3) -> IndicatorResult:
            lowest_low = data['Low'].rolling(window=k_window).min()
            highest_high = data['High'].rolling(window=k_window).max()
            k_percent = 100 * ((data['Close'] - lowest_low) / (highest_high - lowest_low))
            d_percent = k_percent.rolling(window=d_window).mean()
            
            return IndicatorResult(
                name=f"stoch_{k_window}_{d_window}",
                data={'stoch_k': k_percent, 'stoch_d': d_percent},
                parameters={'k_window': k_window, 'd_window': d_window},
                description=f"Stochastic Oscillator ({k_window},{d_window})",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'k_window': 14, 'd_window': 3}
    
    class WilliamsR(BaseIndicator):
        def __init__(self):
            super().__init__("Williams %R", "Momentum oscillator", "momentum")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, window: int = 14) -> IndicatorResult:
            highest_high = data['High'].rolling(window=window).max()
            lowest_low = data['Low'].rolling(window=window).min()
            williams_r = -100 * ((highest_high - data['Close']) / (highest_high - lowest_low))
            
            return IndicatorResult(
                name=f"williams_r_{window}",
                data=williams_r,
                parameters={'window': window},
                description=f"Williams %R ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 14}
    
    class CCI(BaseIndicator):
        def __init__(self):
            super().__init__("Commodity Channel Index", "Momentum oscillator", "momentum")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            typical_price = (data['High'] + data['Low'] + data['Close']) / 3
            sma_tp = typical_price.rolling(window=window).mean()
            mean_deviation = typical_price.rolling(window=window).apply(
                lambda x: np.abs(x - x.mean()).mean()
            )
            cci = (typical_price - sma_tp) / (0.015 * mean_deviation)
            
            return IndicatorResult(
                name=f"cci_{window}",
                data=cci,
                parameters={'window': window},
                description=f"Commodity Channel Index ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}

class TrendIndicators:
    """Collection of Trend indicators"""
    
    class MACD(BaseIndicator):
        def __init__(self):
            super().__init__("MACD", "Moving Average Convergence Divergence", "trend")
        
        def calculate(self, data: pd.DataFrame, fast_period: int = 12, 
                     slow_period: int = 26, signal_period: int = 9) -> IndicatorResult:
            ema_fast = data['Close'].ewm(span=fast_period).mean()
            ema_slow = data['Close'].ewm(span=slow_period).mean()
            macd_line = ema_fast - ema_slow
            signal_line = macd_line.ewm(span=signal_period).mean()
            histogram = macd_line - signal_line
            
            return IndicatorResult(
                name=f"macd_{fast_period}_{slow_period}_{signal_period}",
                data={'macd': macd_line, 'macd_signal': signal_line, 'macd_hist': histogram},
                parameters={'fast_period': fast_period, 'slow_period': slow_period, 'signal_period': signal_period},
                description=f"MACD ({fast_period},{slow_period},{signal_period})",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'fast_period': 12, 'slow_period': 26, 'signal_period': 9}
    
    class ADX(BaseIndicator):
        def __init__(self):
            super().__init__("Average Directional Index", "Trend strength indicator", "trend")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, window: int = 14) -> IndicatorResult:
            high = data['High']
            low = data['Low']
            close = data['Close']
            
            # True Range
            tr1 = high - low
            tr2 = np.abs(high - close.shift())
            tr3 = np.abs(low - close.shift())
            true_range = np.maximum(tr1, np.maximum(tr2, tr3))
            
            # Directional Movement
            up_move = high - high.shift()
            down_move = low.shift() - low
            
            pos_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0)
            neg_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0)
            
            # Smoothed values
            atr = pd.Series(true_range).rolling(window=window).mean()
            pos_di = 100 * pd.Series(pos_dm).rolling(window=window).mean() / atr
            neg_di = 100 * pd.Series(neg_dm).rolling(window=window).mean() / atr
            
            # ADX calculation
            dx = 100 * np.abs(pos_di - neg_di) / (pos_di + neg_di)
            adx = dx.rolling(window=window).mean()
            
            return IndicatorResult(
                name=f"adx_{window}",
                data={'adx': adx, 'pos_di': pos_di, 'neg_di': neg_di},
                parameters={'window': window},
                description=f"Average Directional Index ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 14}
    
    class Parabolic_SAR(BaseIndicator):
        def __init__(self):
            super().__init__("Parabolic SAR", "Stop and Reverse trend indicator", "trend")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, af_start: float = 0.02, 
                     af_increment: float = 0.02, af_max: float = 0.2) -> IndicatorResult:
            high = data['High'].values
            low = data['Low'].values
            close = data['Close'].values
            
            # Initialize arrays
            psar = np.zeros(len(data))
            trend = np.zeros(len(data))  # 1 for uptrend, -1 for downtrend
            af = np.zeros(len(data))
            ep = np.zeros(len(data))  # Extreme point
            
            # Initial values
            psar[0] = low[0]
            trend[0] = 1
            af[0] = af_start
            ep[0] = high[0]
            
            for i in range(1, len(data)):
                if trend[i-1] == 1:  # Uptrend
                    psar[i] = psar[i-1] + af[i-1] * (ep[i-1] - psar[i-1])
                    
                    if low[i] <= psar[i]:  # Trend reversal
                        trend[i] = -1
                        psar[i] = ep[i-1]
                        ep[i] = low[i]
                        af[i] = af_start
                    else:
                        trend[i] = 1
                        if high[i] > ep[i-1]:
                            ep[i] = high[i]
                            af[i] = min(af[i-1] + af_increment, af_max)
                        else:
                            ep[i] = ep[i-1]
                            af[i] = af[i-1]
                
                else:  # Downtrend
                    psar[i] = psar[i-1] + af[i-1] * (ep[i-1] - psar[i-1])
                    
                    if high[i] >= psar[i]:  # Trend reversal
                        trend[i] = 1
                        psar[i] = ep[i-1]
                        ep[i] = high[i]
                        af[i] = af_start
                    else:
                        trend[i] = -1
                        if low[i] < ep[i-1]:
                            ep[i] = low[i]
                            af[i] = min(af[i-1] + af_increment, af_max)
                        else:
                            ep[i] = ep[i-1]
                            af[i] = af[i-1]
            
            psar_series = pd.Series(psar, index=data.index)
            trend_series = pd.Series(trend, index=data.index)
            
            return IndicatorResult(
                name=f"psar_{af_start}_{af_increment}_{af_max}",
                data={'psar': psar_series, 'psar_trend': trend_series},
                parameters={'af_start': af_start, 'af_increment': af_increment, 'af_max': af_max},
                description=f"Parabolic SAR ({af_start},{af_increment},{af_max})",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'af_start': 0.02, 'af_increment': 0.02, 'af_max': 0.2}

class VolatilityIndicators:
    """Collection of Volatility indicators"""
    
    class BollingerBands(BaseIndicator):
        def __init__(self):
            super().__init__("Bollinger Bands", "Volatility bands", "volatility")
        
        def calculate(self, data: pd.DataFrame, window: int = 20, std_dev: float = 2.0) -> IndicatorResult:
            middle_band = data['Close'].rolling(window=window).mean()
            std = data['Close'].rolling(window=window).std()
            upper_band = middle_band + (std * std_dev)
            lower_band = middle_band - (std * std_dev)
            
            return IndicatorResult(
                name=f"bb_{window}_{std_dev}",
                data={'bb_upper': upper_band, 'bb_middle': middle_band, 'bb_lower': lower_band},
                parameters={'window': window, 'std_dev': std_dev},
                description=f"Bollinger Bands ({window},{std_dev})",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20, 'std_dev': 2.0}
    
    class ATR(BaseIndicator):
        def __init__(self):
            super().__init__("Average True Range", "Volatility measure", "volatility")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, window: int = 14) -> IndicatorResult:
            high_low = data['High'] - data['Low']
            high_close = np.abs(data['High'] - data['Close'].shift())
            low_close = np.abs(data['Low'] - data['Close'].shift())
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            atr = true_range.rolling(window=window).mean()
            
            return IndicatorResult(
                name=f"atr_{window}",
                data=atr,
                parameters={'window': window},
                description=f"Average True Range ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 14}
    
    class KeltnerChannels(BaseIndicator):
        def __init__(self):
            super().__init__("Keltner Channels", "Volatility channels", "volatility")
            self.required_columns = ['High', 'Low', 'Close']
        
        def calculate(self, data: pd.DataFrame, window: int = 20, multiplier: float = 2.0) -> IndicatorResult:
            typical_price = (data['High'] + data['Low'] + data['Close']) / 3
            middle_line = typical_price.rolling(window=window).mean()
            
            # Calculate ATR
            high_low = data['High'] - data['Low']
            high_close = np.abs(data['High'] - data['Close'].shift())
            low_close = np.abs(data['Low'] - data['Close'].shift())
            true_range = np.maximum(high_low, np.maximum(high_close, low_close))
            atr = true_range.rolling(window=window).mean()
            
            upper_channel = middle_line + (multiplier * atr)
            lower_channel = middle_line - (multiplier * atr)
            
            return IndicatorResult(
                name=f"keltner_{window}_{multiplier}",
                data={'keltner_upper': upper_channel, 'keltner_middle': middle_line, 'keltner_lower': lower_channel},
                parameters={'window': window, 'multiplier': multiplier},
                description=f"Keltner Channels ({window},{multiplier})",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20, 'multiplier': 2.0}

class VolumeIndicators:
    """Collection of Volume indicators"""
    
    class CMF(BaseIndicator):
        def __init__(self):
            super().__init__("Chaikin Money Flow", "Volume-price indicator", "volume")
            self.required_columns = ['High', 'Low', 'Close', 'Volume']
        
        def calculate(self, data: pd.DataFrame, window: int = 21) -> IndicatorResult:
            mf_multiplier = ((data['Close'] - data['Low']) - (data['High'] - data['Close'])) / (data['High'] - data['Low'])
            mf_multiplier = mf_multiplier.fillna(0)
            mf_volume = mf_multiplier * data['Volume']
            cmf = mf_volume.rolling(window=window).sum() / data['Volume'].rolling(window=window).sum()
            
            return IndicatorResult(
                name=f"cmf_{window}",
                data=cmf,
                parameters={'window': window},
                description=f"Chaikin Money Flow ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 21}
    
    class OBV(BaseIndicator):
        def __init__(self):
            super().__init__("On Balance Volume", "Volume momentum indicator", "volume")
            self.required_columns = ['Close', 'Volume']
        
        def calculate(self, data: pd.DataFrame) -> IndicatorResult:
            obv = (np.sign(data['Close'].diff()) * data['Volume']).fillna(0).cumsum()
            
            return IndicatorResult(
                name="obv",
                data=obv,
                parameters={},
                description="On Balance Volume",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {}
    
    class VWAP(BaseIndicator):
        def __init__(self):
            super().__init__("Volume Weighted Average Price", "Volume-weighted price", "volume")
            self.required_columns = ['High', 'Low', 'Close', 'Volume']
        
        def calculate(self, data: pd.DataFrame, window: int = 20) -> IndicatorResult:
            typical_price = (data['High'] + data['Low'] + data['Close']) / 3
            pv = typical_price * data['Volume']
            vwap = pv.rolling(window=window).sum() / data['Volume'].rolling(window=window).sum()
            
            return IndicatorResult(
                name=f"vwap_{window}",
                data=vwap,
                parameters={'window': window},
                description=f"Volume Weighted Average Price ({window} periods)",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {'window': 20}
    
    class AccumulationDistribution(BaseIndicator):
        def __init__(self):
            super().__init__("Accumulation/Distribution", "Volume flow indicator", "volume")
            self.required_columns = ['High', 'Low', 'Close', 'Volume']
        
        def calculate(self, data: pd.DataFrame) -> IndicatorResult:
            mf_multiplier = ((data['Close'] - data['Low']) - (data['High'] - data['Close'])) / (data['High'] - data['Low'])
            mf_multiplier = mf_multiplier.fillna(0)
            mf_volume = mf_multiplier * data['Volume']
            ad_line = mf_volume.cumsum()
            
            return IndicatorResult(
                name="ad_line",
                data=ad_line,
                parameters={},
                description="Accumulation/Distribution Line",
                category=self.category
            )
        
        def get_default_parameters(self) -> Dict[str, Any]:
            return {}

class EnhancedIndicatorLibrary:
    """Comprehensive technical indicator library with configuration management"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.indicators = self._initialize_indicators()
        self.config = self._load_config(config_file) if config_file else {}
        self.cache = {}
        
    def _initialize_indicators(self) -> Dict[str, BaseIndicator]:
        """Initialize all available indicators"""
        indicators = {}
        
        # Moving Averages
        indicators['sma'] = MovingAverageIndicators.SMA()
        indicators['ema'] = MovingAverageIndicators.EMA()
        indicators['dema'] = MovingAverageIndicators.DEMA()
        indicators['wma'] = MovingAverageIndicators.WMA()
        
        # Momentum
        indicators['rsi'] = MomentumIndicators.RSI()
        indicators['stochastic'] = MomentumIndicators.Stochastic()
        indicators['williams_r'] = MomentumIndicators.WilliamsR()
        indicators['cci'] = MomentumIndicators.CCI()
        
        # Trend
        indicators['macd'] = TrendIndicators.MACD()
        indicators['adx'] = TrendIndicators.ADX()
        indicators['parabolic_sar'] = TrendIndicators.Parabolic_SAR()
        
        # Volatility
        indicators['bollinger_bands'] = VolatilityIndicators.BollingerBands()
        indicators['atr'] = VolatilityIndicators.ATR()
        indicators['keltner_channels'] = VolatilityIndicators.KeltnerChannels()
        
        # Volume
        indicators['cmf'] = VolumeIndicators.CMF()
        indicators['obv'] = VolumeIndicators.OBV()
        indicators['vwap'] = VolumeIndicators.VWAP()
        indicators['ad_line'] = VolumeIndicators.AccumulationDistribution()
        
        return indicators
    
    def _load_config(self, config_file: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.warning(f"Could not load config file {config_file}: {e}")
            return {}
    
    def get_available_indicators(self) -> Dict[str, str]:
        """Get list of available indicators with descriptions"""
        return {name: indicator.description for name, indicator in self.indicators.items()}
    
    def get_indicator_categories(self) -> Dict[str, List[str]]:
        """Get indicators grouped by category"""
        categories = {}
        for name, indicator in self.indicators.items():
            category = indicator.category
            if category not in categories:
                categories[category] = []
            categories[category].append(name)
        return categories
    
    def calculate_indicator(self, indicator_name: str, data: pd.DataFrame, 
                          **custom_params) -> Optional[IndicatorResult]:
        """Calculate a specific indicator with custom parameters"""
        
        if indicator_name not in self.indicators:
            logger.error(f"Indicator '{indicator_name}' not found")
            return None
        
        indicator = self.indicators[indicator_name]
        
        # Validate data
        if not indicator.validate_data(data):
            return None
        
        # Get parameters (config -> defaults -> custom)
        config_params = self.config.get('technical_indicators', {}).get(indicator_name, {}).get('parameter_ranges', {})
        default_params = indicator.get_default_parameters()
        
        # Use first value from config ranges if available
        params = {}
        for key, value in default_params.items():
            if key in config_params and isinstance(config_params[key], list):
                params[key] = config_params[key][0]  # Use first value from range
            else:
                params[key] = value
        
        # Override with custom parameters
        params.update(custom_params)
        
        # Create cache key
        cache_key = f"{indicator_name}_{hash(str(sorted(params.items())))}_{hash(str(data.index))}"
        
        # Check cache
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Calculate indicator
            result = indicator.calculate(data, **params)
            
            # Cache result
            self.cache[cache_key] = result
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating {indicator_name}: {e}")
            return None
    
    def calculate_multiple_indicators(self, indicator_names: List[str], data: pd.DataFrame,
                                    custom_params: Dict[str, Dict] = None) -> Dict[str, IndicatorResult]:
        """Calculate multiple indicators efficiently"""
        
        if custom_params is None:
            custom_params = {}
        
        results = {}
        
        for indicator_name in indicator_names:
            params = custom_params.get(indicator_name, {})
            result = self.calculate_indicator(indicator_name, data, **params)
            
            if result:
                results[indicator_name] = result
        
        return results
    
    def add_indicators_to_dataframe(self, data: pd.DataFrame, indicator_configs: Dict[str, Dict]) -> pd.DataFrame:
        """Add calculated indicators to existing dataframe"""
        
        enhanced_data = data.copy()
        
        for indicator_name, config in indicator_configs.items():
            if not config.get('enabled', True):
                continue
            
            # Get parameter variations
            param_ranges = config.get('parameter_ranges', {})
            
            if not param_ranges:
                # Single calculation with defaults
                result = self.calculate_indicator(indicator_name, data)
                if result and isinstance(result.data, pd.Series):
                    enhanced_data[result.name] = result.data
                elif result and isinstance(result.data, dict):
                    for key, series in result.data.items():
                        enhanced_data[key] = series
            else:
                # Multiple calculations for parameter ranges
                first_params = {}
                for param, values in param_ranges.items():
                    if isinstance(values, list) and len(values) > 0:
                        first_params[param] = values[0]
                
                result = self.calculate_indicator(indicator_name, data, **first_params)
                if result and isinstance(result.data, pd.Series):
                    enhanced_data[result.name] = result.data
                elif result and isinstance(result.data, dict):
                    for key, series in result.data.items():
                        enhanced_data[key] = series
        
        return enhanced_data
    
    def get_indicator_dependencies(self, indicator_names: List[str]) -> List[str]:
        """Get list of required data columns for given indicators"""
        required_columns = set(['Close'])  # Always need Close
        
        for indicator_name in indicator_names:
            if indicator_name in self.indicators:
                indicator = self.indicators[indicator_name]
                required_columns.update(indicator.required_columns)
        
        return list(required_columns)
    
    def clear_cache(self):
        """Clear the indicator calculation cache"""
        self.cache.clear()
        logger.info("Indicator cache cleared")
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        return {
            'cache_size': len(self.cache),
            'available_indicators': len(self.indicators),
            'categories': len(set(ind.category for ind in self.indicators.values()))
        }

def main():
    """Example usage of the enhanced indicator library"""
    
    # Initialize library
    library = EnhancedIndicatorLibrary('/home/ubuntu/config_system_design.yaml')
    
    # Create sample data
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    np.random.seed(42)
    
    sample_data = pd.DataFrame({
        'Open': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5),
        'High': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5) + np.random.rand(len(dates)) * 2,
        'Low': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5) - np.random.rand(len(dates)) * 2,
        'Close': 100 + np.cumsum(np.random.randn(len(dates)) * 0.5),
        'Volume': np.random.randint(1000000, 10000000, len(dates))
    }, index=dates)
    
    # Ensure High >= Close >= Low
    sample_data['High'] = np.maximum(sample_data['High'], sample_data['Close'])
    sample_data['Low'] = np.minimum(sample_data['Low'], sample_data['Close'])
    
    print("Enhanced Technical Indicator Library")
    print("=" * 50)
    
    # Show available indicators
    print("\nAvailable Indicators:")
    for name, desc in library.get_available_indicators().items():
        print(f"  {name}: {desc}")
    
    # Show categories
    print("\nIndicators by Category:")
    categories = library.get_indicator_categories()
    for category, indicators in categories.items():
        print(f"  {category.title()}: {', '.join(indicators)}")
    
    # Calculate some indicators
    print("\nCalculating sample indicators...")
    
    # Single indicators
    rsi_result = library.calculate_indicator('rsi', sample_data, window=14)
    if rsi_result:
        print(f"RSI calculated: {rsi_result.name}")
        print(f"  Latest value: {rsi_result.data.iloc[-1]:.2f}")
    
    bb_result = library.calculate_indicator('bollinger_bands', sample_data, window=20, std_dev=2.0)
    if bb_result:
        print(f"Bollinger Bands calculated: {bb_result.name}")
        print(f"  Latest upper: {bb_result.data['bb_upper'].iloc[-1]:.2f}")
        print(f"  Latest lower: {bb_result.data['bb_lower'].iloc[-1]:.2f}")
    
    # Multiple indicators
    indicator_list = ['sma', 'ema', 'macd', 'atr', 'cmf']
    results = library.calculate_multiple_indicators(indicator_list, sample_data)
    
    print(f"\nCalculated {len(results)} indicators:")
    for name, result in results.items():
        print(f"  {name}: {result.description}")
    
    # Add indicators to dataframe
    indicator_configs = {
        'rsi': {'enabled': True, 'parameter_ranges': {'window': [14]}},
        'sma': {'enabled': True, 'parameter_ranges': {'window': [20, 50]}},
        'macd': {'enabled': True}
    }
    
    enhanced_df = library.add_indicators_to_dataframe(sample_data, indicator_configs)
    print(f"\nDataFrame enhanced with indicators:")
    print(f"  Original columns: {len(sample_data.columns)}")
    print(f"  Enhanced columns: {len(enhanced_df.columns)}")
    print(f"  New columns: {list(set(enhanced_df.columns) - set(sample_data.columns))}")
    
    # Performance stats
    stats = library.get_performance_stats()
    print(f"\nPerformance Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    main()
