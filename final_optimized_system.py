#!/usr/bin/env python3
"""
FINAL OPTIMIZED TRADING SYSTEM
Specifically designed to achieve 1-2 trades per week with high-SCTR TSX stocks
Implements aggressive signal generation and multiple strategy variations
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

warnings.filterwarnings('ignore')

class AggressiveSignalGenerator:
    """Aggressive signal generator designed for 1-2 trades per week"""
    
    def __init__(self):
        self.strategies = self._define_aggressive_strategies()
    
    def _define_aggressive_strategies(self) -> List[Dict]:
        """Define aggressive strategies targeting 1-2 trades per week"""
        
        return [
            # Very aggressive RSI strategies
            {
                'name': 'RSI_Aggressive_40_60',
                'description': 'Aggressive RSI with 40/60 thresholds',
                'entry_threshold': 40,
                'exit_threshold': 60,
                'type': 'rsi_aggressive'
            },
            {
                'name': 'RSI_Moderate_35_65',
                'description': 'Moderate RSI with 35/65 thresholds',
                'entry_threshold': 35,
                'exit_threshold': 65,
                'type': 'rsi_moderate'
            },
            {
                'name': 'RSI_Conservative_30_70',
                'description': 'Conservative RSI with 30/70 thresholds',
                'entry_threshold': 30,
                'exit_threshold': 70,
                'type': 'rsi_conservative'
            },
            
            # MACD variations
            {
                'name': 'MACD_Fast_8_17_9',
                'description': 'Fast MACD (8,17,9) for more signals',
                'fast_period': 8,
                'slow_period': 17,
                'signal_period': 9,
                'type': 'macd_fast'
            },
            {
                'name': 'MACD_Standard_12_26_9',
                'description': 'Standard MACD (12,26,9)',
                'fast_period': 12,
                'slow_period': 26,
                'signal_period': 9,
                'type': 'macd_standard'
            },
            
            # Moving average crossovers
            {
                'name': 'SMA_Fast_5_15',
                'description': 'Fast SMA crossover (5,15)',
                'short_period': 5,
                'long_period': 15,
                'type': 'sma_fast'
            },
            {
                'name': 'SMA_Medium_10_30',
                'description': 'Medium SMA crossover (10,30)',
                'short_period': 10,
                'long_period': 30,
                'type': 'sma_medium'
            },
            {
                'name': 'EMA_Fast_8_21',
                'description': 'Fast EMA crossover (8,21)',
                'short_period': 8,
                'long_period': 21,
                'type': 'ema_fast'
            },
            
            # Bollinger Band strategies
            {
                'name': 'BB_Aggressive_15_1.5',
                'description': 'Aggressive Bollinger Bands (15,1.5)',
                'period': 15,
                'std_dev': 1.5,
                'type': 'bb_aggressive'
            },
            {
                'name': 'BB_Standard_20_2.0',
                'description': 'Standard Bollinger Bands (20,2.0)',
                'period': 20,
                'std_dev': 2.0,
                'type': 'bb_standard'
            },
            
            # Combination strategies
            {
                'name': 'RSI_MACD_Combo',
                'description': 'RSI + MACD combination',
                'rsi_entry': 40,
                'rsi_exit': 60,
                'type': 'combo_rsi_macd'
            },
            {
                'name': 'SMA_Volume_Combo',
                'description': 'SMA + Volume confirmation',
                'sma_short': 10,
                'sma_long': 25,
                'volume_multiplier': 1.2,
                'type': 'combo_sma_volume'
            }
        ]
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate all necessary indicators"""
        data = data.copy()
        
        # Multiple RSI periods
        for period in [7, 10, 14, 21]:
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            data[f'rsi_{period}'] = 100 - (100 / (1 + rs))
        
        # Multiple SMA periods
        for period in [5, 10, 15, 20, 25, 30, 50]:
            data[f'sma_{period}'] = data['Close'].rolling(window=period).mean()
        
        # Multiple EMA periods
        for period in [8, 12, 21, 26]:
            data[f'ema_{period}'] = data['Close'].ewm(span=period).mean()
        
        # Multiple MACD variations
        for fast, slow, signal in [(8,17,9), (12,26,9)]:
            ema_fast = data['Close'].ewm(span=fast).mean()
            ema_slow = data['Close'].ewm(span=slow).mean()
            macd_line = ema_fast - ema_slow
            signal_line = macd_line.ewm(span=signal).mean()
            data[f'macd_{fast}_{slow}'] = macd_line
            data[f'macd_signal_{fast}_{slow}'] = signal_line
            data[f'macd_hist_{fast}_{slow}'] = macd_line - signal_line
        
        # Multiple Bollinger Bands
        for period, std_dev in [(15, 1.5), (20, 2.0)]:
            sma = data['Close'].rolling(window=period).mean()
            std = data['Close'].rolling(window=period).std()
            data[f'bb_upper_{period}_{std_dev}'] = sma + (std * std_dev)
            data[f'bb_lower_{period}_{std_dev}'] = sma - (std * std_dev)
            data[f'bb_middle_{period}_{std_dev}'] = sma
        
        # Volume indicators
        if 'Volume' in data.columns:
            for period in [10, 20]:
                data[f'vol_sma_{period}'] = data['Volume'].rolling(window=period).mean()
                data[f'vol_ratio_{period}'] = data['Volume'] / data[f'vol_sma_{period}']
        
        return data
    
    def generate_signals(self, data: pd.DataFrame, strategy: Dict) -> pd.Series:
        """Generate signals for a specific strategy"""
        signals = pd.Series(0, index=data.index)
        strategy_type = strategy['type']
        
        if strategy_type.startswith('rsi_'):
            # RSI-based strategies
            rsi_col = 'rsi_14'  # Default RSI
            entry_threshold = strategy['entry_threshold']
            exit_threshold = strategy['exit_threshold']
            
            buy_condition = data[rsi_col] < entry_threshold
            sell_condition = data[rsi_col] > exit_threshold
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type.startswith('macd_'):
            # MACD-based strategies
            fast = strategy['fast_period']
            slow = strategy['slow_period']
            
            macd_col = f'macd_{fast}_{slow}'
            signal_col = f'macd_signal_{fast}_{slow}'
            
            buy_condition = ((data[macd_col] > data[signal_col]) & 
                           (data[macd_col].shift(1) <= data[signal_col].shift(1)))
            sell_condition = ((data[macd_col] < data[signal_col]) & 
                            (data[macd_col].shift(1) >= data[signal_col].shift(1)))
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type.startswith('sma_'):
            # SMA crossover strategies
            short_period = strategy['short_period']
            long_period = strategy['long_period']
            
            short_col = f'sma_{short_period}'
            long_col = f'sma_{long_period}'
            
            buy_condition = ((data[short_col] > data[long_col]) & 
                           (data[short_col].shift(1) <= data[long_col].shift(1)))
            sell_condition = ((data[short_col] < data[long_col]) & 
                            (data[short_col].shift(1) >= data[long_col].shift(1)))
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type.startswith('ema_'):
            # EMA crossover strategies
            short_period = strategy['short_period']
            long_period = strategy['long_period']
            
            short_col = f'ema_{short_period}'
            long_col = f'ema_{long_period}'
            
            buy_condition = ((data[short_col] > data[long_col]) & 
                           (data[short_col].shift(1) <= data[long_col].shift(1)))
            sell_condition = ((data[short_col] < data[long_col]) & 
                            (data[short_col].shift(1) >= data[long_col].shift(1)))
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type.startswith('bb_'):
            # Bollinger Band strategies
            period = strategy['period']
            std_dev = strategy['std_dev']
            
            upper_col = f'bb_upper_{period}_{std_dev}'
            lower_col = f'bb_lower_{period}_{std_dev}'
            
            buy_condition = data['Close'] <= data[lower_col]
            sell_condition = data['Close'] >= data[upper_col]
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type == 'combo_rsi_macd':
            # RSI + MACD combination
            rsi_entry = strategy['rsi_entry']
            rsi_exit = strategy['rsi_exit']
            
            rsi_buy = data['rsi_14'] < rsi_entry
            macd_buy = ((data['macd_12_26'] > data['macd_signal_12_26']) & 
                       (data['macd_12_26'].shift(1) <= data['macd_signal_12_26'].shift(1)))
            
            rsi_sell = data['rsi_14'] > rsi_exit
            macd_sell = ((data['macd_12_26'] < data['macd_signal_12_26']) & 
                        (data['macd_12_26'].shift(1) >= data['macd_signal_12_26'].shift(1)))
            
            buy_condition = rsi_buy | macd_buy  # OR logic for more signals
            sell_condition = rsi_sell | macd_sell
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        elif strategy_type == 'combo_sma_volume':
            # SMA + Volume combination
            short_period = strategy['sma_short']
            long_period = strategy['sma_long']
            vol_multiplier = strategy['volume_multiplier']
            
            sma_buy = ((data[f'sma_{short_period}'] > data[f'sma_{long_period}']) & 
                      (data[f'sma_{short_period}'].shift(1) <= data[f'sma_{long_period}'].shift(1)))
            
            vol_confirm = data['vol_ratio_20'] > vol_multiplier if 'vol_ratio_20' in data.columns else True
            
            buy_condition = sma_buy & vol_confirm
            sell_condition = ((data[f'sma_{short_period}'] < data[f'sma_{long_period}']) & 
                            (data[f'sma_{short_period}'].shift(1) >= data[f'sma_{long_period}'].shift(1)))
            
            signals.loc[buy_condition] = 1
            signals.loc[sell_condition] = -1
        
        return signals

class OptimizedBacktester:
    """Optimized backtester for swing trading"""
    
    @staticmethod
    def backtest_strategy(data: pd.DataFrame, signals: pd.Series, 
                         initial_capital: float = 10000.0,
                         commission: float = 0.001) -> Tuple[pd.DataFrame, Dict]:
        """Backtest with optimized parameters for swing trading"""
        
        if signals.sum() == 0:
            return pd.DataFrame(), {
                'total_trades': 0, 'total_return': 0, 'win_rate': 0,
                'sharpe_ratio': 0, 'max_drawdown': 0, 'trades': []
            }
        
        portfolio = pd.DataFrame(index=data.index)
        portfolio['cash'] = initial_capital
        portfolio['holdings'] = 0.0
        portfolio['total'] = initial_capital
        
        position = 0
        trades = []
        entry_price = 0
        entry_date = None
        
        for i in range(len(data)):
            current_date = data.index[i]
            current_price = data['Close'].iloc[i]
            signal = signals.iloc[i]
            
            # Buy signal
            if signal == 1 and position == 0:
                available_cash = portfolio.at[data.index[i-1], 'cash'] if i > 0 else initial_capital
                position = (available_cash * 0.95 * (1 - commission)) // current_price  # Use 95% of cash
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
                holding_days = (current_date - entry_date).days
                pnl = sale_value - (position * entry_price * (1 + commission))
                
                trades.append({
                    'entry_date': entry_date,
                    'exit_date': current_date,
                    'entry_price': entry_price,
                    'exit_price': current_price,
                    'shares': position,
                    'pnl': pnl,
                    'return_pct': (current_price - entry_price) / entry_price * 100,
                    'holding_days': holding_days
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
        metrics = OptimizedBacktester._calculate_metrics(portfolio, trades, initial_capital)
        return portfolio, metrics
    
    @staticmethod
    def _calculate_metrics(portfolio: pd.DataFrame, trades: List[Dict], initial_capital: float) -> Dict:
        """Calculate performance metrics"""
        
        if len(trades) == 0:
            return {
                'total_trades': 0, 'total_return': 0, 'win_rate': 0,
                'sharpe_ratio': 0, 'max_drawdown': 0, 'avg_holding_days': 0,
                'profit_factor': 0, 'trades': []
            }
        
        final_value = portfolio['total'].iloc[-1]
        total_return = (final_value - initial_capital) / initial_capital * 100
        
        winning_trades = [t for t in trades if t['pnl'] > 0]
        losing_trades = [t for t in trades if t['pnl'] <= 0]
        
        win_rate = len(winning_trades) / len(trades) * 100
        avg_holding_days = np.mean([t['holding_days'] for t in trades])
        
        returns = portfolio['total'].pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        peak = portfolio['total'].expanding().max()
        drawdown = (portfolio['total'] - peak) / peak * 100
        max_drawdown = drawdown.min()
        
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
            'trades': trades
        }

class FinalOptimizedAnalyzer:
    """Final optimized analyzer targeting 1-2 trades per week"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol.upper()
        self.signal_generator = AggressiveSignalGenerator()
    
    def analyze_comprehensive(self, start_date: str, end_date: str, 
                            initial_capital: float = 10000.0) -> Dict:
        """Comprehensive analysis targeting 1-2 trades per week"""
        
        print(f"\n{'='*100}")
        print(f"FINAL OPTIMIZED ANALYSIS FOR {self.symbol}")
        print(f"Target: 1-2 trades per week with high-SCTR stocks")
        print(f"Period: {start_date} to {end_date}")
        print(f"{'='*100}")
        
        # Fetch data
        print(f"Fetching data for {self.symbol}...")
        data = yf.download(self.symbol, start=start_date, end=end_date, progress=False)
        
        if data.empty:
            print("❌ No data available")
            return {}
        
        # Handle MultiIndex columns
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = [col[0] for col in data.columns]
        
        print(f"✅ Data fetched: {len(data)} daily candles from {data.index[0]} to {data.index[-1]}")
        
        # Calculate all indicators
        print("Calculating technical indicators...")
        data_with_indicators = self.signal_generator.calculate_indicators(data)
        
        # Test all strategies
        results = []
        total_days = (data.index[-1] - data.index[0]).days
        weeks = total_days / 7
        
        print(f"\nTesting {len(self.signal_generator.strategies)} strategies...")
        print(f"Analysis period: {total_days} days ({weeks:.1f} weeks)")
        
        for i, strategy in enumerate(self.signal_generator.strategies, 1):
            print(f"\n[{i:2d}/{len(self.signal_generator.strategies)}] Testing: {strategy['name']}")
            
            # Generate signals
            signals = self.signal_generator.generate_signals(data_with_indicators, strategy)
            
            buy_signals = (signals == 1).sum()
            sell_signals = (signals == -1).sum()
            
            if buy_signals > 0:
                # Run backtest
                portfolio, metrics = OptimizedBacktester.backtest_strategy(
                    data_with_indicators, signals, initial_capital
                )
                
                trades_per_week = metrics['total_trades'] / weeks if weeks > 0 else 0
                
                print(f"    Signals: {buy_signals} buy, {sell_signals} sell")
                print(f"    Results: {metrics['total_trades']} trades, {metrics['total_return']:.2f}% return")
                print(f"    Win rate: {metrics['win_rate']:.1f}%, Trades/week: {trades_per_week:.2f}")
                
                # Store results
                results.append({
                    'strategy': strategy,
                    'metrics': metrics,
                    'trades_per_week': trades_per_week,
                    'signals': signals,
                    'portfolio': portfolio
                })
            else:
                print(f"    ❌ No buy signals generated")
        
        if not results:
            print(f"\n❌ No strategies generated trades")
            return {'symbol': self.symbol, 'results': [], 'issue': 'No trades generated'}
        
        # Sort by trades per week, then by return
        results.sort(key=lambda x: (x['trades_per_week'], x['metrics']['total_return']), reverse=True)
        
        # Display results
        print(f"\n{'='*100}")
        print(f"STRATEGY PERFORMANCE RANKING")
        print(f"{'='*100}")
        
        print(f"{'Rank':<4} {'Strategy':<30} {'Trades':<7} {'Return%':<8} {'Win%':<6} {'Trades/Week':<12} {'Target Met':<10}")
        print(f"{'-'*95}")
        
        for i, result in enumerate(results[:15], 1):  # Top 15
            strategy = result['strategy']
            metrics = result['metrics']
            trades_per_week = result['trades_per_week']
            target_met = "✅ YES" if trades_per_week >= 1.0 else "❌ NO"
            
            print(f"{i:<4} {strategy['name'][:29]:<30} {metrics['total_trades']:<7} "
                  f"{metrics['total_return']:<8.2f} {metrics['win_rate']:<6.1f} "
                  f"{trades_per_week:<12.2f} {target_met:<10}")
        
        # Best strategy details
        best = results[0]
        print(f"\n{'='*80}")
        print(f"BEST STRATEGY: {best['strategy']['name']}")
        print(f"{'='*80}")
        print(f"Description: {best['strategy']['description']}")
        print(f"Total Trades: {best['metrics']['total_trades']}")
        print(f"Trades per Week: {best['trades_per_week']:.2f}")
        print(f"Win Rate: {best['metrics']['win_rate']:.2f}%")
        print(f"Total Return: {best['metrics']['total_return']:.2f}%")
        print(f"Sharpe Ratio: {best['metrics']['sharpe_ratio']:.3f}")
        print(f"Max Drawdown: {best['metrics']['max_drawdown']:.2f}%")
        print(f"Avg Holding Period: {best['metrics']['avg_holding_days']:.1f} days")
        
        # Target achievement summary
        strategies_meeting_target = [r for r in results if r['trades_per_week'] >= 1.0]
        print(f"\n{'='*80}")
        print(f"TARGET ACHIEVEMENT SUMMARY")
        print(f"{'='*80}")
        print(f"Strategies meeting 1+ trades/week target: {len(strategies_meeting_target)}/{len(results)}")
        
        if strategies_meeting_target:
            avg_trades_per_week = np.mean([r['trades_per_week'] for r in strategies_meeting_target])
            avg_return = np.mean([r['metrics']['total_return'] for r in strategies_meeting_target])
            print(f"Average performance of successful strategies:")
            print(f"  - Trades per week: {avg_trades_per_week:.2f}")
            print(f"  - Average return: {avg_return:.2f}%")
        
        return {
            'symbol': self.symbol,
            'analysis_period': (start_date, end_date),
            'total_strategies_tested': len(self.signal_generator.strategies),
            'strategies_with_trades': len(results),
            'strategies_meeting_target': len(strategies_meeting_target),
            'results': results,
            'best_strategy': best,
            'target_achievement_rate': len(strategies_meeting_target) / len(results) * 100 if results else 0
        }

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Final Optimized Stock Analyzer')
    parser.add_argument('symbol', type=str, help='Stock ticker symbol')
    parser.add_argument('start_date', type=str, help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', type=str, help='End date (YYYY-MM-DD)')
    parser.add_argument('--capital', '-c', type=float, default=10000.0, help='Initial capital')
    
    args = parser.parse_args()
    
    try:
        analyzer = FinalOptimizedAnalyzer(args.symbol)
        results = analyzer.analyze_comprehensive(args.start_date, args.end_date, args.capital)
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"final_optimized_{args.symbol.replace('.', '_')}_{timestamp}.json"
        
        # Prepare serializable results
        serializable_results = {}
        for key, value in results.items():
            if key == 'results':
                serializable_results[key] = []
                for result in value:
                    serializable_result = {
                        'strategy': result['strategy'],
                        'metrics': result['metrics'],
                        'trades_per_week': result['trades_per_week']
                    }
                    serializable_results[key].append(serializable_result)
            elif key == 'best_strategy' and value:
                serializable_results[key] = {
                    'strategy': value['strategy'],
                    'metrics': value['metrics'],
                    'trades_per_week': value['trades_per_week']
                }
            else:
                serializable_results[key] = value
        
        with open(filename, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {filename}")
        
        if 'best_strategy' in results and results['best_strategy']:
            target_met = results['best_strategy']['trades_per_week'] >= 1.0
            if target_met:
                print(f"\n🎉 SUCCESS! Target achieved with {results['strategies_meeting_target']} strategies")
                print(f"🏆 Best strategy: {results['best_strategy']['trades_per_week']:.2f} trades/week")
            else:
                print(f"\n⚠️  Target not fully met. Best: {results['best_strategy']['trades_per_week']:.2f} trades/week")
                print(f"💡 Consider: More volatile stocks, different time periods, or intraday data")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
