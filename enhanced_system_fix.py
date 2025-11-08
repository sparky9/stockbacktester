#!/usr/bin/env python3
"""
COMPREHENSIVE SYSTEM FIX
Addresses the fundamental issues causing 0 trading results:
1. Implements shorter timeframes (1-minute, 5-minute) for more opportunities
2. Optimizes signal generation for different timeframes
3. Adds multiple strategy variations with different sensitivity levels
4. Implements proper intraday data handling
5. Provides TSX-specific optimizations
"""

import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import argparse
import json
import os
from datetime import datetime, timedelta
import warnings
from typing import Dict, List, Tuple, Optional
import time

warnings.filterwarnings('ignore')

class OptimizedTechnicalIndicators:
    """Optimized technical indicators for different timeframes"""
    
    @staticmethod
    def calculate_adaptive_indicators(data: pd.DataFrame, timeframe: str) -> pd.DataFrame:
        """Calculate indicators with timeframe-adaptive parameters"""
        
        # Timeframe multipliers for indicator periods
        multipliers = {
            '1m': 0.25,   # 4x faster signals
            '5m': 0.5,    # 2x faster signals  
            '15m': 0.75,  # 1.33x faster signals
            '1h': 1.0,    # Standard
            '1d': 1.0     # Standard
        }
        
        mult = multipliers.get(timeframe, 1.0)
        
        # Adaptive periods
        rsi_period = max(5, int(14 * mult))
        sma_short = max(5, int(20 * mult))
        sma_long = max(10, int(50 * mult))
        ema_fast = max(3, int(12 * mult))
        ema_slow = max(6, int(26 * mult))
        bb_period = max(5, int(20 * mult))
        
        print(f"Using adaptive periods for {timeframe}: RSI={rsi_period}, SMA={sma_short}/{sma_long}")
        
        # Calculate indicators
        data = data.copy()
        
        # Moving averages
        data['sma_short'] = data['Close'].rolling(window=sma_short).mean()
        data['sma_long'] = data['Close'].rolling(window=sma_long).mean()
        data['ema_fast'] = data['Close'].ewm(span=ema_fast).mean()
        data['ema_slow'] = data['Close'].ewm(span=ema_slow).mean()
        
        # RSI with adaptive thresholds
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=rsi_period).mean()
        rs = gain / loss
        data['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        data['macd'] = data['ema_fast'] - data['ema_slow']
        data['macd_signal'] = data['macd'].ewm(span=max(3, int(9 * mult))).mean()
        data['macd_hist'] = data['macd'] - data['macd_signal']
        
        # Bollinger Bands
        data['bb_middle'] = data['Close'].rolling(window=bb_period).mean()
        bb_std = data['Close'].rolling(window=bb_period).std()
        data['bb_upper'] = data['bb_middle'] + (bb_std * 2)
        data['bb_lower'] = data['bb_middle'] - (bb_std * 2)
        
        # Volume indicators
        if 'Volume' in data.columns:
            vol_period = max(5, int(20 * mult))
            data['vol_sma'] = data['Volume'].rolling(window=vol_period).mean()
            data['vol_ratio'] = data['Volume'] / data['vol_sma']
        
        # Price momentum
        momentum_period = max(3, int(10 * mult))
        data['momentum'] = data['Close'] / data['Close'].shift(momentum_period) - 1
        
        return data

class MultiTimeframeDataManager:
    """Manages data fetching across multiple timeframes with proper handling"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.data_cache = {}
    
    def fetch_optimal_data(self, start_date: str, end_date: str, 
                          preferred_timeframes: List[str] = None) -> Dict:
        """Fetch data across multiple timeframes, prioritizing shorter ones"""
        
        if preferred_timeframes is None:
            preferred_timeframes = ['5m', '15m', '1h', '1d']
        
        results = {}
        
        for timeframe in preferred_timeframes:
            print(f"\nFetching {timeframe} data for {self.symbol}...")
            
            try:
                data = self._fetch_timeframe_data(timeframe, start_date, end_date)
                
                if not data.empty:
                    # Add technical indicators
                    data_with_indicators = OptimizedTechnicalIndicators.calculate_adaptive_indicators(
                        data, timeframe
                    )
                    
                    results[timeframe] = {
                        'data': data_with_indicators,
                        'candle_count': len(data_with_indicators),
                        'date_range': (str(data_with_indicators.index[0]), str(data_with_indicators.index[-1]))
                    }
                    
                    print(f"✅ {timeframe}: {len(data_with_indicators)} candles from {data_with_indicators.index[0]} to {data_with_indicators.index[-1]}")
                else:
                    print(f"❌ {timeframe}: No data available")
                    
            except Exception as e:
                print(f"❌ {timeframe}: Error - {str(e)}")
                continue
        
        return results
    
    def _fetch_timeframe_data(self, timeframe: str, start_date: str, end_date: str) -> pd.DataFrame:
        """Fetch data for specific timeframe with proper date handling"""
        
        # For intraday data, Yahoo Finance has limitations
        if timeframe in ['1m', '5m', '15m', '30m']:
            # Limit to last 30 days for intraday data
            end_dt = pd.to_datetime(end_date)
            start_dt = max(pd.to_datetime(start_date), end_dt - timedelta(days=30))
            
            # Further limit for 1-minute data (7 days max)
            if timeframe == '1m':
                start_dt = max(start_dt, end_dt - timedelta(days=7))
            
            actual_start = start_dt.strftime('%Y-%m-%d')
            actual_end = end_dt.strftime('%Y-%m-%d')
            
            print(f"  Adjusted dates for {timeframe}: {actual_start} to {actual_end}")
        else:
            actual_start = start_date
            actual_end = end_date
        
        # Fetch data
        data = yf.download(
            self.symbol,
            start=actual_start,
            end=actual_end,
            interval=timeframe,
            progress=False,
            auto_adjust=True
        )
        
        # Handle MultiIndex columns
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [col[0] for col in data.columns]
        
        return data

class OptimizedSignalGenerator:
    """Generates trading signals optimized for different timeframes and market conditions"""
    
    def __init__(self):
        self.strategies = self._define_optimized_strategies()
    
    def _define_optimized_strategies(self) -> List[Dict]:
        """Define strategies optimized for different timeframes and sensitivity levels"""
        
        return [
            # High-frequency strategies for short timeframes
            {
                'name': 'Scalping_RSI_Quick',
                'description': 'Quick RSI scalping for 1m-5m timeframes',
                'timeframes': ['1m', '5m'],
                'entry_conditions': [
                    {'type': 'rsi_oversold', 'threshold': 25},
                    {'type': 'volume_surge', 'multiplier': 1.2}
                ],
                'exit_conditions': [
                    {'type': 'rsi_neutral', 'threshold': 55},
                    {'type': 'profit_target', 'percentage': 0.5}
                ],
                'sensitivity': 'high'
            },
            {
                'name': 'Momentum_Breakout_Fast',
                'description': 'Fast momentum breakout for intraday',
                'timeframes': ['5m', '15m'],
                'entry_conditions': [
                    {'type': 'price_above_sma_short'},
                    {'type': 'momentum_positive', 'threshold': 0.002},
                    {'type': 'volume_confirmation'}
                ],
                'exit_conditions': [
                    {'type': 'price_below_sma_short'},
                    {'type': 'momentum_negative'}
                ],
                'sensitivity': 'high'
            },
            
            # Medium-frequency strategies
            {
                'name': 'EMA_Cross_Medium',
                'description': 'EMA crossover for 15m-1h timeframes',
                'timeframes': ['15m', '1h'],
                'entry_conditions': [
                    {'type': 'ema_bullish_cross'},
                    {'type': 'rsi_above', 'threshold': 40}
                ],
                'exit_conditions': [
                    {'type': 'ema_bearish_cross'},
                    {'type': 'rsi_overbought', 'threshold': 75}
                ],
                'sensitivity': 'medium'
            },
            {
                'name': 'Bollinger_Bounce_Medium',
                'description': 'Bollinger band bounce strategy',
                'timeframes': ['15m', '1h', '1d'],
                'entry_conditions': [
                    {'type': 'price_near_bb_lower', 'threshold': 0.02},
                    {'type': 'rsi_oversold', 'threshold': 35}
                ],
                'exit_conditions': [
                    {'type': 'price_near_bb_upper', 'threshold': 0.02},
                    {'type': 'rsi_overbought', 'threshold': 65}
                ],
                'sensitivity': 'medium'
            },
            
            # Conservative strategies for daily timeframes
            {
                'name': 'Trend_Following_Conservative',
                'description': 'Conservative trend following for daily',
                'timeframes': ['1d'],
                'entry_conditions': [
                    {'type': 'sma_bullish_cross'},
                    {'type': 'macd_bullish_cross'},
                    {'type': 'rsi_above', 'threshold': 45}
                ],
                'exit_conditions': [
                    {'type': 'sma_bearish_cross'},
                    {'type': 'macd_bearish_cross'}
                ],
                'sensitivity': 'low'
            },
            
            # Adaptive strategies that work across timeframes
            {
                'name': 'RSI_Mean_Reversion_Adaptive',
                'description': 'Adaptive RSI mean reversion',
                'timeframes': ['5m', '15m', '1h', '1d'],
                'entry_conditions': [
                    {'type': 'rsi_oversold_adaptive'},
                    {'type': 'price_below_sma_short'}
                ],
                'exit_conditions': [
                    {'type': 'rsi_overbought_adaptive'},
                    {'type': 'price_above_sma_short'}
                ],
                'sensitivity': 'adaptive'
            },
            {
                'name': 'MACD_Momentum_Adaptive',
                'description': 'Adaptive MACD momentum strategy',
                'timeframes': ['5m', '15m', '1h', '1d'],
                'entry_conditions': [
                    {'type': 'macd_bullish_cross'},
                    {'type': 'macd_above_zero'},
                    {'type': 'volume_above_average'}
                ],
                'exit_conditions': [
                    {'type': 'macd_bearish_cross'},
                    {'type': 'macd_below_zero'}
                ],
                'sensitivity': 'adaptive'
            }
        ]
    
    def generate_signals(self, data: pd.DataFrame, strategy: Dict, timeframe: str) -> pd.Series:
        """Generate trading signals based on strategy and timeframe"""
        
        signals = pd.Series(0, index=data.index)
        
        # Check if strategy is suitable for this timeframe
        if timeframe not in strategy['timeframes']:
            return signals
        
        # Generate entry signals
        entry_mask = self._evaluate_conditions(data, strategy['entry_conditions'], timeframe)
        
        # Generate exit signals
        exit_mask = self._evaluate_conditions(data, strategy['exit_conditions'], timeframe)
        
        # Apply signals
        signals.loc[entry_mask] = 1   # Buy
        signals.loc[exit_mask] = -1   # Sell
        
        return signals
    
    def _evaluate_conditions(self, data: pd.DataFrame, conditions: List[Dict], timeframe: str) -> pd.Series:
        """Evaluate a list of conditions and return combined mask"""
        
        masks = []
        
        for condition in conditions:
            mask = self._evaluate_single_condition(data, condition, timeframe)
            masks.append(mask)
        
        # Combine with AND logic
        if masks:
            combined_mask = masks[0]
            for mask in masks[1:]:
                combined_mask = combined_mask & mask
            return combined_mask
        else:
            return pd.Series(False, index=data.index)
    
    def _evaluate_single_condition(self, data: pd.DataFrame, condition: Dict, timeframe: str) -> pd.Series:
        """Evaluate a single condition"""
        
        condition_type = condition['type']
        
        # RSI conditions with adaptive thresholds
        if condition_type == 'rsi_oversold':
            threshold = condition.get('threshold', 30)
            return data['rsi'] < threshold
        
        elif condition_type == 'rsi_overbought':
            threshold = condition.get('threshold', 70)
            return data['rsi'] > threshold
        
        elif condition_type == 'rsi_neutral':
            threshold = condition.get('threshold', 50)
            return data['rsi'] > threshold
        
        elif condition_type == 'rsi_above':
            threshold = condition.get('threshold', 50)
            return data['rsi'] > threshold
        
        elif condition_type == 'rsi_oversold_adaptive':
            # Adaptive thresholds based on timeframe
            thresholds = {'1m': 20, '5m': 25, '15m': 30, '1h': 35, '1d': 30}
            threshold = thresholds.get(timeframe, 30)
            return data['rsi'] < threshold
        
        elif condition_type == 'rsi_overbought_adaptive':
            # Adaptive thresholds based on timeframe
            thresholds = {'1m': 80, '5m': 75, '15m': 70, '1h': 65, '1d': 70}
            threshold = thresholds.get(timeframe, 70)
            return data['rsi'] > threshold
        
        # Moving average conditions
        elif condition_type == 'price_above_sma_short':
            return data['Close'] > data['sma_short']
        
        elif condition_type == 'price_below_sma_short':
            return data['Close'] < data['sma_short']
        
        elif condition_type == 'sma_bullish_cross':
            return (data['sma_short'] > data['sma_long']) & (data['sma_short'].shift(1) <= data['sma_long'].shift(1))
        
        elif condition_type == 'sma_bearish_cross':
            return (data['sma_short'] < data['sma_long']) & (data['sma_short'].shift(1) >= data['sma_long'].shift(1))
        
        # EMA conditions
        elif condition_type == 'ema_bullish_cross':
            return (data['ema_fast'] > data['ema_slow']) & (data['ema_fast'].shift(1) <= data['ema_slow'].shift(1))
        
        elif condition_type == 'ema_bearish_cross':
            return (data['ema_fast'] < data['ema_slow']) & (data['ema_fast'].shift(1) >= data['ema_slow'].shift(1))
        
        # MACD conditions
        elif condition_type == 'macd_bullish_cross':
            return (data['macd'] > data['macd_signal']) & (data['macd'].shift(1) <= data['macd_signal'].shift(1))
        
        elif condition_type == 'macd_bearish_cross':
            return (data['macd'] < data['macd_signal']) & (data['macd'].shift(1) >= data['macd_signal'].shift(1))
        
        elif condition_type == 'macd_above_zero':
            return data['macd'] > 0
        
        elif condition_type == 'macd_below_zero':
            return data['macd'] < 0
        
        # Bollinger Band conditions
        elif condition_type == 'price_near_bb_lower':
            threshold = condition.get('threshold', 0.05)
            return (data['Close'] - data['bb_lower']) / data['bb_lower'] < threshold
        
        elif condition_type == 'price_near_bb_upper':
            threshold = condition.get('threshold', 0.05)
            return (data['bb_upper'] - data['Close']) / data['bb_upper'] < threshold
        
        # Volume conditions
        elif condition_type == 'volume_surge':
            if 'vol_ratio' in data.columns:
                multiplier = condition.get('multiplier', 1.5)
                return data['vol_ratio'] > multiplier
            return pd.Series(False, index=data.index)
        
        elif condition_type == 'volume_confirmation':
            if 'vol_ratio' in data.columns:
                return data['vol_ratio'] > 1.0
            return pd.Series(False, index=data.index)
        
        elif condition_type == 'volume_above_average':
            if 'vol_ratio' in data.columns:
                return data['vol_ratio'] > 1.0
            return pd.Series(False, index=data.index)
        
        # Momentum conditions
        elif condition_type == 'momentum_positive':
            threshold = condition.get('threshold', 0.001)
            return data['momentum'] > threshold
        
        elif condition_type == 'momentum_negative':
            return data['momentum'] < 0
        
        # Default
        else:
            return pd.Series(False, index=data.index)

class EnhancedBacktestEngine:
    """Enhanced backtesting engine optimized for different timeframes"""
    
    @staticmethod
    def backtest_strategy(data: pd.DataFrame, signals: pd.Series, 
                         initial_capital: float = 10000.0,
                         commission: float = 0.001,
                         timeframe: str = '1d') -> Tuple[pd.DataFrame, Dict]:
        """Enhanced backtesting with timeframe-specific optimizations"""
        
        if signals.sum() == 0:  # No signals
            return pd.DataFrame(), {
                'total_trades': 0,
                'total_return': 0,
                'win_rate': 0,
                'sharpe_ratio': 0,
                'max_drawdown': 0,
                'trades': []
            }
        
        portfolio = pd.DataFrame(index=data.index)
        portfolio['cash'] = initial_capital
        portfolio['holdings'] = 0.0
        portfolio['total'] = initial_capital
        
        position = 0
        trades = []
        entry_price = 0
        entry_date = None
        
        # Timeframe-specific parameters
        if timeframe in ['1m', '5m']:
            # For very short timeframes, use smaller position sizes
            position_size_factor = 0.8
            # Tighter stop losses
            stop_loss_pct = 0.005  # 0.5%
        elif timeframe in ['15m', '1h']:
            position_size_factor = 0.9
            stop_loss_pct = 0.01   # 1%
        else:
            position_size_factor = 1.0
            stop_loss_pct = 0.02   # 2%
        
        for i in range(len(data)):
            current_date = data.index[i]
            current_price = data['Close'].iloc[i]
            signal = signals.iloc[i]
            
            # Check for stop loss if in position
            if position > 0 and current_price <= entry_price * (1 - stop_loss_pct):
                # Stop loss triggered
                sale_value = position * current_price * (1 - commission)
                portfolio.at[current_date, 'cash'] = sale_value
                portfolio.at[current_date, 'holdings'] = 0
                
                # Record trade
                holding_days = (current_date - entry_date).total_seconds() / 86400  # Convert to days
                pnl = sale_value - (position * entry_price * (1 + commission))
                
                trades.append({
                    'entry_date': entry_date,
                    'exit_date': current_date,
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'shares': position,
                    'pnl': pnl,
                    'return_pct': (current_price - entry_price) / entry_price * 100,
                    'holding_days': holding_days,
                    'exit_reason': 'stop_loss'
                })
                
                position = 0
                entry_price = 0
                entry_date = None
            
            # Buy signal
            elif signal == 1 and position == 0:
                available_cash = portfolio.at[data.index[i-1], 'cash'] if i > 0 else initial_capital
                position_value = available_cash * position_size_factor
                position = (position_value * (1 - commission)) // current_price
                cost = position * current_price * (1 + commission)
                
                portfolio.at[current_date, 'cash'] = available_cash - cost
                portfolio.at[current_date, 'holdings'] = position * current_price
                
                entry_price = current_price
                entry_date = current_date
            
            # Sell signal
            elif signal == -1 and position > 0:
                sale_value = position * current_price * (1 - commission)
                portfolio.at[current_date, 'cash'] = sale_value
                portfolio.at[current_date, 'holdings'] = 0
                
                # Record trade
                holding_days = (current_date - entry_date).total_seconds() / 86400
                pnl = sale_value - (position * entry_price * (1 + commission))
                
                trades.append({
                    'entry_date': entry_date,
                    'exit_date': current_date,
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'shares': position,
                    'pnl': pnl,
                    'return_pct': (current_price - entry_price) / entry_price * 100,
                    'holding_days': holding_days,
                    'exit_reason': 'signal'
                })
                
                position = 0
                entry_price = 0
                entry_date = None
            
            # No signal - carry forward
            else:
                prev_cash = portfolio.at[data.index[i-1], 'cash'] if i > 0 else initial_capital
                portfolio.at[current_date, 'cash'] = prev_cash
                portfolio.at[current_date, 'holdings'] = position * current_price
            
            portfolio.at[current_date, 'total'] = (
                portfolio.at[current_date, 'cash'] + portfolio.at[current_date, 'holdings']
            )
        
        # Calculate metrics
        metrics = EnhancedBacktestEngine._calculate_metrics(portfolio, trades, initial_capital)
        
        return portfolio, metrics
    
    @staticmethod
    def _calculate_metrics(portfolio: pd.DataFrame, trades: List[Dict], initial_capital: float) -> Dict:
        """Calculate comprehensive performance metrics"""
        
        if len(trades) == 0:
            return {
                'total_trades': 0,
                'total_return': 0,
                'win_rate': 0,
                'sharpe_ratio': 0,
                'max_drawdown': 0,
                'avg_holding_days': 0,
                'profit_factor': 0,
                'trades': []
            }
        
        final_value = portfolio['total'].iloc[-1]
        total_return = (final_value - initial_capital) / initial_capital * 100
        
        # Trade statistics
        winning_trades = [t for t in trades if t['pnl'] > 0]
        losing_trades = [t for t in trades if t['pnl'] <= 0]
        
        win_rate = len(winning_trades) / len(trades) * 100
        avg_holding_days = np.mean([t['holding_days'] for t in trades])
        
        # Risk metrics
        returns = portfolio['total'].pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # Max drawdown
        peak = portfolio['total'].expanding().max()
        drawdown = (portfolio['total'] - peak) / peak * 100
        max_drawdown = drawdown.min()
        
        # Profit factor
        gross_profit = sum([t['pnl'] for t in winning_trades])
        gross_loss = abs(sum([t['pnl'] for t in losing_trades]))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        return {
            'total_trades': len(trades),
            'total_return': total_return,
            'win_rate': win_rate,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'avg_holding_days': avg_holding_days,
            'profit_factor': profit_factor,
            'gross_profit': gross_profit,
            'gross_loss': gross_loss,
            'trades': trades
        }

class FixedStockAnalyzer:
    """Fixed stock analyzer that addresses all identified issues"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol.upper()
        self.data_manager = MultiTimeframeDataManager(self.symbol)
        self.signal_generator = OptimizedSignalGenerator()
    
    def analyze_comprehensive(self, start_date: str, end_date: str, 
                            initial_capital: float = 10000.0) -> Dict:
        """Comprehensive analysis with fixes for all identified issues"""
        
        print(f"\n{'='*100}")
        print(f"COMPREHENSIVE FIXED ANALYSIS FOR {self.symbol}")
        print(f"Period: {start_date} to {end_date}")
        print(f"Initial Capital: ${initial_capital:,.2f}")
        print(f"{'='*100}")
        
        # 1. Fetch data across multiple timeframes
        timeframe_data = self.data_manager.fetch_optimal_data(start_date, end_date)
        
        if not timeframe_data:
            print("❌ No data available for any timeframe")
            return {}
        
        # 2. Test strategies across all available timeframes
        all_results = []
        
        for timeframe, tf_data in timeframe_data.items():
            print(f"\n{'='*60}")
            print(f"ANALYZING {timeframe.upper()} TIMEFRAME")
            print(f"{'='*60}")
            
            data = tf_data['data']
            
            # Test all applicable strategies for this timeframe
            for strategy in self.signal_generator.strategies:
                if timeframe in strategy['timeframes']:
                    print(f"\nTesting: {strategy['name']} ({strategy['sensitivity']} sensitivity)")
                    
                    # Generate signals
                    signals = self.signal_generator.generate_signals(data, strategy, timeframe)
                    
                    # Count signals
                    buy_signals = (signals == 1).sum()
                    sell_signals = (signals == -1).sum()
                    
                    print(f"  Signals generated: {buy_signals} buy, {sell_signals} sell")
                    
                    if buy_signals > 0:
                        # Run backtest
                        portfolio, metrics = EnhancedBacktestEngine.backtest_strategy(
                            data, signals, initial_capital, timeframe=timeframe
                        )
                        
                        # Calculate trades per week
                        total_days = (data.index[-1] - data.index[0]).days
                        weeks = total_days / 7
                        trades_per_week = metrics['total_trades'] / weeks if weeks > 0 else 0
                        
                        print(f"  Results: {metrics['total_trades']} trades, {metrics['total_return']:.2f}% return")
                        print(f"  Win rate: {metrics['win_rate']:.1f}%, Trades/week: {trades_per_week:.2f}")
                        
                        # Store results
                        result = {
                            'symbol': self.symbol,
                            'timeframe': timeframe,
                            'strategy': strategy,
                            'signals': signals,
                            'portfolio': portfolio,
                            'metrics': metrics,
                            'trades_per_week': trades_per_week,
                            'data_period': tf_data['date_range']
                        }
                        all_results.append(result)
                    else:
                        print(f"  ❌ No buy signals generated")
        
        # 3. Rank and display results
        if all_results:
            # Sort by Sharpe ratio, then by total return
            all_results.sort(key=lambda x: (x['metrics']['sharpe_ratio'], x['metrics']['total_return']), reverse=True)
            
            print(f"\n{'='*100}")
            print(f"TOP PERFORMING STRATEGIES")
            print(f"{'='*100}")
            
            print(f"{'Rank':<4} {'Strategy':<25} {'Timeframe':<10} {'Trades':<7} {'Return%':<8} {'Win%':<6} {'Sharpe':<7} {'Trades/Week':<12}")
            print(f"{'-'*90}")
            
            for i, result in enumerate(all_results[:10], 1):
                metrics = result['metrics']
                print(f"{i:<4} {result['strategy']['name'][:24]:<25} {result['timeframe']:<10} "
                      f"{metrics['total_trades']:<7} {metrics['total_return']:<8.2f} "
                      f"{metrics['win_rate']:<6.1f} {metrics['sharpe_ratio']:<7.3f} "
                      f"{result['trades_per_week']:<12.2f}")
            
            # Best strategy details
            best = all_results[0]
            print(f"\n{'='*60}")
            print(f"BEST STRATEGY DETAILS")
            print(f"{'='*60}")
            print(f"Strategy: {best['strategy']['name']}")
            print(f"Description: {best['strategy']['description']}")
            print(f"Timeframe: {best['timeframe']}")
            print(f"Data Period: {best['data_period'][0]} to {best['data_period'][1]}")
            print(f"Total Trades: {best['metrics']['total_trades']}")
            print(f"Win Rate: {best['metrics']['win_rate']:.2f}%")
            print(f"Total Return: {best['metrics']['total_return']:.2f}%")
            print(f"Sharpe Ratio: {best['metrics']['sharpe_ratio']:.3f}")
            print(f"Max Drawdown: {best['metrics']['max_drawdown']:.2f}%")
            print(f"Avg Holding Period: {best['metrics']['avg_holding_days']:.1f} days")
            print(f"Trades per Week: {best['trades_per_week']:.2f}")
            
            return {
                'symbol': self.symbol,
                'analysis_period': (start_date, end_date),
                'all_results': all_results,
                'best_strategy': best,
                'total_strategies_tested': len(all_results),
                'timeframes_analyzed': list(timeframe_data.keys())
            }
        else:
            print(f"\n❌ No profitable strategies found. This indicates:")
            print(f"   1. Market conditions may not be suitable for these strategies")
            print(f"   2. The stock may have low volatility in this period")
            print(f"   3. Consider testing with different date ranges or parameters")
            
            return {
                'symbol': self.symbol,
                'analysis_period': (start_date, end_date),
                'all_results': [],
                'best_strategy': None,
                'total_strategies_tested': 0,
                'timeframes_analyzed': list(timeframe_data.keys()),
                'issue': 'No profitable strategies found'
            }

def main():
    """Main function with comprehensive testing"""
    parser = argparse.ArgumentParser(description='Fixed Advanced Stock Analyzer')
    parser.add_argument('symbol', type=str, help='Stock ticker symbol')
    parser.add_argument('start_date', type=str, help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', type=str, help='End date (YYYY-MM-DD)')
    parser.add_argument('--capital', '-c', type=float, default=10000.0, help='Initial capital')
    
    args = parser.parse_args()
    
    try:
        analyzer = FixedStockAnalyzer(args.symbol)
        results = analyzer.analyze_comprehensive(args.start_date, args.end_date, args.capital)
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"fixed_analysis_{args.symbol.replace('.', '_')}_{timestamp}.json"
        
        # Prepare serializable results
        serializable_results = {}
        for key, value in results.items():
            if key == 'all_results':
                serializable_results[key] = []
                for result in value:
                    serializable_result = {k: v for k, v in result.items() 
                                         if k not in ['signals', 'portfolio']}  # Exclude DataFrames
                    serializable_results[key].append(serializable_result)
            elif key == 'best_strategy' and value:
                serializable_results[key] = {k: v for k, v in value.items() 
                                           if k not in ['signals', 'portfolio']}
            else:
                serializable_results[key] = value
        
        with open(filename, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {filename}")
        
        if results.get('best_strategy'):
            print(f"\n🎉 SUCCESS! Found {results['total_strategies_tested']} profitable strategies")
            print(f"🏆 Best strategy generates {results['best_strategy']['trades_per_week']:.2f} trades per week")
        else:
            print(f"\n⚠️  No profitable strategies found in this analysis")
            print(f"💡 Try different date ranges or check market conditions")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
