
#!/usr/bin/env python3
"""
Intraday Strategy Generator

This module generates and optimizes trading strategies specifically for intraday timeframes
with enhanced signal detection and risk management.

Author: AI Assistant
Date: September 2025
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import itertools
from concurrent.futures import ThreadPoolExecutor, as_completed
import warnings
from dataclasses import dataclass
from enum import Enum

warnings.filterwarnings('ignore')

class SignalType(Enum):
    BUY = 1
    SELL = -1
    HOLD = 0

@dataclass
class TradingRule:
    """Represents a single trading rule"""
    name: str
    condition: str
    signal_type: SignalType
    weight: float = 1.0
    timeframe_optimized: bool = True

@dataclass
class StrategyResult:
    """Results from strategy backtesting"""
    total_return: float
    win_rate: float
    profit_factor: float
    max_drawdown: float
    sharpe_ratio: float
    total_trades: int
    avg_trade_duration: float
    rules_used: List[str]
    signals: pd.Series
    trades: List[Dict]

class IntradayStrategyGenerator:
    """
    Advanced strategy generator optimized for intraday trading
    """
    
    def __init__(self, timeframe: str = '15m'):
        """
        Initialize the strategy generator
        
        Args:
            timeframe: Trading timeframe ('1m', '5m', '15m', '30m', '1h')
        """
        self.timeframe = timeframe
        self.timeframe_multiplier = self._get_timeframe_multiplier(timeframe)
        
        # Initialize rule sets
        self.entry_rules = self._create_entry_rules()
        self.exit_rules = self._create_exit_rules()
        self.filter_rules = self._create_filter_rules()
        
        # Strategy parameters
        self.min_trades = 10  # Minimum trades for valid strategy
        self.max_rules_per_strategy = 5
        self.commission = 0.001  # 0.1% commission per trade
        
    def _get_timeframe_multiplier(self, timeframe: str) -> float:
        """Get multiplier for timeframe-specific optimizations"""
        multipliers = {
            '1m': 0.25,
            '5m': 0.5,
            '15m': 1.0,
            '30m': 1.5,
            '1h': 2.0,
            '1d': 4.0
        }
        return multipliers.get(timeframe, 1.0)
    
    def _create_entry_rules(self) -> List[TradingRule]:
        """Create entry rules optimized for intraday trading"""
        rules = []
        
        # RSI-based entries
        rules.extend([
            TradingRule("RSI_Oversold", "RSI < 30", SignalType.BUY, 1.0),
            TradingRule("RSI_Overbought", "RSI > 70", SignalType.SELL, 1.0),
            TradingRule("RSI_Bullish_Divergence", "(RSI > RSI.shift(1)) & (Close < Close.shift(1)) & (RSI < 40)", SignalType.BUY, 1.2),
            TradingRule("RSI_Bearish_Divergence", "(RSI < RSI.shift(1)) & (Close > Close.shift(1)) & (RSI > 60)", SignalType.SELL, 1.2),
            TradingRule("RSI_Momentum_Buy", "(RSI > 50) & (RSI > RSI.shift(1)) & (RSI.shift(1) > RSI.shift(2))", SignalType.BUY, 0.8),
            TradingRule("RSI_Momentum_Sell", "(RSI < 50) & (RSI < RSI.shift(1)) & (RSI.shift(1) < RSI.shift(2))", SignalType.SELL, 0.8),
        ])
        
        # MACD-based entries
        rules.extend([
            TradingRule("MACD_Bullish_Cross", "(MACD > MACD_Signal) & (MACD.shift(1) <= MACD_Signal.shift(1))", SignalType.BUY, 1.1),
            TradingRule("MACD_Bearish_Cross", "(MACD < MACD_Signal) & (MACD.shift(1) >= MACD_Signal.shift(1))", SignalType.SELL, 1.1),
            TradingRule("MACD_Zero_Cross_Up", "(MACD > 0) & (MACD.shift(1) <= 0)", SignalType.BUY, 1.0),
            TradingRule("MACD_Zero_Cross_Down", "(MACD < 0) & (MACD.shift(1) >= 0)", SignalType.SELL, 1.0),
            TradingRule("MACD_Histogram_Increasing", "(MACD_Histogram > MACD_Histogram.shift(1)) & (MACD_Histogram.shift(1) > MACD_Histogram.shift(2))", SignalType.BUY, 0.9),
            TradingRule("MACD_Histogram_Decreasing", "(MACD_Histogram < MACD_Histogram.shift(1)) & (MACD_Histogram.shift(1) < MACD_Histogram.shift(2))", SignalType.SELL, 0.9),
        ])
        
        # Bollinger Bands entries
        rules.extend([
            TradingRule("BB_Bounce_Buy", "(Close < BB_Lower) & (Close > Close.shift(1))", SignalType.BUY, 1.0),
            TradingRule("BB_Bounce_Sell", "(Close > BB_Upper) & (Close < Close.shift(1))", SignalType.SELL, 1.0),
            TradingRule("BB_Squeeze_Breakout_Up", "(BB_Width < BB_Width.shift(5).rolling(10).mean()) & (Close > BB_Upper)", SignalType.BUY, 1.3),
            TradingRule("BB_Squeeze_Breakout_Down", "(BB_Width < BB_Width.shift(5).rolling(10).mean()) & (Close < BB_Lower)", SignalType.SELL, 1.3),
            TradingRule("BB_Middle_Cross_Up", "(Close > BB_Middle) & (Close.shift(1) <= BB_Middle.shift(1))", SignalType.BUY, 0.7),
            TradingRule("BB_Middle_Cross_Down", "(Close < BB_Middle) & (Close.shift(1) >= BB_Middle.shift(1))", SignalType.SELL, 0.7),
        ])
        
        # Moving Average entries
        rules.extend([
            TradingRule("SMA_Cross_Up", "(Close > SMA_20) & (Close.shift(1) <= SMA_20.shift(1))", SignalType.BUY, 0.9),
            TradingRule("SMA_Cross_Down", "(Close < SMA_20) & (Close.shift(1) >= SMA_20.shift(1))", SignalType.SELL, 0.9),
            TradingRule("EMA_Cross_Up", "(EMA_12 > EMA_26) & (EMA_12.shift(1) <= EMA_26.shift(1))", SignalType.BUY, 1.0),
            TradingRule("EMA_Cross_Down", "(EMA_12 < EMA_26) & (EMA_12.shift(1) >= EMA_26.shift(1))", SignalType.SELL, 1.0),
            TradingRule("Price_Above_All_MA", "(Close > SMA_10) & (Close > SMA_20) & (Close > EMA_12)", SignalType.BUY, 1.1),
            TradingRule("Price_Below_All_MA", "(Close < SMA_10) & (Close < SMA_20) & (Close < EMA_12)", SignalType.SELL, 1.1),
        ])
        
        # Stochastic entries
        rules.extend([
            TradingRule("Stoch_Oversold", "(Stoch_K < 20) & (Stoch_D < 20) & (Stoch_K > Stoch_D)", SignalType.BUY, 0.9),
            TradingRule("Stoch_Overbought", "(Stoch_K > 80) & (Stoch_D > 80) & (Stoch_K < Stoch_D)", SignalType.SELL, 0.9),
            TradingRule("Stoch_Bullish_Cross", "(Stoch_K > Stoch_D) & (Stoch_K.shift(1) <= Stoch_D.shift(1)) & (Stoch_K < 80)", SignalType.BUY, 1.0),
            TradingRule("Stoch_Bearish_Cross", "(Stoch_K < Stoch_D) & (Stoch_K.shift(1) >= Stoch_D.shift(1)) & (Stoch_K > 20)", SignalType.SELL, 1.0),
        ])
        
        # VWAP entries
        rules.extend([
            TradingRule("VWAP_Cross_Up", "(Close > VWAP) & (Close.shift(1) <= VWAP.shift(1))", SignalType.BUY, 1.0),
            TradingRule("VWAP_Cross_Down", "(Close < VWAP) & (Close.shift(1) >= VWAP.shift(1))", SignalType.SELL, 1.0),
            TradingRule("VWAP_Distance_Buy", "(VWAP_Distance < -2) & (VWAP_Distance > VWAP_Distance.shift(1))", SignalType.BUY, 1.1),
            TradingRule("VWAP_Distance_Sell", "(VWAP_Distance > 2) & (VWAP_Distance < VWAP_Distance.shift(1))", SignalType.SELL, 1.1),
        ])
        
        # Volume-based entries
        rules.extend([
            TradingRule("Volume_Breakout_Up", "(Volume > Volume_SMA * 1.5) & (Close > Close.shift(1))", SignalType.BUY, 1.2),
            TradingRule("Volume_Breakout_Down", "(Volume > Volume_SMA * 1.5) & (Close < Close.shift(1))", SignalType.SELL, 1.2),
            TradingRule("CMF_Bullish", "(CMF > 0.1) & (CMF > CMF.shift(1))", SignalType.BUY, 0.8),
            TradingRule("CMF_Bearish", "(CMF < -0.1) & (CMF < CMF.shift(1))", SignalType.SELL, 0.8),
        ])
        
        # ADX trend entries
        rules.extend([
            TradingRule("ADX_Strong_Uptrend", "(ADX > 25) & (Plus_DI > Minus_DI) & (Plus_DI > Plus_DI.shift(1))", SignalType.BUY, 1.2),
            TradingRule("ADX_Strong_Downtrend", "(ADX > 25) & (Minus_DI > Plus_DI) & (Minus_DI > Minus_DI.shift(1))", SignalType.SELL, 1.2),
        ])
        
        # Price action entries
        rules.extend([
            TradingRule("Bullish_Engulfing", "(Close > Open) & (Close.shift(1) < Open.shift(1)) & (Close > Open.shift(1)) & (Open < Close.shift(1))", SignalType.BUY, 1.1),
            TradingRule("Bearish_Engulfing", "(Close < Open) & (Close.shift(1) > Open.shift(1)) & (Close < Open.shift(1)) & (Open > Close.shift(1))", SignalType.SELL, 1.1),
            TradingRule("Hammer_Pattern", "((High - Low) > 3 * abs(Close - Open)) & ((Close - Low) / (High - Low) > 0.6) & (Close > Open)", SignalType.BUY, 1.0),
            TradingRule("Shooting_Star", "((High - Low) > 3 * abs(Close - Open)) & ((High - Close) / (High - Low) > 0.6) & (Close < Open)", SignalType.SELL, 1.0),
        ])
        
        return rules
    
    def _create_exit_rules(self) -> List[TradingRule]:
        """Create exit rules for position management"""
        rules = []
        
        # Profit taking rules
        rules.extend([
            TradingRule("Take_Profit_2pct", "position_return > 0.02", SignalType.SELL, 1.0),
            TradingRule("Take_Profit_1pct", "position_return > 0.01", SignalType.SELL, 0.8),
            TradingRule("Take_Profit_ATR", "position_return > (ATR / Close) * 2", SignalType.SELL, 1.1),
        ])
        
        # Stop loss rules
        rules.extend([
            TradingRule("Stop_Loss_2pct", "position_return < -0.02", SignalType.SELL, 1.0),
            TradingRule("Stop_Loss_1pct", "position_return < -0.01", SignalType.SELL, 0.9),
            TradingRule("Stop_Loss_ATR", "position_return < -(ATR / Close) * 1.5", SignalType.SELL, 1.1),
        ])
        
        # Time-based exits
        rules.extend([
            TradingRule("Time_Exit_4h", "position_duration > 16", SignalType.SELL, 0.7),  # 16 periods for 15m = 4 hours
            TradingRule("Time_Exit_2h", "position_duration > 8", SignalType.SELL, 0.6),   # 8 periods for 15m = 2 hours
            TradingRule("Time_Exit_1h", "position_duration > 4", SignalType.SELL, 0.5),   # 4 periods for 15m = 1 hour
        ])
        
        # Technical exit rules
        rules.extend([
            TradingRule("RSI_Exit_Overbought", "(position_type == 1) & (RSI > 75)", SignalType.SELL, 0.9),
            TradingRule("RSI_Exit_Oversold", "(position_type == -1) & (RSI < 25)", SignalType.SELL, 0.9),
            TradingRule("MACD_Exit_Cross", "(position_type == 1) & (MACD < MACD_Signal) & (MACD.shift(1) >= MACD_Signal.shift(1))", SignalType.SELL, 1.0),
            TradingRule("BB_Exit_Opposite", "(position_type == 1) & (Close > BB_Upper)", SignalType.SELL, 0.8),
        ])
        
        return rules
    
    def _create_filter_rules(self) -> List[TradingRule]:
        """Create filter rules to improve signal quality"""
        rules = []
        
        # Trend filters
        rules.extend([
            TradingRule("Trend_Filter_Up", "(SMA_20 > SMA_20.shift(5)) & (EMA_12 > EMA_26)", SignalType.BUY, 1.0),
            TradingRule("Trend_Filter_Down", "(SMA_20 < SMA_20.shift(5)) & (EMA_12 < EMA_26)", SignalType.SELL, 1.0),
            TradingRule("ADX_Trend_Filter", "ADX > 20", SignalType.BUY, 0.8),  # Only trade in trending markets
        ])
        
        # Volatility filters
        rules.extend([
            TradingRule("Volatility_Filter_High", "ATR_Percent > ATR_Percent.rolling(20).mean() * 1.2", SignalType.BUY, 0.9),
            TradingRule("Volatility_Filter_Low", "ATR_Percent < ATR_Percent.rolling(20).mean() * 0.8", SignalType.SELL, 0.7),
        ])
        
        # Volume filters
        rules.extend([
            TradingRule("Volume_Filter", "Volume > Volume_SMA * 1.1", SignalType.BUY, 0.8),
            TradingRule("CMF_Filter_Bullish", "CMF > 0", SignalType.BUY, 0.7),
            TradingRule("CMF_Filter_Bearish", "CMF < 0", SignalType.SELL, 0.7),
        ])
        
        # Time-of-day filters (for intraday)
        rules.extend([
            TradingRule("Market_Open_Filter", "hour >= 9.5 & hour <= 16", SignalType.BUY, 0.9),  # Market hours
            TradingRule("Avoid_Lunch_Hour", "~(hour >= 12 & hour <= 13)", SignalType.BUY, 0.8),  # Avoid lunch hour
        ])
        
        return rules
    
    def _evaluate_rule_condition(self, data: pd.DataFrame, condition: str) -> pd.Series:
        """
        Safely evaluate a rule condition against the data
        
        Args:
            data: DataFrame with technical indicators
            condition: String condition to evaluate
            
        Returns:
            Boolean Series indicating where condition is True
        """
        try:
            # Create a safe evaluation environment
            eval_env = {}
            
            # Add all columns to evaluation environment
            for col in data.columns:
                eval_env[col] = data[col]
            
            # Add common functions
            eval_env.update({
                'abs': np.abs,
                'max': np.maximum,
                'min': np.minimum,
                'rolling': lambda x, window: x.rolling(window),
                'shift': lambda x, periods: x.shift(periods),
                'hour': data.index.hour if hasattr(data.index, 'hour') else pd.Series(12, index=data.index),
            })
            
            # Add position tracking variables if they exist
            if 'position_return' in data.columns:
                eval_env['position_return'] = data['position_return']
            if 'position_duration' in data.columns:
                eval_env['position_duration'] = data['position_duration']
            if 'position_type' in data.columns:
                eval_env['position_type'] = data['position_type']
            
            # Evaluate the condition
            result = eval(condition, {"__builtins__": {}}, eval_env)
            
            # Ensure result is a boolean Series
            if isinstance(result, pd.Series):
                return result.fillna(False).astype(bool)
            else:
                return pd.Series(result, index=data.index).fillna(False).astype(bool)
                
        except Exception as e:
            print(f"Error evaluating condition '{condition}': {e}")
            return pd.Series(False, index=data.index)
    
    def _generate_signals(self, data: pd.DataFrame, rules: List[TradingRule]) -> pd.Series:
        """
        Generate trading signals from a combination of rules
        
        Args:
            data: DataFrame with technical indicators
            rules: List of trading rules to apply
            
        Returns:
            Series with trading signals (-1, 0, 1)
        """
        signals = pd.Series(0, index=data.index, dtype=float)
        
        for rule in rules:
            try:
                condition_result = self._evaluate_rule_condition(data, rule.condition)
                
                # Apply rule weight and signal type
                rule_signals = condition_result.astype(float) * rule.signal_type.value * rule.weight
                
                # Combine with existing signals
                signals += rule_signals
                
            except Exception as e:
                print(f"Error applying rule '{rule.name}': {e}")
                continue
        
        # Normalize signals to -1, 0, 1
        signals = np.clip(signals, -3, 3)  # Limit signal strength
        signals = np.where(signals > 0.5, 1, np.where(signals < -0.5, -1, 0))
        
        return pd.Series(signals, index=data.index)
    
    def _backtest_strategy(self, data: pd.DataFrame, signals: pd.Series, rules_used: List[str]) -> StrategyResult:
        """
        Backtest a strategy and return performance metrics
        
        Args:
            data: DataFrame with price data
            signals: Series with trading signals
            rules_used: List of rule names used in strategy
            
        Returns:
            StrategyResult with performance metrics
        """
        if signals.sum() == 0:  # No signals generated
            return StrategyResult(
                total_return=0, win_rate=0, profit_factor=0, max_drawdown=0,
                sharpe_ratio=0, total_trades=0, avg_trade_duration=0,
                rules_used=rules_used, signals=signals, trades=[]
            )
        
        # Initialize tracking variables
        position = 0
        entry_price = 0
        entry_time = None
        trades = []
        equity_curve = [1.0]
        current_equity = 1.0
        
        # Track position for exit rules
        position_data = data.copy()
        position_data['position_return'] = 0.0
        position_data['position_duration'] = 0
        position_data['position_type'] = 0
        
        for i, (timestamp, signal) in enumerate(signals.items()):
            current_price = data.loc[timestamp, 'Close']
            
            # Update position tracking
            if position != 0 and entry_price > 0:
                position_data.loc[timestamp, 'position_return'] = (current_price - entry_price) / entry_price * position
                position_data.loc[timestamp, 'position_duration'] = i - entry_time if entry_time is not None else 0
                position_data.loc[timestamp, 'position_type'] = position
            
            # Handle signals
            if signal != 0 and position == 0:  # Entry signal
                position = signal
                entry_price = current_price
                entry_time = i
                
            elif signal != 0 and position != 0:  # Exit or reverse signal
                if (signal > 0 and position < 0) or (signal < 0 and position > 0) or signal == position:
                    # Close position
                    exit_price = current_price
                    trade_return = (exit_price - entry_price) / entry_price * position
                    
                    # Apply commission
                    trade_return -= self.commission * 2  # Entry and exit commission
                    
                    # Record trade
                    trades.append({
                        'entry_time': data.index[entry_time] if entry_time is not None else timestamp,
                        'exit_time': timestamp,
                        'entry_price': entry_price,
                        'exit_price': exit_price,
                        'position': position,
                        'return': trade_return,
                        'duration': i - entry_time if entry_time is not None else 1
                    })
                    
                    # Update equity
                    current_equity *= (1 + trade_return)
                    
                    # Reset position
                    position = 0
                    entry_price = 0
                    entry_time = None
            
            equity_curve.append(current_equity)
        
        # Close any remaining position
        if position != 0 and entry_price > 0:
            exit_price = data['Close'].iloc[-1]
            trade_return = (exit_price - entry_price) / entry_price * position - self.commission * 2
            
            trades.append({
                'entry_time': data.index[entry_time] if entry_time is not None else data.index[-1],
                'exit_time': data.index[-1],
                'entry_price': entry_price,
                'exit_price': exit_price,
                'position': position,
                'return': trade_return,
                'duration': len(data) - entry_time if entry_time is not None else 1
            })
            
            current_equity *= (1 + trade_return)
        
        # Calculate performance metrics
        if len(trades) == 0:
            return StrategyResult(
                total_return=0, win_rate=0, profit_factor=0, max_drawdown=0,
                sharpe_ratio=0, total_trades=0, avg_trade_duration=0,
                rules_used=rules_used, signals=signals, trades=[]
            )
        
        # Performance calculations
        total_return = current_equity - 1.0
        winning_trades = [t for t in trades if t['return'] > 0]
        losing_trades = [t for t in trades if t['return'] < 0]
        
        win_rate = len(winning_trades) / len(trades) if trades else 0
        
        gross_profit = sum(t['return'] for t in winning_trades) if winning_trades else 0
        gross_loss = abs(sum(t['return'] for t in losing_trades)) if losing_trades else 0.001
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
        
        # Calculate max drawdown
        equity_series = pd.Series(equity_curve)
        rolling_max = equity_series.expanding().max()
        drawdown = (equity_series - rolling_max) / rolling_max
        max_drawdown = abs(drawdown.min())
        
        # Calculate Sharpe ratio
        if len(trades) > 1:
            returns = [t['return'] for t in trades]
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) > 0 else 0
        else:
            sharpe_ratio = 0
        
        avg_trade_duration = np.mean([t['duration'] for t in trades]) if trades else 0
        
        return StrategyResult(
            total_return=total_return,
            win_rate=win_rate,
            profit_factor=profit_factor,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            total_trades=len(trades),
            avg_trade_duration=avg_trade_duration,
            rules_used=rules_used,
            signals=signals,
            trades=trades
        )
    
    def generate_strategies(self, data: pd.DataFrame, max_strategies: int = 50) -> List[StrategyResult]:
        """
        Generate and test multiple trading strategies
        
        Args:
            data: DataFrame with OHLCV data and technical indicators
            max_strategies: Maximum number of strategies to generate
            
        Returns:
            List of StrategyResult objects sorted by performance
        """
        if data.empty or len(data) < 50:
            print("Insufficient data for strategy generation")
            return []
        
        print(f"Generating strategies for {len(data)} data points...")
        
        strategies = []
        
        # Generate combinations of entry rules
        for num_rules in range(1, min(self.max_rules_per_strategy + 1, len(self.entry_rules) + 1)):
            rule_combinations = list(itertools.combinations(self.entry_rules, num_rules))
            
            # Limit combinations to prevent excessive computation
            if len(rule_combinations) > max_strategies // num_rules:
                rule_combinations = rule_combinations[:max_strategies // num_rules]
            
            for rule_combo in rule_combinations:
                try:
                    # Generate signals
                    signals = self._generate_signals(data, list(rule_combo))
                    
                    # Skip if no signals or too few signals
                    if signals.sum() == 0 or abs(signals).sum() < self.min_trades:
                        continue
                    
                    # Backtest strategy
                    rules_used = [rule.name for rule in rule_combo]
                    result = self._backtest_strategy(data, signals, rules_used)
                    
                    # Filter out poor strategies
                    if (result.total_trades >= self.min_trades and 
                        result.win_rate > 0.3 and 
                        result.profit_factor > 1.0):
                        strategies.append(result)
                    
                    if len(strategies) >= max_strategies:
                        break
                        
                except Exception as e:
                    print(f"Error testing strategy combination: {e}")
                    continue
            
            if len(strategies) >= max_strategies:
                break
        
        # Sort strategies by a composite score
        def strategy_score(strategy: StrategyResult) -> float:
            """Calculate composite strategy score"""
            return (
                strategy.total_return * 0.3 +
                strategy.win_rate * 0.2 +
                strategy.profit_factor * 0.2 +
                (1 - strategy.max_drawdown) * 0.15 +
                strategy.sharpe_ratio * 0.15
            )
        
        strategies.sort(key=strategy_score, reverse=True)
        
        print(f"Generated {len(strategies)} viable strategies")
        return strategies[:max_strategies]
    
    def optimize_strategy(self, data: pd.DataFrame, base_rules: List[str], 
                         optimization_metric: str = 'total_return') -> StrategyResult:
        """
        Optimize a strategy by testing different parameter combinations
        
        Args:
            data: DataFrame with OHLCV data and technical indicators
            base_rules: List of rule names to optimize
            optimization_metric: Metric to optimize ('total_return', 'sharpe_ratio', 'profit_factor')
            
        Returns:
            Optimized StrategyResult
        """
        # Find rules by name
        rules_to_optimize = []
        for rule_name in base_rules:
            for rule in self.entry_rules:
                if rule.name == rule_name:
                    rules_to_optimize.append(rule)
                    break
        
        if not rules_to_optimize:
            print("No matching rules found for optimization")
            return None
        
        best_strategy = None
        best_score = -np.inf
        
        # Test different weight combinations
        weight_options = [0.5, 0.8, 1.0, 1.2, 1.5]
        
        for weights in itertools.product(weight_options, repeat=len(rules_to_optimize)):
            # Create modified rules with new weights
            modified_rules = []
            for rule, weight in zip(rules_to_optimize, weights):
                modified_rule = TradingRule(rule.name, rule.condition, rule.signal_type, weight)
                modified_rules.append(modified_rule)
            
            try:
                # Test strategy
                signals = self._generate_signals(data, modified_rules)
                result = self._backtest_strategy(data, signals, base_rules)
                
                # Evaluate based on optimization metric
                if optimization_metric == 'total_return':
                    score = result.total_return
                elif optimization_metric == 'sharpe_ratio':
                    score = result.sharpe_ratio
                elif optimization_metric == 'profit_factor':
                    score = result.profit_factor
                else:
                    score = result.total_return
                
                if score > best_score and result.total_trades >= self.min_trades:
                    best_score = score
                    best_strategy = result
                    
            except Exception as e:
                print(f"Error in optimization: {e}")
                continue
        
        return best_strategy
    
    def get_strategy_summary(self, strategy: StrategyResult) -> str:
        """
        Generate a human-readable summary of a strategy
        
        Args:
            strategy: StrategyResult to summarize
            
        Returns:
            String summary of the strategy
        """
        summary = f"""
Strategy Performance Summary:
============================
Rules Used: {', '.join(strategy.rules_used)}
Total Return: {strategy.total_return:.2%}
Win Rate: {strategy.win_rate:.2%}
Profit Factor: {strategy.profit_factor:.2f}
Max Drawdown: {strategy.max_drawdown:.2%}
Sharpe Ratio: {strategy.sharpe_ratio:.2f}
Total Trades: {strategy.total_trades}
Avg Trade Duration: {strategy.avg_trade_duration:.1f} periods

Trade Analysis:
- Winning Trades: {len([t for t in strategy.trades if t['return'] > 0])}
- Losing Trades: {len([t for t in strategy.trades if t['return'] < 0])}
- Best Trade: {max([t['return'] for t in strategy.trades], default=0):.2%}
- Worst Trade: {min([t['return'] for t in strategy.trades], default=0):.2%}
- Avg Win: {np.mean([t['return'] for t in strategy.trades if t['return'] > 0]):.2%}
- Avg Loss: {np.mean([t['return'] for t in strategy.trades if t['return'] < 0]):.2%}
"""
        return summary


if __name__ == "__main__":
    # Test the strategy generator
    import sys
    sys.path.append('/home/ubuntu')
    from enhanced_technical_indicators_intraday import IntradayTechnicalIndicators
    import yfinance as yf
    
    # Fetch sample data
    print("Fetching sample data...")
    data = yf.download('AAPL', period='30d', interval='15m', progress=False)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [col[0] for col in data.columns]
    
    # Add technical indicators
    print("Adding technical indicators...")
    data = IntradayTechnicalIndicators.add_all_indicators(data, '15m')
    
    # Generate strategies
    print("Generating strategies...")
    generator = IntradayStrategyGenerator('15m')
    strategies = generator.generate_strategies(data, max_strategies=10)
    
    # Display results
    print(f"\nGenerated {len(strategies)} strategies")
    if strategies:
        best_strategy = strategies[0]
        print(generator.get_strategy_summary(best_strategy))
