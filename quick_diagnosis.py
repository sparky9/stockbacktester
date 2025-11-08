#!/usr/bin/env python3
"""
Quick diagnostic test to identify root cause of 0 trading results
"""

import sys
import pandas as pd
import yfinance as yf
import numpy as np
from datetime import datetime, timedelta
import json

def quick_data_test(symbol, start_date, end_date):
    """Quick test of data fetching and basic signal generation"""
    
    print(f"\n{'='*80}")
    print(f"QUICK DIAGNOSTIC TEST FOR {symbol}")
    print(f"Period: {start_date} to {end_date}")
    print(f"{'='*80}")
    
    # Test different timeframes
    timeframes = ['1d', '1h', '15m', '5m']
    results = {}
    
    for tf in timeframes:
        print(f"\n--- Testing {tf} timeframe ---")
        
        try:
            # Adjust date range for intraday data
            if tf in ['15m', '5m', '1m']:
                # Yahoo Finance limits intraday data to ~7 days
                test_end = datetime.now()
                test_start = test_end - timedelta(days=7)
                test_start_str = test_start.strftime('%Y-%m-%d')
                test_end_str = test_end.strftime('%Y-%m-%d')
                print(f"  Using adjusted dates for intraday: {test_start_str} to {test_end_str}")
            else:
                test_start_str = start_date
                test_end_str = end_date
            
            # Fetch data
            data = yf.download(symbol, start=test_start_str, end=test_end_str, 
                             interval=tf, progress=False)
            
            if data.empty:
                print(f"  ❌ No data available for {tf}")
                continue
            
            # Flatten MultiIndex columns if present
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = [col[0] for col in data.columns]
            
            print(f"  ✅ Data fetched: {len(data)} candles")
            print(f"  📅 Date range: {data.index[0]} to {data.index[-1]}")
            
            # Basic data quality checks
            missing_data = data.isnull().sum().sum()
            zero_volume = (data['Volume'] == 0).sum() if 'Volume' in data.columns else 0
            
            print(f"  📊 Missing data points: {missing_data}")
            print(f"  📈 Zero volume days: {zero_volume}")
            
            # Calculate basic indicators
            data['sma_20'] = data['Close'].rolling(window=20).mean()
            data['sma_50'] = data['Close'].rolling(window=50).mean()
            
            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            data['rsi'] = 100 - (100 / (1 + rs))
            
            # MACD
            ema_12 = data['Close'].ewm(span=12).mean()
            ema_26 = data['Close'].ewm(span=26).mean()
            data['macd'] = ema_12 - ema_26
            data['macd_signal'] = data['macd'].ewm(span=9).mean()
            
            # Count potential signals
            rsi_oversold = (data['rsi'] < 30).sum()
            rsi_overbought = (data['rsi'] > 70).sum()
            
            macd_bullish = ((data['macd'] > data['macd_signal']) & 
                           (data['macd'].shift(1) <= data['macd_signal'].shift(1))).sum()
            macd_bearish = ((data['macd'] < data['macd_signal']) & 
                           (data['macd'].shift(1) >= data['macd_signal'].shift(1))).sum()
            
            sma_bullish = ((data['sma_20'] > data['sma_50']) & 
                          (data['sma_20'].shift(1) <= data['sma_50'].shift(1))).sum()
            sma_bearish = ((data['sma_20'] < data['sma_50']) & 
                          (data['sma_20'].shift(1) >= data['sma_50'].shift(1))).sum()
            
            print(f"  🎯 RSI signals - Oversold: {rsi_oversold}, Overbought: {rsi_overbought}")
            print(f"  🎯 MACD signals - Bullish: {macd_bullish}, Bearish: {macd_bearish}")
            print(f"  🎯 SMA signals - Bullish: {sma_bullish}, Bearish: {sma_bearish}")
            
            # Simple backtest simulation
            signals = pd.Series(0, index=data.index)
            
            # RSI strategy
            signals.loc[data['rsi'] < 30] = 1  # Buy on oversold
            signals.loc[data['rsi'] > 70] = -1  # Sell on overbought
            
            # Simulate trades
            position = 0
            trades = 0
            entry_price = 0
            
            for i, signal in enumerate(signals):
                current_price = data['Close'].iloc[i]
                
                if signal == 1 and position == 0:  # Buy signal
                    position = 1
                    entry_price = current_price
                    trades += 1
                elif signal == -1 and position == 1:  # Sell signal
                    position = 0
                    # Could calculate P&L here
            
            print(f"  💰 Simulated trades: {trades}")
            
            # Calculate signal frequency
            total_days = len(data)
            if tf == '1d':
                periods_per_week = 5  # 5 trading days
            elif tf == '1h':
                periods_per_week = 5 * 6.5  # 6.5 hours per trading day
            elif tf == '15m':
                periods_per_week = 5 * 6.5 * 4  # 4 periods per hour
            elif tf == '5m':
                periods_per_week = 5 * 6.5 * 12  # 12 periods per hour
            else:
                periods_per_week = 7  # Default
            
            weeks = total_days / periods_per_week
            trades_per_week = trades / weeks if weeks > 0 else 0
            
            print(f"  📊 Estimated trades per week: {trades_per_week:.2f}")
            
            results[tf] = {
                'data_points': len(data),
                'missing_data': int(missing_data),
                'rsi_signals': {'oversold': int(rsi_oversold), 'overbought': int(rsi_overbought)},
                'macd_signals': {'bullish': int(macd_bullish), 'bearish': int(macd_bearish)},
                'sma_signals': {'bullish': int(sma_bullish), 'bearish': int(sma_bearish)},
                'simulated_trades': trades,
                'trades_per_week': trades_per_week,
                'date_range': (str(data.index[0]), str(data.index[-1]))
            }
            
        except Exception as e:
            print(f"  ❌ Error with {tf}: {str(e)}")
            results[tf] = {'error': str(e)}
    
    return results

def test_multiple_symbols():
    """Test multiple symbols to compare TSX vs US stocks"""
    
    # High SCTR TSX stocks
    tsx_symbols = ['SHOP.TO', 'TDB.TO', 'CNR.TO', 'RY.TO']
    
    # High performing US stocks for comparison
    us_symbols = ['AAPL', 'MSFT', 'GOOGL', 'NVDA']
    
    # 3-month period
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
    
    print(f"\n{'='*100}")
    print(f"COMPARATIVE ANALYSIS: TSX vs US STOCKS")
    print(f"Period: {start_date} to {end_date}")
    print(f"{'='*100}")
    
    all_results = {}
    
    # Test TSX stocks
    print(f"\n🇨🇦 TESTING TSX STOCKS:")
    for symbol in tsx_symbols:
        print(f"\n{'='*50}")
        try:
            results = quick_data_test(symbol, start_date, end_date)
            all_results[symbol] = results
        except Exception as e:
            print(f"Error testing {symbol}: {e}")
            all_results[symbol] = {'error': str(e)}
    
    # Test US stocks
    print(f"\n🇺🇸 TESTING US STOCKS:")
    for symbol in us_symbols:
        print(f"\n{'='*50}")
        try:
            results = quick_data_test(symbol, start_date, end_date)
            all_results[symbol] = results
        except Exception as e:
            print(f"Error testing {symbol}: {e}")
            all_results[symbol] = {'error': str(e)}
    
    # Generate summary
    print(f"\n{'='*100}")
    print(f"SUMMARY ANALYSIS")
    print(f"{'='*100}")
    
    # Compare daily timeframe results
    print(f"\n📊 DAILY TIMEFRAME COMPARISON:")
    print(f"{'Symbol':<12} {'Data Points':<12} {'RSI Signals':<12} {'MACD Signals':<13} {'Trades/Week':<12}")
    print(f"{'-'*70}")
    
    for symbol, results in all_results.items():
        if 'error' in results:
            print(f"{symbol:<12} ERROR: {results['error']}")
            continue
            
        if '1d' in results:
            daily = results['1d']
            rsi_total = daily['rsi_signals']['oversold'] + daily['rsi_signals']['overbought']
            macd_total = daily['macd_signals']['bullish'] + daily['macd_signals']['bearish']
            
            print(f"{symbol:<12} {daily['data_points']:<12} {rsi_total:<12} {macd_total:<13} {daily['trades_per_week']:<12.2f}")
    
    # Identify patterns
    print(f"\n🔍 PATTERN ANALYSIS:")
    
    tsx_trades_per_week = []
    us_trades_per_week = []
    
    for symbol, results in all_results.items():
        if 'error' not in results and '1d' in results:
            trades_per_week = results['1d']['trades_per_week']
            if '.TO' in symbol:
                tsx_trades_per_week.append(trades_per_week)
            else:
                us_trades_per_week.append(trades_per_week)
    
    if tsx_trades_per_week:
        avg_tsx = np.mean(tsx_trades_per_week)
        print(f"Average TSX trades per week: {avg_tsx:.2f}")
    
    if us_trades_per_week:
        avg_us = np.mean(us_trades_per_week)
        print(f"Average US trades per week: {avg_us:.2f}")
    
    # Save results
    with open('quick_diagnosis_results.json', 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    
    print(f"\n💾 Results saved to quick_diagnosis_results.json")
    
    return all_results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        symbol = sys.argv[1]
        start_date = sys.argv[2] if len(sys.argv) > 2 else (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
        end_date = sys.argv[3] if len(sys.argv) > 3 else datetime.now().strftime('%Y-%m-%d')
        
        results = quick_data_test(symbol, start_date, end_date)
        
        with open(f'quick_diagnosis_{symbol.replace(".", "_")}.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
    else:
        # Run comprehensive test
        test_multiple_symbols()
