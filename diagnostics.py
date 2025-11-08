#!/usr/bin/env python3
"""
Comprehensive Diagnostic System for Trading Strategy Analysis
This module provides detailed tracing and debugging capabilities to identify
root causes of low signal generation and trading opportunities.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import json
import logging
from typing import Dict, List, Tuple, Any
import functools
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('diagnostic.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('diagnostics')

def trace_pipeline_stage(stage_name: str):
    """Decorator to trace pipeline stages with detailed logging"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            logger.info(f"=== ENTERING STAGE: {stage_name} ===")
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # Log result characteristics
                if isinstance(result, pd.DataFrame):
                    logger.info(f"Stage {stage_name} returned DataFrame:")
                    logger.info(f"  - Shape: {result.shape}")
                    logger.info(f"  - Columns: {list(result.columns)}")
                    logger.info(f"  - Date range: {result.index[0]} to {result.index[-1]}")
                    logger.info(f"  - NaN values: {result.isnull().sum().sum()}")
                    
                    # Check for signals if present
                    if 'signal' in result.columns:
                        buy_signals = (result['signal'] == 1).sum()
                        sell_signals = (result['signal'] == -1).sum()
                        logger.info(f"  - Buy signals: {buy_signals}")
                        logger.info(f"  - Sell signals: {sell_signals}")
                
                elif isinstance(result, tuple) and len(result) == 2:
                    portfolio, metrics = result
                    if isinstance(portfolio, pd.DataFrame) and isinstance(metrics, dict):
                        logger.info(f"Stage {stage_name} returned backtest results:")
                        logger.info(f"  - Portfolio shape: {portfolio.shape}")
                        logger.info(f"  - Total trades: {metrics.get('total_trades', 0)}")
                        logger.info(f"  - Win rate: {metrics.get('win_rate', 0):.2f}%")
                        logger.info(f"  - Total return: {metrics.get('total_return', 0):.2f}%")
                
                elif isinstance(result, dict):
                    logger.info(f"Stage {stage_name} returned dict with keys: {list(result.keys())}")
                
                logger.info(f"Stage {stage_name} completed in {execution_time:.3f}s")
                logger.info(f"=== EXITING STAGE: {stage_name} ===\n")
                
                return result
                
            except Exception as e:
                logger.error(f"ERROR in stage {stage_name}: {str(e)}")
                logger.error(f"Execution time before error: {time.time() - start_time:.3f}s")
                raise
                
        return wrapper
    return decorator

class DataQualityAnalyzer:
    """Analyzes data quality issues that might prevent signal generation"""
    
    @staticmethod
    def analyze_data_quality(data: pd.DataFrame, symbol: str) -> Dict:
        """Comprehensive data quality analysis"""
        logger.info(f"=== DATA QUALITY ANALYSIS FOR {symbol} ===")
        
        analysis = {
            'symbol': symbol,
            'total_rows': len(data),
            'date_range': (str(data.index[0]), str(data.index[-1])),
            'missing_data': {},
            'price_characteristics': {},
            'volume_characteristics': {},
            'data_gaps': [],
            'quality_score': 0
        }
        
        # Check for missing data
        for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
            if col in data.columns:
                missing_count = data[col].isnull().sum()
                missing_pct = (missing_count / len(data)) * 100
                analysis['missing_data'][col] = {
                    'count': int(missing_count),
                    'percentage': float(missing_pct)
                }
                logger.info(f"Missing {col} data: {missing_count} ({missing_pct:.2f}%)")
        
        # Price characteristics
        if 'Close' in data.columns:
            close_prices = data['Close'].dropna()
            analysis['price_characteristics'] = {
                'min_price': float(close_prices.min()),
                'max_price': float(close_prices.max()),
                'avg_price': float(close_prices.mean()),
                'price_volatility': float(close_prices.std()),
                'daily_returns_std': float(close_prices.pct_change().std()),
                'zero_price_days': int((close_prices == 0).sum())
            }
            
            logger.info(f"Price range: ${close_prices.min():.2f} - ${close_prices.max():.2f}")
            logger.info(f"Average daily volatility: {close_prices.pct_change().std()*100:.2f}%")
        
        # Volume characteristics
        if 'Volume' in data.columns:
            volume = data['Volume'].dropna()
            analysis['volume_characteristics'] = {
                'min_volume': int(volume.min()),
                'max_volume': int(volume.max()),
                'avg_volume': int(volume.mean()),
                'zero_volume_days': int((volume == 0).sum()),
                'volume_consistency': float(volume.std() / volume.mean() if volume.mean() > 0 else 0)
            }
            
            logger.info(f"Volume range: {volume.min():,} - {volume.max():,}")
            logger.info(f"Zero volume days: {(volume == 0).sum()}")
        
        # Check for data gaps (missing trading days)
        if len(data) > 1:
            expected_days = (data.index[-1] - data.index[0]).days
            actual_days = len(data)
            gap_ratio = actual_days / expected_days if expected_days > 0 else 0
            analysis['data_gaps'] = {
                'expected_days': expected_days,
                'actual_days': actual_days,
                'gap_ratio': float(gap_ratio)
            }
            
            logger.info(f"Data completeness: {actual_days}/{expected_days} days ({gap_ratio*100:.1f}%)")
        
        # Calculate overall quality score
        quality_factors = []
        
        # Missing data penalty
        total_missing = sum([v['percentage'] for v in analysis['missing_data'].values()])
        quality_factors.append(max(0, 100 - total_missing))
        
        # Volume consistency
        if analysis['volume_characteristics']:
            zero_vol_pct = (analysis['volume_characteristics']['zero_volume_days'] / len(data)) * 100
            quality_factors.append(max(0, 100 - zero_vol_pct))
        
        # Data completeness
        if analysis['data_gaps']:
            quality_factors.append(analysis['data_gaps']['gap_ratio'] * 100)
        
        analysis['quality_score'] = np.mean(quality_factors) if quality_factors else 0
        
        logger.info(f"Overall data quality score: {analysis['quality_score']:.1f}/100")
        logger.info("=== END DATA QUALITY ANALYSIS ===\n")
        
        return analysis

class SignalAnalyzer:
    """Analyzes signal generation patterns and frequency"""
    
    @staticmethod
    def analyze_indicator_signals(data: pd.DataFrame) -> Dict:
        """Analyze individual indicator signal generation"""
        logger.info("=== INDICATOR SIGNAL ANALYSIS ===")
        
        analysis = {
            'indicator_signals': {},
            'signal_frequency': {},
            'signal_clustering': {},
            'total_potential_signals': 0
        }
        
        # RSI signals
        if 'rsi' in data.columns:
            rsi = data['rsi'].dropna()
            oversold_signals = (rsi < 30).sum()
            overbought_signals = (rsi > 70).sum()
            analysis['indicator_signals']['rsi'] = {
                'oversold_signals': int(oversold_signals),
                'overbought_signals': int(overbought_signals),
                'neutral_periods': int(((rsi >= 30) & (rsi <= 70)).sum())
            }
            logger.info(f"RSI signals - Oversold: {oversold_signals}, Overbought: {overbought_signals}")
        
        # MACD signals
        if 'macd' in data.columns and 'macd_signal' in data.columns:
            macd_bullish = ((data['macd'] > data['macd_signal']) & 
                           (data['macd'].shift(1) <= data['macd_signal'].shift(1))).sum()
            macd_bearish = ((data['macd'] < data['macd_signal']) & 
                           (data['macd'].shift(1) >= data['macd_signal'].shift(1))).sum()
            analysis['indicator_signals']['macd'] = {
                'bullish_crossovers': int(macd_bullish),
                'bearish_crossovers': int(macd_bearish)
            }
            logger.info(f"MACD signals - Bullish: {macd_bullish}, Bearish: {macd_bearish}")
        
        # Moving Average signals
        if 'sma_20' in data.columns and 'sma_50' in data.columns:
            ma_bullish = ((data['sma_20'] > data['sma_50']) & 
                         (data['sma_20'].shift(1) <= data['sma_50'].shift(1))).sum()
            ma_bearish = ((data['sma_20'] < data['sma_50']) & 
                         (data['sma_20'].shift(1) >= data['sma_50'].shift(1))).sum()
            analysis['indicator_signals']['moving_averages'] = {
                'bullish_crossovers': int(ma_bullish),
                'bearish_crossovers': int(ma_bearish)
            }
            logger.info(f"MA signals - Bullish: {ma_bullish}, Bearish: {ma_bearish}")
        
        # Bollinger Band signals
        if all(col in data.columns for col in ['Close', 'bb_upper', 'bb_lower']):
            bb_upper_touches = (data['Close'] >= data['bb_upper']).sum()
            bb_lower_touches = (data['Close'] <= data['bb_lower']).sum()
            analysis['indicator_signals']['bollinger_bands'] = {
                'upper_band_touches': int(bb_upper_touches),
                'lower_band_touches': int(bb_lower_touches)
            }
            logger.info(f"BB signals - Upper touches: {bb_upper_touches}, Lower touches: {bb_lower_touches}")
        
        # Calculate signal frequency (signals per week)
        total_days = len(data)
        weeks = total_days / 7
        total_signals = sum([
            sum(indicator.values()) if isinstance(indicator, dict) else indicator
            for indicator in analysis['indicator_signals'].values()
        ])
        
        analysis['total_potential_signals'] = total_signals
        analysis['signals_per_week'] = total_signals / weeks if weeks > 0 else 0
        
        logger.info(f"Total potential signals: {total_signals}")
        logger.info(f"Signals per week: {analysis['signals_per_week']:.2f}")
        logger.info("=== END INDICATOR SIGNAL ANALYSIS ===\n")
        
        return analysis

class BacktestAnalyzer:
    """Analyzes backtesting logic and trade generation"""
    
    @staticmethod
    def analyze_trade_generation(data: pd.DataFrame, signals: pd.Series) -> Dict:
        """Analyze how signals translate to actual trades"""
        logger.info("=== TRADE GENERATION ANALYSIS ===")
        
        analysis = {
            'signal_stats': {},
            'trade_conversion': {},
            'signal_timing': {},
            'filtering_effects': {}
        }
        
        # Signal statistics
        buy_signals = (signals == 1).sum()
        sell_signals = (signals == -1).sum()
        neutral_signals = (signals == 0).sum()
        
        analysis['signal_stats'] = {
            'total_signals': len(signals),
            'buy_signals': int(buy_signals),
            'sell_signals': int(sell_signals),
            'neutral_periods': int(neutral_signals),
            'signal_density': float(buy_signals / len(signals)) if len(signals) > 0 else 0
        }
        
        logger.info(f"Signal distribution - Buy: {buy_signals}, Sell: {sell_signals}, Neutral: {neutral_signals}")
        
        # Analyze signal timing and clustering
        buy_signal_dates = data.index[signals == 1]
        if len(buy_signal_dates) > 1:
            signal_gaps = [(buy_signal_dates[i] - buy_signal_dates[i-1]).days 
                          for i in range(1, len(buy_signal_dates))]
            analysis['signal_timing'] = {
                'avg_days_between_signals': float(np.mean(signal_gaps)),
                'min_gap_days': int(min(signal_gaps)),
                'max_gap_days': int(max(signal_gaps)),
                'signal_clustering_score': float(np.std(signal_gaps) / np.mean(signal_gaps)) if np.mean(signal_gaps) > 0 else 0
            }
            logger.info(f"Average days between buy signals: {np.mean(signal_gaps):.1f}")
        
        # Simulate basic trade conversion
        position = 0
        trades_executed = 0
        
        for i, signal in enumerate(signals):
            if signal == 1 and position == 0:  # Buy signal, not in position
                position = 1
                trades_executed += 1
            elif signal == -1 and position == 1:  # Sell signal, in position
                position = 0
        
        analysis['trade_conversion'] = {
            'potential_trades': int(buy_signals),
            'executed_trades': trades_executed,
            'conversion_rate': float(trades_executed / buy_signals) if buy_signals > 0 else 0
        }
        
        logger.info(f"Trade conversion: {trades_executed}/{buy_signals} ({analysis['trade_conversion']['conversion_rate']*100:.1f}%)")
        logger.info("=== END TRADE GENERATION ANALYSIS ===\n")
        
        return analysis

class ComprehensiveDiagnostics:
    """Main diagnostic class that orchestrates all analyses"""
    
    def __init__(self):
        self.results = {}
    
    @trace_pipeline_stage("DATA_FETCH")
    def fetch_and_analyze_data(self, symbol: str, start_date: str, end_date: str, 
                              timeframes: List[str] = ['1d', '1h', '15m']) -> Dict:
        """Fetch data across multiple timeframes and analyze quality"""
        
        results = {}
        
        for timeframe in timeframes:
            logger.info(f"Fetching {timeframe} data for {symbol}")
            
            try:
                # Adjust period based on timeframe
                if timeframe in ['15m', '5m', '1m']:
                    # For intraday data, use shorter periods
                    period_days = (pd.to_datetime(end_date) - pd.to_datetime(start_date)).days
                    if period_days > 7:
                        logger.warning(f"Reducing period for {timeframe} data due to API limitations")
                        adjusted_start = (pd.to_datetime(end_date) - timedelta(days=7)).strftime('%Y-%m-%d')
                        data = yf.download(symbol, start=adjusted_start, end=end_date, 
                                         interval=timeframe, progress=False)
                    else:
                        data = yf.download(symbol, start=start_date, end=end_date, 
                                         interval=timeframe, progress=False)
                else:
                    data = yf.download(symbol, start=start_date, end=end_date, 
                                     interval=timeframe, progress=False)
                
                if data.empty:
                    logger.warning(f"No data received for {symbol} {timeframe}")
                    continue
                
                # Flatten MultiIndex columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = [col[0] for col in data.columns]
                
                # Analyze data quality
                quality_analysis = DataQualityAnalyzer.analyze_data_quality(data, f"{symbol}_{timeframe}")
                
                results[timeframe] = {
                    'data': data,
                    'quality_analysis': quality_analysis
                }
                
            except Exception as e:
                logger.error(f"Error fetching {timeframe} data for {symbol}: {e}")
                continue
        
        return results
    
    @trace_pipeline_stage("INDICATOR_CALCULATION")
    def calculate_and_analyze_indicators(self, data: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """Calculate indicators and analyze their signal generation potential"""
        
        # Add basic indicators
        data = data.copy()
        
        # Moving averages
        data['sma_20'] = data['Close'].rolling(window=20).mean()
        data['sma_50'] = data['Close'].rolling(window=50).mean()
        data['ema_12'] = data['Close'].ewm(span=12).mean()
        data['ema_26'] = data['Close'].ewm(span=26).mean()
        
        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        data['macd'] = data['ema_12'] - data['ema_26']
        data['macd_signal'] = data['macd'].ewm(span=9).mean()
        data['macd_hist'] = data['macd'] - data['macd_signal']
        
        # Bollinger Bands
        data['bb_middle'] = data['Close'].rolling(window=20).mean()
        bb_std = data['Close'].rolling(window=20).std()
        data['bb_upper'] = data['bb_middle'] + (bb_std * 2)
        data['bb_lower'] = data['bb_middle'] - (bb_std * 2)
        
        # Analyze signal generation potential
        signal_analysis = SignalAnalyzer.analyze_indicator_signals(data)
        
        return data, signal_analysis
    
    @trace_pipeline_stage("SIGNAL_GENERATION")
    def test_signal_generation(self, data: pd.DataFrame, strategies: List[Dict]) -> Dict:
        """Test multiple signal generation strategies"""
        
        results = {}
        
        for i, strategy in enumerate(strategies):
            strategy_name = f"strategy_{i:03d}"
            logger.info(f"Testing {strategy_name}: {strategy.get('description', 'No description')}")
            
            # Generate signals based on strategy
            signals = self._generate_strategy_signals(data, strategy)
            
            # Analyze signal characteristics
            signal_analysis = BacktestAnalyzer.analyze_trade_generation(data, signals)
            
            results[strategy_name] = {
                'strategy': strategy,
                'signals': signals,
                'analysis': signal_analysis
            }
        
        return results
    
    def _generate_strategy_signals(self, data: pd.DataFrame, strategy: Dict) -> pd.Series:
        """Generate signals for a specific strategy"""
        signals = pd.Series(0, index=data.index)
        
        # Simple RSI strategy example
        if 'rsi_oversold' in str(strategy):
            buy_condition = data['rsi'] < 30
            sell_condition = data['rsi'] > 70
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        # MACD crossover strategy
        elif 'macd_cross' in str(strategy):
            buy_condition = ((data['macd'] > data['macd_signal']) & 
                           (data['macd'].shift(1) <= data['macd_signal'].shift(1)))
            sell_condition = ((data['macd'] < data['macd_signal']) & 
                            (data['macd'].shift(1) >= data['macd_signal'].shift(1)))
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        return signals
    
    def run_comprehensive_diagnosis(self, symbol: str, start_date: str, end_date: str) -> Dict:
        """Run complete diagnostic analysis"""
        
        logger.info(f"Starting comprehensive diagnosis for {symbol} ({start_date} to {end_date})")
        
        # 1. Data fetching and quality analysis
        data_results = self.fetch_and_analyze_data(symbol, start_date, end_date)
        
        # 2. For each timeframe, analyze indicators and signals
        timeframe_results = {}
        
        for timeframe, tf_data in data_results.items():
            logger.info(f"Analyzing {timeframe} timeframe")
            
            data = tf_data['data']
            
            # Calculate indicators
            data_with_indicators, indicator_analysis = self.calculate_and_analyze_indicators(data)
            
            # Test basic signal strategies
            test_strategies = [
                {'description': 'RSI Oversold/Overbought', 'type': 'rsi_oversold'},
                {'description': 'MACD Crossover', 'type': 'macd_cross'},
            ]
            
            signal_results = self.test_signal_generation(data_with_indicators, test_strategies)
            
            timeframe_results[timeframe] = {
                'data_quality': tf_data['quality_analysis'],
                'indicator_analysis': indicator_analysis,
                'signal_results': signal_results,
                'data_shape': data.shape,
                'date_range': (str(data.index[0]), str(data.index[-1]))
            }
        
        # 3. Generate comprehensive report
        report = self._generate_diagnostic_report(symbol, start_date, end_date, timeframe_results)
        
        return {
            'symbol': symbol,
            'analysis_period': (start_date, end_date),
            'timeframe_results': timeframe_results,
            'diagnostic_report': report
        }
    
    def _generate_diagnostic_report(self, symbol: str, start_date: str, end_date: str, 
                                  timeframe_results: Dict) -> Dict:
        """Generate comprehensive diagnostic report"""
        
        report = {
            'summary': {},
            'issues_identified': [],
            'recommendations': [],
            'data_quality_scores': {},
            'signal_generation_potential': {}
        }
        
        # Analyze across timeframes
        for timeframe, results in timeframe_results.items():
            quality_score = results['data_quality']['quality_score']
            report['data_quality_scores'][timeframe] = quality_score
            
            # Check for issues
            if quality_score < 80:
                report['issues_identified'].append(f"Low data quality for {timeframe} ({quality_score:.1f}/100)")
            
            # Signal generation potential
            total_signals = results['indicator_analysis']['total_potential_signals']
            signals_per_week = results['indicator_analysis']['signals_per_week']
            
            report['signal_generation_potential'][timeframe] = {
                'total_signals': total_signals,
                'signals_per_week': signals_per_week
            }
            
            if signals_per_week < 1:
                report['issues_identified'].append(f"Very low signal frequency for {timeframe} ({signals_per_week:.2f}/week)")
        
        # Generate recommendations
        if len(report['issues_identified']) == 0:
            report['recommendations'].append("Data quality and signal generation appear adequate")
        else:
            if any('data quality' in issue for issue in report['issues_identified']):
                report['recommendations'].append("Consider using different data source or timeframe")
            
            if any('signal frequency' in issue for issue in report['issues_identified']):
                report['recommendations'].append("Try shorter timeframes (1m, 5m) for more trading opportunities")
                report['recommendations'].append("Consider less restrictive entry/exit criteria")
                report['recommendations'].append("Test with more volatile stocks or different market conditions")
        
        return report

if __name__ == "__main__":
    # Example usage
    diagnostics = ComprehensiveDiagnostics()
    
    # Test with a TSX stock
    result = diagnostics.run_comprehensive_diagnosis("SHOP.TO", "2024-06-01", "2024-09-01")
    
    # Save results
    with open('diagnostic_results.json', 'w') as f:
        # Convert non-serializable objects
        serializable_result = {}
        for key, value in result.items():
            if key == 'timeframe_results':
                serializable_result[key] = {}
                for tf, tf_data in value.items():
                    serializable_result[key][tf] = {
                        k: v for k, v in tf_data.items() if k != 'data'  # Exclude DataFrame
                    }
            else:
                serializable_result[key] = value
        
        json.dump(serializable_result, f, indent=2, default=str)
    
    print("Diagnostic analysis complete. Results saved to diagnostic_results.json")
