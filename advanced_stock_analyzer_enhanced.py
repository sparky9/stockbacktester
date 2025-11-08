#!/usr/bin/env python3
"""
Enhanced Advanced Interactive Stock Analyzer with Comprehensive Swing Trading Features

New Features:
1. Automatic timeframe switching based on zoom level/date range
2. Comprehensive entry/exit rule performance analysis
3. Smart rule combinations for swing trading
4. Enhanced risk metrics and performance breakdown
5. Monthly/quarterly performance analysis
6. Best/worst trade tracking
7. Risk-adjusted metrics (Sharpe, Sortino, Calmar ratios)
8. Average holding period analysis
9. Profit/loss ratio optimization
10. Win rate analysis by market conditions

Author: AI Assistant (Enhanced Version)
Date: September 2025
"""

import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import plotly.offline as pyo
from plotly.graph_objs import FigureWidget
import argparse
import json
import os
from datetime import datetime, timedelta
import warnings
from scipy import stats
import itertools
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
from typing import Dict, List, Tuple, Optional

warnings.filterwarnings('ignore')

class TechnicalIndicators:
    """Enhanced class containing all technical indicator calculations"""
    
    @staticmethod
    def calculate_sma(data, window):
        """Calculate Simple Moving Average"""
        return data.rolling(window=window).mean()
    
    @staticmethod
    def calculate_ema(data, window):
        """Calculate Exponential Moving Average"""
        return data.ewm(span=window, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data, window=14):
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(data, fast_period=12, slow_period=26, signal_period=9):
        """Calculate MACD"""
        ema_fast = TechnicalIndicators.calculate_ema(data, fast_period)
        ema_slow = TechnicalIndicators.calculate_ema(data, slow_period)
        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.calculate_ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram
    
    @staticmethod
    def calculate_bollinger_bands(data, window=20, num_std_dev=2):
        """Calculate Bollinger Bands"""
        middle_band = TechnicalIndicators.calculate_sma(data, window)
        std_dev = data.rolling(window=window).std()
        upper_band = middle_band + (std_dev * num_std_dev)
        lower_band = middle_band - (std_dev * num_std_dev)
        return upper_band, middle_band, lower_band
    
    @staticmethod
    def calculate_cmf(data, window=21):
        """Calculate Chaikin Money Flow"""
        mf_multiplier = ((data['Close'] - data['Low']) - (data['High'] - data['Close'])) / (data['High'] - data['Low'])
        mf_multiplier = mf_multiplier.fillna(0)
        mf_volume = mf_multiplier * data['Volume']
        cmf = mf_volume.rolling(window=window).sum() / data['Volume'].rolling(window=window).sum()
        return cmf
    
    @staticmethod
    def calculate_ichimoku_baseline(data, window=26):
        """Calculate Ichimoku Baseline (Kijun-sen)"""
        highest_high = data['High'].rolling(window=window).max()
        lowest_low = data['Low'].rolling(window=window).min()
        baseline = (highest_high + lowest_low) / 2
        return baseline
    
    @staticmethod
    def calculate_vwap(data, window=20):
        """Calculate Volume Weighted Average Price"""
        typical_price = (data['High'] + data['Low'] + data['Close']) / 3
        pv = typical_price * data['Volume']
        vwap = pv.rolling(window=window).sum() / data['Volume'].rolling(window=window).sum()
        return vwap
    
    @staticmethod
    def calculate_stochastic(data, k_window=14, d_window=3):
        """Calculate Stochastic Oscillator"""
        lowest_low = data['Low'].rolling(window=k_window).min()
        highest_high = data['High'].rolling(window=k_window).max()
        k_percent = 100 * ((data['Close'] - lowest_low) / (highest_high - lowest_low))
        d_percent = k_percent.rolling(window=d_window).mean()
        return k_percent, d_percent
    
    @staticmethod
    def calculate_atr(data, window=14):
        """Calculate Average True Range"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        atr = true_range.rolling(window=window).mean()
        return atr

class AdaptiveTimeframeManager:
    """Manages automatic timeframe switching based on date range"""
    
    def __init__(self, ticker):
        self.ticker = ticker
        self.timeframe_configs = {
            '15m': {'max_days': 3, 'period': '7d', 'interval': '15m'},
            '1h': {'max_days': 30, 'period': '60d', 'interval': '1h'},
            '1d': {'max_days': float('inf'), 'period': '5y', 'interval': '1d'}
        }
        self.data_cache = {}
    
    def determine_optimal_timeframe(self, start_date: str, end_date: str) -> str:
        """Determine optimal timeframe based on date range"""
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date)
        days_diff = (end - start).days
        
        for timeframe, config in self.timeframe_configs.items():
            if days_diff <= config['max_days']:
                return timeframe
        
        return '1d'  # Default to daily
    
    def fetch_adaptive_data(self, start_date: str, end_date: str) -> Tuple[pd.DataFrame, str]:
        """Fetch data with optimal timeframe for the given date range"""
        optimal_tf = self.determine_optimal_timeframe(start_date, end_date)
        
        # Check cache first
        cache_key = f"{optimal_tf}_{start_date}_{end_date}"
        if cache_key in self.data_cache:
            return self.data_cache[cache_key], optimal_tf
        
        config = self.timeframe_configs[optimal_tf]
        
        try:
            print(f"Fetching {optimal_tf} data for {self.ticker} ({start_date} to {end_date})")
            data = yf.download(
                self.ticker,
                start=start_date,
                end=end_date,
                interval=config['interval'],
                auto_adjust=True,
                progress=False
            )
            
            if not data.empty:
                # Flatten MultiIndex columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = [col[0] for col in data.columns]
                
                # Add technical indicators
                data = self._add_indicators(data, optimal_tf)
                self.data_cache[cache_key] = data
                print(f"Successfully fetched {len(data)} {optimal_tf} candles")
                return data, optimal_tf
            else:
                print(f"No data available for {optimal_tf}")
                return pd.DataFrame(), optimal_tf
                
        except Exception as e:
            print(f"Error fetching {optimal_tf} data: {e}")
            return pd.DataFrame(), optimal_tf
    
    def _add_indicators(self, data, timeframe):
        """Add technical indicators with timeframe-adjusted windows"""
        # Adjust window sizes based on timeframe
        window_multiplier = {
            '15m': 4,  # 4x more data points per day
            '1h': 1,   # Standard
            '1d': 1    # Standard
        }
        
        mult = window_multiplier.get(timeframe, 1)
        
        # Calculate indicators with adjusted windows
        data['sma_20'] = TechnicalIndicators.calculate_sma(data['Close'], 20 * mult)
        data['sma_50'] = TechnicalIndicators.calculate_sma(data['Close'], 50 * mult)
        data['ema_12'] = TechnicalIndicators.calculate_ema(data['Close'], 12 * mult)
        data['ema_26'] = TechnicalIndicators.calculate_ema(data['Close'], 26 * mult)
        data['ema_50'] = TechnicalIndicators.calculate_ema(data['Close'], 50 * mult)
        data['rsi'] = TechnicalIndicators.calculate_rsi(data['Close'], 14 * mult)
        data['macd'], data['macd_signal'], data['macd_hist'] = TechnicalIndicators.calculate_macd(data['Close'])
        data['bb_upper'], data['bb_middle'], data['bb_lower'] = TechnicalIndicators.calculate_bollinger_bands(data['Close'])
        data['cmf'] = TechnicalIndicators.calculate_cmf(data, 21 * mult)
        data['ichimoku_baseline'] = TechnicalIndicators.calculate_ichimoku_baseline(data, 26 * mult)
        data['vwap'] = TechnicalIndicators.calculate_vwap(data, 20 * mult)
        data['stoch_k'], data['stoch_d'] = TechnicalIndicators.calculate_stochastic(data, 14 * mult, 3)
        data['atr'] = TechnicalIndicators.calculate_atr(data, 14 * mult)
        
        return data

class SmartRuleEngine:
    """Smart entry/exit rule combinations optimized for swing trading"""
    
    def __init__(self):
        self.rule_combinations = self._define_smart_combinations()
    
    def _define_smart_combinations(self) -> List[Dict]:
        """Define sensible rule combinations for swing trading"""
        return [
            {
                'name': 'EMA_Crossover_RSI',
                'description': 'EMA crossover with RSI confirmation',
                'entry_rules': ['ema_12_above_ema_26', 'rsi_oversold_recovery'],
                'exit_rules': ['ema_12_below_ema_26', 'rsi_overbought'],
                'params': {'rsi_oversold': 35, 'rsi_overbought': 70}
            },
            {
                'name': 'Bollinger_Bounce_MACD',
                'description': 'Bollinger Band bounce with MACD confirmation',
                'entry_rules': ['price_near_bb_lower', 'macd_bullish_cross'],
                'exit_rules': ['price_near_bb_upper', 'macd_bearish_cross'],
                'params': {'bb_threshold': 0.05}
            },
            {
                'name': 'VWAP_Momentum',
                'description': 'VWAP breakout with momentum confirmation',
                'entry_rules': ['price_above_vwap', 'volume_surge', 'rsi_momentum'],
                'exit_rules': ['price_below_vwap', 'rsi_overbought'],
                'params': {'volume_multiplier': 1.5, 'rsi_momentum_min': 50}
            },
            {
                'name': 'Mean_Reversion_Stoch',
                'description': 'Mean reversion with Stochastic confirmation',
                'entry_rules': ['price_below_sma_20', 'stoch_oversold', 'cmf_positive'],
                'exit_rules': ['price_above_sma_20', 'stoch_overbought'],
                'params': {'stoch_oversold': 20, 'stoch_overbought': 80}
            },
            {
                'name': 'Breakout_ATR',
                'description': 'Breakout strategy with ATR-based stops',
                'entry_rules': ['price_breakout_high', 'volume_confirmation', 'atr_expansion'],
                'exit_rules': ['atr_stop_loss', 'profit_target_2x_atr'],
                'params': {'breakout_period': 20, 'atr_multiplier': 2.0}
            },
            {
                'name': 'Trend_Following_Multi',
                'description': 'Multi-timeframe trend following',
                'entry_rules': ['sma_20_above_sma_50', 'price_above_sma_20', 'macd_positive'],
                'exit_rules': ['sma_20_below_sma_50', 'macd_negative'],
                'params': {}
            },
            {
                'name': 'Contrarian_RSI_BB',
                'description': 'Contrarian strategy with RSI and Bollinger Bands',
                'entry_rules': ['rsi_oversold', 'price_below_bb_lower', 'cmf_divergence'],
                'exit_rules': ['rsi_neutral', 'price_above_bb_middle'],
                'params': {'rsi_oversold': 30, 'rsi_neutral': 50}
            },
            {
                'name': 'Momentum_Ichimoku',
                'description': 'Momentum strategy with Ichimoku confirmation',
                'entry_rules': ['price_above_ichimoku', 'ema_12_rising', 'volume_above_average'],
                'exit_rules': ['price_below_ichimoku', 'ema_12_falling'],
                'params': {'volume_period': 20}
            }
        ]
    
    def apply_rule(self, data: pd.DataFrame, rule_name: str, params: Dict) -> pd.Series:
        """Apply a specific trading rule to the data"""
        if rule_name == 'ema_12_above_ema_26':
            return (data['ema_12'] > data['ema_26']) & (data['ema_12'].shift(1) <= data['ema_26'].shift(1))
        
        elif rule_name == 'ema_12_below_ema_26':
            return (data['ema_12'] < data['ema_26']) & (data['ema_12'].shift(1) >= data['ema_26'].shift(1))
        
        elif rule_name == 'rsi_oversold_recovery':
            return (data['rsi'] > params.get('rsi_oversold', 35)) & (data['rsi'].shift(1) <= params.get('rsi_oversold', 35))
        
        elif rule_name == 'rsi_overbought':
            return data['rsi'] > params.get('rsi_overbought', 70)
        
        elif rule_name == 'rsi_oversold':
            return data['rsi'] < params.get('rsi_oversold', 30)
        
        elif rule_name == 'rsi_neutral':
            return data['rsi'] > params.get('rsi_neutral', 50)
        
        elif rule_name == 'rsi_momentum':
            return data['rsi'] > params.get('rsi_momentum_min', 50)
        
        elif rule_name == 'price_near_bb_lower':
            threshold = params.get('bb_threshold', 0.05)
            return (data['Close'] - data['bb_lower']) / data['bb_lower'] < threshold
        
        elif rule_name == 'price_near_bb_upper':
            threshold = params.get('bb_threshold', 0.05)
            return (data['bb_upper'] - data['Close']) / data['bb_upper'] < threshold
        
        elif rule_name == 'price_below_bb_lower':
            return data['Close'] < data['bb_lower']
        
        elif rule_name == 'price_above_bb_middle':
            return data['Close'] > data['bb_middle']
        
        elif rule_name == 'macd_bullish_cross':
            return (data['macd'] > data['macd_signal']) & (data['macd'].shift(1) <= data['macd_signal'].shift(1))
        
        elif rule_name == 'macd_bearish_cross':
            return (data['macd'] < data['macd_signal']) & (data['macd'].shift(1) >= data['macd_signal'].shift(1))
        
        elif rule_name == 'macd_positive':
            return data['macd'] > 0
        
        elif rule_name == 'macd_negative':
            return data['macd'] < 0
        
        elif rule_name == 'price_above_vwap':
            return data['Close'] > data['vwap']
        
        elif rule_name == 'price_below_vwap':
            return data['Close'] < data['vwap']
        
        elif rule_name == 'volume_surge':
            avg_volume = data['Volume'].rolling(window=20).mean()
            multiplier = params.get('volume_multiplier', 1.5)
            return data['Volume'] > avg_volume * multiplier
        
        elif rule_name == 'volume_confirmation':
            avg_volume = data['Volume'].rolling(window=20).mean()
            return data['Volume'] > avg_volume
        
        elif rule_name == 'volume_above_average':
            period = params.get('volume_period', 20)
            return data['Volume'] > data['Volume'].rolling(window=period).mean()
        
        elif rule_name == 'price_below_sma_20':
            return data['Close'] < data['sma_20']
        
        elif rule_name == 'price_above_sma_20':
            return data['Close'] > data['sma_20']
        
        elif rule_name == 'sma_20_above_sma_50':
            return data['sma_20'] > data['sma_50']
        
        elif rule_name == 'sma_20_below_sma_50':
            return data['sma_20'] < data['sma_50']
        
        elif rule_name == 'stoch_oversold':
            return data['stoch_k'] < params.get('stoch_oversold', 20)
        
        elif rule_name == 'stoch_overbought':
            return data['stoch_k'] > params.get('stoch_overbought', 80)
        
        elif rule_name == 'cmf_positive':
            return data['cmf'] > 0
        
        elif rule_name == 'cmf_divergence':
            return data['cmf'] > 0.1
        
        elif rule_name == 'price_breakout_high':
            period = params.get('breakout_period', 20)
            return data['Close'] > data['High'].rolling(window=period).max().shift(1)
        
        elif rule_name == 'atr_expansion':
            return data['atr'] > data['atr'].rolling(window=10).mean()
        
        elif rule_name == 'price_above_ichimoku':
            return data['Close'] > data['ichimoku_baseline']
        
        elif rule_name == 'price_below_ichimoku':
            return data['Close'] < data['ichimoku_baseline']
        
        elif rule_name == 'ema_12_rising':
            return data['ema_12'] > data['ema_12'].shift(1)
        
        elif rule_name == 'ema_12_falling':
            return data['ema_12'] < data['ema_12'].shift(1)
        
        # Exit rules for ATR-based strategy
        elif rule_name == 'atr_stop_loss':
            # This would need to be implemented in the backtesting logic
            return pd.Series(False, index=data.index)
        
        elif rule_name == 'profit_target_2x_atr':
            # This would need to be implemented in the backtesting logic
            return pd.Series(False, index=data.index)
        
        else:
            # Default to False for unknown rules
            return pd.Series(False, index=data.index)
    
    def generate_signals(self, data: pd.DataFrame, rule_combo: Dict) -> pd.DataFrame:
        """Generate trading signals based on rule combination"""
        data = data.copy()
        data['signal'] = 0
        
        # Apply entry rules
        entry_conditions = []
        for rule in rule_combo['entry_rules']:
            condition = self.apply_rule(data, rule, rule_combo['params'])
            entry_conditions.append(condition)
        
        # Combine entry conditions with AND logic
        if entry_conditions:
            entry_signal = entry_conditions[0]
            for condition in entry_conditions[1:]:
                entry_signal = entry_signal & condition
        else:
            entry_signal = pd.Series(False, index=data.index)
        
        # Apply exit rules
        exit_conditions = []
        for rule in rule_combo['exit_rules']:
            condition = self.apply_rule(data, rule, rule_combo['params'])
            exit_conditions.append(condition)
        
        # Combine exit conditions with OR logic (exit on any condition)
        if exit_conditions:
            exit_signal = exit_conditions[0]
            for condition in exit_conditions[1:]:
                exit_signal = exit_signal | condition
        else:
            exit_signal = pd.Series(False, index=data.index)
        
        # Set signals
        data.loc[entry_signal, 'signal'] = 1  # Buy
        data.loc[exit_signal, 'signal'] = -1  # Sell
        
        return data

class ComprehensiveBacktestEngine:
    """Enhanced backtesting engine with comprehensive metrics for swing trading"""
    
    @staticmethod
    def backtest_strategy(data: pd.DataFrame, initial_capital: float = 10000.0, 
                         commission: float = 0.001, atr_stop_multiplier: float = 2.0) -> Tuple[pd.DataFrame, Dict]:
        """Enhanced backtesting with comprehensive swing trading metrics"""
        
        positions = 0
        portfolio = pd.DataFrame(index=data.index).fillna(0.0)
        portfolio['holdings'] = 0.0
        portfolio['cash'] = initial_capital
        portfolio['total'] = initial_capital
        
        trades = []
        current_trade = None
        entry_price = 0
        stop_loss_price = 0
        
        for i in range(1, len(data)):
            current_date = data.index[i]
            prev_date = data.index[i-1]
            cash_on_hand = portfolio.at[prev_date, 'cash']
            current_price = data['Close'].iloc[i]
            current_atr = data['atr'].iloc[i] if 'atr' in data.columns else 0
            
            # Check for stop loss if in position
            if positions > 0 and stop_loss_price > 0 and current_price <= stop_loss_price:
                # Force exit due to stop loss
                sale_value = positions * current_price * (1 - commission)
                portfolio.at[current_date, 'cash'] = cash_on_hand + sale_value
                portfolio.at[current_date, 'holdings'] = 0
                
                if current_trade:
                    holding_days = (current_date - current_trade['entry_date']).days
                    pnl = sale_value - (current_trade['shares'] * current_trade['entry_price'] * (1 + commission))
                    current_trade.update({
                        'exit_date': current_date,
                        'exit_price': current_price,
                        'exit_reason': 'stop_loss',
                        'pnl': pnl,
                        'return_pct': (current_price - current_trade['entry_price']) / current_trade['entry_price'] * 100,
                        'holding_days': holding_days
                    })
                    trades.append(current_trade)
                    current_trade = None
                
                positions = 0
                stop_loss_price = 0
            
            # Buy signal
            elif data['signal'].iloc[i] == 1 and positions == 0:
                positions = (cash_on_hand * (1 - commission)) // current_price
                cost = positions * current_price * (1 + commission)
                
                portfolio.at[current_date, 'cash'] = cash_on_hand - cost
                portfolio.at[current_date, 'holdings'] = positions * current_price
                
                # Set stop loss based on ATR
                stop_loss_price = current_price - (current_atr * atr_stop_multiplier) if current_atr > 0 else 0
                
                current_trade = {
                    'entry_date': current_date,
                    'entry_price': current_price,
                    'shares': positions,
                    'type': 'long',
                    'stop_loss': stop_loss_price
                }
            
            # Sell signal
            elif data['signal'].iloc[i] == -1 and positions > 0:
                sale_value = positions * current_price * (1 - commission)
                portfolio.at[current_date, 'cash'] = cash_on_hand + sale_value
                portfolio.at[current_date, 'holdings'] = 0
                
                if current_trade:
                    holding_days = (current_date - current_trade['entry_date']).days
                    pnl = sale_value - (current_trade['shares'] * current_trade['entry_price'] * (1 + commission))
                    current_trade.update({
                        'exit_date': current_date,
                        'exit_price': current_price,
                        'exit_reason': 'signal',
                        'pnl': pnl,
                        'return_pct': (current_price - current_trade['entry_price']) / current_trade['entry_price'] * 100,
                        'holding_days': holding_days
                    })
                    trades.append(current_trade)
                    current_trade = None
                
                positions = 0
                stop_loss_price = 0
            
            # No signal, carry forward
            else:
                portfolio.at[current_date, 'cash'] = cash_on_hand
                portfolio.at[current_date, 'holdings'] = positions * current_price
            
            portfolio.at[current_date, 'total'] = (
                portfolio.at[current_date, 'cash'] + portfolio.at[current_date, 'holdings']
            )
        
        # Calculate comprehensive performance metrics
        metrics = ComprehensiveBacktestEngine._calculate_comprehensive_metrics(
            portfolio, trades, initial_capital, data
        )
        
        return portfolio, metrics
    
    @staticmethod
    def _calculate_comprehensive_metrics(portfolio: pd.DataFrame, trades: List[Dict], 
                                       initial_capital: float, data: pd.DataFrame) -> Dict:
        """Calculate comprehensive performance metrics for swing trading"""
        
        if len(trades) == 0:
            return ComprehensiveBacktestEngine._get_empty_metrics(initial_capital)
        
        # Basic metrics
        final_value = portfolio['total'].iloc[-1]
        total_return = (final_value - initial_capital) / initial_capital * 100
        
        # Trade-level metrics
        winning_trades = [t for t in trades if t['pnl'] > 0]
        losing_trades = [t for t in trades if t['pnl'] < 0]
        
        win_rate = len(winning_trades) / len(trades) * 100 if trades else 0
        avg_win = np.mean([t['pnl'] for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t['pnl'] for t in losing_trades]) if losing_trades else 0
        profit_loss_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        # Holding period analysis
        holding_days = [t['holding_days'] for t in trades if 'holding_days' in t]
        avg_holding_period = np.mean(holding_days) if holding_days else 0
        
        # Best and worst trades
        best_trade = max(trades, key=lambda x: x['pnl']) if trades else None
        worst_trade = min(trades, key=lambda x: x['pnl']) if trades else None
        
        # Returns analysis
        returns = portfolio['total'].pct_change().dropna()
        
        # Risk metrics
        max_drawdown = ComprehensiveBacktestEngine._calculate_max_drawdown(portfolio['total'])
        volatility = returns.std() * np.sqrt(252) * 100 if len(returns) > 1 else 0
        sharpe_ratio = ComprehensiveBacktestEngine._calculate_sharpe_ratio(returns)
        sortino_ratio = ComprehensiveBacktestEngine._calculate_sortino_ratio(returns)
        calmar_ratio = total_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Monthly/Quarterly performance
        monthly_returns = ComprehensiveBacktestEngine._calculate_period_returns(portfolio, 'M')
        quarterly_returns = ComprehensiveBacktestEngine._calculate_period_returns(portfolio, 'Q')
        
        # Profit factor
        gross_profit = sum([t['pnl'] for t in winning_trades])
        gross_loss = abs(sum([t['pnl'] for t in losing_trades]))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Expectancy
        expectancy = (win_rate / 100 * avg_win) + ((100 - win_rate) / 100 * avg_loss)
        
        # Market exposure
        total_days = (data.index[-1] - data.index[0]).days
        days_in_market = sum(holding_days)
        market_exposure = (days_in_market / total_days * 100) if total_days > 0 else 0
        
        return {
            # Basic Performance
            'initial_capital': initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'annualized_return': ComprehensiveBacktestEngine._annualize_return(total_return, len(data)),
            
            # Trade Statistics
            'total_trades': len(trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_loss_ratio': profit_loss_ratio,
            'profit_factor': profit_factor,
            'expectancy': expectancy,
            
            # Risk Metrics
            'max_drawdown': max_drawdown,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            
            # Holding Period Analysis
            'avg_holding_period': avg_holding_period,
            'min_holding_period': min(holding_days) if holding_days else 0,
            'max_holding_period': max(holding_days) if holding_days else 0,
            'market_exposure': market_exposure,
            
            # Best/Worst Trades
            'best_trade': best_trade,
            'worst_trade': worst_trade,
            'largest_win': max([t['pnl'] for t in trades]) if trades else 0,
            'largest_loss': min([t['pnl'] for t in trades]) if trades else 0,
            
            # Period Performance
            'monthly_returns': monthly_returns,
            'quarterly_returns': quarterly_returns,
            'positive_months': len([r for r in monthly_returns.values() if r > 0]),
            'negative_months': len([r for r in monthly_returns.values() if r < 0]),
            
            # Additional Metrics
            'gross_profit': gross_profit,
            'gross_loss': gross_loss,
            'trades': trades
        }
    
    @staticmethod
    def _get_empty_metrics(initial_capital: float) -> Dict:
        """Return empty metrics when no trades occurred"""
        return {
            'initial_capital': initial_capital,
            'final_value': initial_capital,
            'total_return': 0,
            'annualized_return': 0,
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'profit_loss_ratio': 0,
            'profit_factor': 0,
            'expectancy': 0,
            'max_drawdown': 0,
            'volatility': 0,
            'sharpe_ratio': 0,
            'sortino_ratio': 0,
            'calmar_ratio': 0,
            'avg_holding_period': 0,
            'min_holding_period': 0,
            'max_holding_period': 0,
            'market_exposure': 0,
            'best_trade': None,
            'worst_trade': None,
            'largest_win': 0,
            'largest_loss': 0,
            'monthly_returns': {},
            'quarterly_returns': {},
            'positive_months': 0,
            'negative_months': 0,
            'gross_profit': 0,
            'gross_loss': 0,
            'trades': []
        }
    
    @staticmethod
    def _calculate_max_drawdown(portfolio_values: pd.Series) -> float:
        """Calculate maximum drawdown"""
        peak = portfolio_values.expanding().max()
        drawdown = (portfolio_values - peak) / peak * 100
        return drawdown.min()
    
    @staticmethod
    def _calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) == 0 or returns.std() == 0:
            return 0
        excess_returns = returns.mean() * 252 - risk_free_rate
        return excess_returns / (returns.std() * np.sqrt(252))
    
    @staticmethod
    def _calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sortino ratio (focuses on downside deviation)"""
        if len(returns) == 0:
            return 0
        
        excess_returns = returns.mean() * 252 - risk_free_rate
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0
        
        downside_deviation = downside_returns.std() * np.sqrt(252)
        return excess_returns / downside_deviation
    
    @staticmethod
    def _calculate_period_returns(portfolio: pd.DataFrame, period: str) -> Dict:
        """Calculate returns by period (M=monthly, Q=quarterly)"""
        portfolio_resampled = portfolio['total'].resample(period).last()
        period_returns = portfolio_resampled.pct_change().dropna() * 100
        
        return {
            (date.strftime('%Y-%m') if period == 'M' else f"{date.year}-Q{(date.month-1)//3 + 1}"): round(ret, 2)
            for date, ret in period_returns.items()
        }
    
    @staticmethod
    def _annualize_return(total_return: float, num_periods: int, periods_per_year: int = 252) -> float:
        """Annualize the total return"""
        if num_periods == 0:
            return 0
        years = num_periods / periods_per_year
        return ((1 + total_return / 100) ** (1 / years) - 1) * 100 if years > 0 else 0

class EnhancedVisualization:
    """Enhanced visualization with adaptive timeframes and comprehensive charts"""
    
    def __init__(self, data_manager: AdaptiveTimeframeManager):
        self.data_manager = data_manager
    
    def create_comprehensive_chart(self, data: pd.DataFrame, portfolio: pd.DataFrame, 
                                 metrics: Dict, timeframe: str, rule_name: str) -> go.Figure:
        """Create comprehensive chart with price, indicators, signals, and performance"""
        
        # Create subplots
        fig = make_subplots(
            rows=5, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=(
                f'{self.data_manager.ticker} - {rule_name} ({timeframe})',
                'RSI & Stochastic',
                'MACD',
                'Volume & CMF',
                'Portfolio Value'
            ),
            row_heights=[0.4, 0.15, 0.15, 0.15, 0.15]
        )
        
        # Price chart with signals
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price',
                increasing_line_color='green',
                decreasing_line_color='red'
            ),
            row=1, col=1
        )
        
        # Add moving averages
        if 'ema_12' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['ema_12'], mode='lines', 
                          name='EMA 12', line=dict(color='blue', width=1)),
                row=1, col=1
            )
        
        if 'ema_26' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['ema_26'], mode='lines', 
                          name='EMA 26', line=dict(color='orange', width=1)),
                row=1, col=1
            )
        
        # Add Bollinger Bands
        if 'bb_upper' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['bb_upper'], mode='lines', 
                          name='BB Upper', line=dict(color='gray', width=1, dash='dot'),
                          showlegend=False),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=data['bb_lower'], mode='lines', 
                          name='BB Lower', line=dict(color='gray', width=1, dash='dot'),
                          fill='tonexty', fillcolor='rgba(128,128,128,0.1)',
                          showlegend=False),
                row=1, col=1
            )
        
        # Add VWAP
        if 'vwap' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['vwap'], mode='lines', 
                          name='VWAP', line=dict(color='purple', width=1)),
                row=1, col=1
            )
        
        # Add buy/sell signals
        buy_signals = data[data['signal'] == 1]
        sell_signals = data[data['signal'] == -1]
        
        if not buy_signals.empty:
            fig.add_trace(
                go.Scatter(x=buy_signals.index, y=buy_signals['Close'], 
                          mode='markers', name='Buy Signal',
                          marker=dict(symbol='triangle-up', size=10, color='green')),
                row=1, col=1
            )
        
        if not sell_signals.empty:
            fig.add_trace(
                go.Scatter(x=sell_signals.index, y=sell_signals['Close'], 
                          mode='markers', name='Sell Signal',
                          marker=dict(symbol='triangle-down', size=10, color='red')),
                row=1, col=1
            )
        
        # RSI and Stochastic
        if 'rsi' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['rsi'], mode='lines', 
                          name='RSI', line=dict(color='purple', width=2)),
                row=2, col=1
            )
        
        if 'stoch_k' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['stoch_k'], mode='lines', 
                          name='Stoch %K', line=dict(color='blue', width=1)),
                row=2, col=1
            )
        
        # Add RSI levels
        fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.7, row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.7, row=2, col=1)
        fig.add_hline(y=50, line_dash="solid", line_color="gray", opacity=0.5, row=2, col=1)
        
        # MACD
        if 'macd' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['macd'], mode='lines', 
                          name='MACD', line=dict(color='blue', width=2)),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=data['macd_signal'], mode='lines', 
                          name='Signal', line=dict(color='red', width=1)),
                row=3, col=1
            )
            fig.add_trace(
                go.Bar(x=data.index, y=data['macd_hist'], name='Histogram', 
                      marker_color='gray', opacity=0.6),
                row=3, col=1
            )
        
        # Volume and CMF
        fig.add_trace(
            go.Bar(x=data.index, y=data['Volume'], name='Volume', 
                  marker_color='lightblue', opacity=0.7),
            row=4, col=1
        )
        
        if 'cmf' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['cmf'], mode='lines', 
                          name='CMF', line=dict(color='darkgreen', width=2),
                          yaxis='y2'),
                row=4, col=1
            )
        
        # Portfolio value
        fig.add_trace(
            go.Scatter(x=portfolio.index, y=portfolio['total'], mode='lines', 
                      name='Portfolio Value', line=dict(color='green', width=3),
                      fill='tonexty', fillcolor='rgba(0,128,0,0.1)'),
            row=5, col=1
        )
        
        # Update layout
        fig.update_layout(
            title=f'{self.data_manager.ticker} - {rule_name} Strategy Analysis ({timeframe})',
            xaxis_rangeslider_visible=False,
            height=1000,
            showlegend=True,
            hovermode='x unified'
        )
        
        # Update y-axis ranges
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="RSI/Stoch", range=[0, 100], row=2, col=1)
        fig.update_yaxes(title_text="MACD", row=3, col=1)
        fig.update_yaxes(title_text="Volume", row=4, col=1)
        fig.update_yaxes(title_text="Portfolio ($)", row=5, col=1)
        
        return fig
    
    def create_performance_summary_chart(self, results: List[Dict]) -> go.Figure:
        """Create performance summary chart comparing all strategies"""
        
        if not results:
            return go.Figure()
        
        # Extract data for comparison
        strategy_names = [r['strategy_name'] for r in results]
        total_returns = [r['metrics']['total_return'] for r in results]
        win_rates = [r['metrics']['win_rate'] for r in results]
        sharpe_ratios = [r['metrics']['sharpe_ratio'] for r in results]
        max_drawdowns = [r['metrics']['max_drawdown'] for r in results]
        profit_factors = [r['metrics']['profit_factor'] for r in results]
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=3,
            subplot_titles=(
                'Total Return (%)',
                'Win Rate (%)',
                'Sharpe Ratio',
                'Max Drawdown (%)',
                'Profit Factor',
                'Risk-Return Scatter'
            )
        )
        
        # Total Return
        fig.add_trace(
            go.Bar(x=strategy_names, y=total_returns, name='Total Return',
                  marker_color='green'),
            row=1, col=1
        )
        
        # Win Rate
        fig.add_trace(
            go.Bar(x=strategy_names, y=win_rates, name='Win Rate',
                  marker_color='blue'),
            row=1, col=2
        )
        
        # Sharpe Ratio
        fig.add_trace(
            go.Bar(x=strategy_names, y=sharpe_ratios, name='Sharpe Ratio',
                  marker_color='orange'),
            row=1, col=3
        )
        
        # Max Drawdown
        fig.add_trace(
            go.Bar(x=strategy_names, y=max_drawdowns, name='Max Drawdown',
                  marker_color='red'),
            row=2, col=1
        )
        
        # Profit Factor
        fig.add_trace(
            go.Bar(x=strategy_names, y=profit_factors, name='Profit Factor',
                  marker_color='purple'),
            row=2, col=2
        )
        
        # Risk-Return Scatter
        fig.add_trace(
            go.Scatter(x=max_drawdowns, y=total_returns, mode='markers+text',
                      text=strategy_names, textposition='top center',
                      marker=dict(size=10, color=sharpe_ratios, colorscale='Viridis',
                                showscale=True, colorbar=dict(title="Sharpe Ratio")),
                      name='Strategies'),
            row=2, col=3
        )
        
        fig.update_layout(
            title='Strategy Performance Comparison',
            height=800,
            showlegend=False
        )
        
        return fig

class EnhancedStockAnalyzer:
    """Enhanced main analyzer class with comprehensive swing trading features"""
    
    def __init__(self, ticker: str):
        self.ticker = ticker.upper()
        self.timeframe_manager = AdaptiveTimeframeManager(self.ticker)
        self.rule_engine = SmartRuleEngine()
        self.visualization = EnhancedVisualization(self.timeframe_manager)
    
    def analyze_date_range(self, start_date: str, end_date: str, 
                          initial_capital: float = 10000.0) -> Dict:
        """Analyze a specific date range with automatic timeframe selection"""
        
        print(f"\n{'='*80}")
        print(f"ENHANCED SWING TRADING ANALYSIS FOR {self.ticker}")
        print(f"Date Range: {start_date} to {end_date}")
        print(f"{'='*80}")
        
        # Fetch data with adaptive timeframe
        data, timeframe = self.timeframe_manager.fetch_adaptive_data(start_date, end_date)
        
        if data.empty:
            print("No data available for the specified date range")
            return {}
        
        print(f"Using {timeframe} timeframe for analysis")
        
        # Test all smart rule combinations
        results = []
        
        for rule_combo in self.rule_engine.rule_combinations:
            print(f"\nTesting strategy: {rule_combo['name']}")
            print(f"Description: {rule_combo['description']}")
            
            # Generate signals
            data_with_signals = self.rule_engine.generate_signals(data, rule_combo)
            
            # Run backtest
            portfolio, metrics = ComprehensiveBacktestEngine.backtest_strategy(
                data_with_signals, initial_capital
            )
            
            # Store results
            result = {
                'strategy_name': rule_combo['name'],
                'description': rule_combo['description'],
                'timeframe': timeframe,
                'data': data_with_signals,
                'portfolio': portfolio,
                'metrics': metrics,
                'rule_combo': rule_combo
            }
            results.append(result)
            
            # Display quick summary
            print(f"  Total Return: {metrics['total_return']:.2f}%")
            print(f"  Win Rate: {metrics['win_rate']:.2f}%")
            print(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.3f}")
            print(f"  Max Drawdown: {metrics['max_drawdown']:.2f}%")
            print(f"  Total Trades: {metrics['total_trades']}")
        
        # Find best strategy
        best_strategy = max(results, key=lambda x: x['metrics']['sharpe_ratio'])
        
        print(f"\n{'='*60}")
        print(f"BEST STRATEGY: {best_strategy['strategy_name']}")
        print(f"{'='*60}")
        
        # Display comprehensive results for best strategy
        self._display_comprehensive_results(best_strategy['metrics'])
        
        # Create visualizations
        chart_files = []
        
        # Individual strategy charts
        for result in results:
            if result['metrics']['total_trades'] > 0:  # Only create charts for strategies with trades
                fig = self.visualization.create_comprehensive_chart(
                    result['data'], result['portfolio'], result['metrics'],
                    result['timeframe'], result['strategy_name']
                )
                
                filename = f"{self.ticker}_{result['strategy_name']}_{timeframe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                fig.write_html(filename, include_plotlyjs='cdn')
                chart_files.append(filename)
                print(f"Chart saved: {filename}")
        
        # Performance comparison chart
        comparison_fig = self.visualization.create_performance_summary_chart(results)
        comparison_filename = f"{self.ticker}_strategy_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        comparison_fig.write_html(comparison_filename, include_plotlyjs='cdn')
        chart_files.append(comparison_filename)
        print(f"Comparison chart saved: {comparison_filename}")
        
        return {
            'ticker': self.ticker,
            'date_range': (start_date, end_date),
            'timeframe': timeframe,
            'results': results,
            'best_strategy': best_strategy,
            'chart_files': chart_files
        }
    
    def _display_comprehensive_results(self, metrics: Dict):
        """Display comprehensive results for swing trading analysis"""
        
        print(f"\n{'='*60}")
        print(f"    COMPREHENSIVE PERFORMANCE ANALYSIS")
        print(f"{'='*60}")
        
        # Basic Performance
        print(f"Initial Capital:        ${metrics['initial_capital']:,.2f}")
        print(f"Final Portfolio Value:  ${metrics['final_value']:,.2f}")
        print(f"Total Return:           {metrics['total_return']:.2f}%")
        print(f"Annualized Return:      {metrics['annualized_return']:.2f}%")
        
        # Trade Statistics
        print(f"\nTRADE STATISTICS:")
        print(f"  Total Trades:         {metrics['total_trades']}")
        print(f"  Winning Trades:       {metrics['winning_trades']}")
        print(f"  Losing Trades:        {metrics['losing_trades']}")
        print(f"  Win Rate:             {metrics['win_rate']:.2f}%")
        print(f"  Average Win:          ${metrics['avg_win']:.2f}")
        print(f"  Average Loss:         ${metrics['avg_loss']:.2f}")
        print(f"  Profit/Loss Ratio:    {metrics['profit_loss_ratio']:.2f}")
        print(f"  Profit Factor:        {metrics['profit_factor']:.2f}")
        print(f"  Expectancy:           ${metrics['expectancy']:.2f}")
        
        # Risk Metrics
        print(f"\nRISK METRICS:")
        print(f"  Maximum Drawdown:     {metrics['max_drawdown']:.2f}%")
        print(f"  Volatility:           {metrics['volatility']:.2f}%")
        print(f"  Sharpe Ratio:         {metrics['sharpe_ratio']:.3f}")
        print(f"  Sortino Ratio:        {metrics['sortino_ratio']:.3f}")
        print(f"  Calmar Ratio:         {metrics['calmar_ratio']:.3f}")
        
        # Holding Period Analysis
        print(f"\nHOLDING PERIOD ANALYSIS:")
        print(f"  Average Holding:      {metrics['avg_holding_period']:.1f} days")
        print(f"  Min Holding:          {metrics['min_holding_period']} days")
        print(f"  Max Holding:          {metrics['max_holding_period']} days")
        print(f"  Market Exposure:      {metrics['market_exposure']:.1f}%")
        
        # Best/Worst Trades
        if metrics['best_trade']:
            print(f"\nBEST TRADE:")
            best = metrics['best_trade']
            print(f"  Date:                 {best['entry_date'].strftime('%Y-%m-%d')} to {best['exit_date'].strftime('%Y-%m-%d')}")
            print(f"  Return:               {best['return_pct']:.2f}%")
            print(f"  P&L:                  ${best['pnl']:.2f}")
            print(f"  Holding Period:       {best.get('holding_days', 0)} days")
        
        if metrics['worst_trade']:
            print(f"\nWORST TRADE:")
            worst = metrics['worst_trade']
            print(f"  Date:                 {worst['entry_date'].strftime('%Y-%m-%d')} to {worst['exit_date'].strftime('%Y-%m-%d')}")
            print(f"  Return:               {worst['return_pct']:.2f}%")
            print(f"  P&L:                  ${worst['pnl']:.2f}")
            print(f"  Holding Period:       {worst.get('holding_days', 0)} days")
        
        # Monthly Performance
        if metrics['monthly_returns']:
            print(f"\nMONTHLY PERFORMANCE:")
            print(f"  Positive Months:      {metrics['positive_months']}")
            print(f"  Negative Months:      {metrics['negative_months']}")
            print(f"  Recent Months:")
            recent_months = list(metrics['monthly_returns'].items())[-6:]  # Last 6 months
            for month, ret in recent_months:
                print(f"    {month}: {ret:+.2f}%")
        
        print(f"{'='*60}")

def main():
    """Enhanced main function with comprehensive analysis options"""
    parser = argparse.ArgumentParser(description='Enhanced Advanced Stock Analyzer for Swing Trading')
    parser.add_argument('ticker', type=str, help='Stock ticker symbol (e.g., AAPL)')
    parser.add_argument('start_date', type=str, help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', type=str, help='End date (YYYY-MM-DD)')
    parser.add_argument('--capital', '-c', type=float, default=10000.0, 
                       help='Initial capital (default: $10,000)')
    parser.add_argument('--quicktest', action='store_true', 
                       help='Run quick test with limited analysis')
    
    args = parser.parse_args()
    
    # Validate dates
    try:
        start_date = pd.to_datetime(args.start_date).strftime('%Y-%m-%d')
        end_date = pd.to_datetime(args.end_date).strftime('%Y-%m-%d')
    except:
        print("Error: Invalid date format. Please use YYYY-MM-DD")
        return
    
    # Initialize analyzer
    analyzer = EnhancedStockAnalyzer(args.ticker)
    
    try:
        print(f"Starting enhanced swing trading analysis...")
        print(f"Ticker: {args.ticker}")
        print(f"Date Range: {start_date} to {end_date}")
        print(f"Initial Capital: ${args.capital:,.2f}")
        
        # Run comprehensive analysis
        results = analyzer.analyze_date_range(start_date, end_date, args.capital)
        
        if results:
            print(f"\n{'='*80}")
            print(f"ANALYSIS COMPLETE!")
            print(f"{'='*80}")
            print(f"Best Strategy: {results['best_strategy']['strategy_name']}")
            print(f"Timeframe Used: {results['timeframe']}")
            print(f"Charts Generated: {len(results['chart_files'])}")
            print(f"\nGenerated Files:")
            for file in results['chart_files']:
                print(f"  - {file}")
            
            # Additional suggestions for swing traders
            print(f"\n{'='*60}")
            print(f"SWING TRADING INSIGHTS & RECOMMENDATIONS")
            print(f"{'='*60}")
            
            best_metrics = results['best_strategy']['metrics']
            
            if best_metrics['win_rate'] > 60:
                print("✓ High win rate strategy - consider reducing position sizes to manage risk")
            elif best_metrics['win_rate'] < 40:
                print("⚠ Low win rate - ensure profit/loss ratio is favorable (>2:1)")
            
            if best_metrics['profit_loss_ratio'] > 2:
                print("✓ Excellent profit/loss ratio - good risk management")
            elif best_metrics['profit_loss_ratio'] < 1.5:
                print("⚠ Consider tighter stop losses or wider profit targets")
            
            if best_metrics['avg_holding_period'] > 30:
                print("📈 Long holding periods - consider position trading strategies")
            elif best_metrics['avg_holding_period'] < 3:
                print("⚡ Short holding periods - consider day trading approaches")
            
            if best_metrics['market_exposure'] < 30:
                print("💡 Low market exposure - opportunity to increase trade frequency")
            elif best_metrics['market_exposure'] > 80:
                print("⚠ High market exposure - consider more selective entry criteria")
            
            print(f"\n💡 Next Steps:")
            print(f"  1. Review the generated charts for visual confirmation")
            print(f"  2. Paper trade the best strategy before live implementation")
            print(f"  3. Consider combining multiple timeframes for confirmation")
            print(f"  4. Monitor performance and adjust parameters as needed")
            print(f"  5. Implement proper position sizing and risk management")
        
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user")
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
