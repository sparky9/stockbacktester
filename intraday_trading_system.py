
#!/usr/bin/env python3
"""
Complete Intraday Trading System

This is the main system that integrates intraday data loading, technical indicators,
strategy generation, and backtesting for high-frequency trading opportunities.

Author: AI Assistant
Date: September 2025
"""

import sys
import os
sys.path.append('/home/ubuntu')
sys.path.append('/home/ubuntu/data_sources')

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
import warnings
from typing import Dict, List, Tuple, Optional, Any
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

# Import our custom modules
from data_sources.intraday_loader import IntradayDataLoader, fetch_intraday_data
from enhanced_technical_indicators_intraday import IntradayTechnicalIndicators
from intraday_strategy_generator import IntradayStrategyGenerator, StrategyResult

warnings.filterwarnings('ignore')

class IntradayTradingSystem:
    """
    Complete intraday trading system with data loading, analysis, and strategy generation
    """
    
    def __init__(self, cache_dir: str = "/home/ubuntu/data_cache"):
        """
        Initialize the intraday trading system
        
        Args:
            cache_dir: Directory for caching data
        """
        self.data_loader = IntradayDataLoader(cache_dir)
        self.indicators = IntradayTechnicalIndicators()
        self.cache_dir = cache_dir
        
        # System configuration
        self.supported_timeframes = ['1m', '5m', '15m', '30m', '1h']
        self.default_timeframe = '15m'
        self.min_data_points = 100
        
        # Results storage
        self.analysis_results = {}
        self.strategy_results = {}
        
    def analyze_symbol(self, 
                      symbol: str, 
                      timeframe: str = '15m',
                      start_date: str = None,
                      end_date: str = None,
                      generate_strategies: bool = True) -> Dict[str, Any]:
        """
        Perform complete analysis of a single symbol
        
        Args:
            symbol: Stock symbol to analyze
            timeframe: Data timeframe ('1m', '5m', '15m', '30m', '1h')
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            generate_strategies: Whether to generate trading strategies
            
        Returns:
            Dictionary with analysis results
        """
        print(f"\n=== Analyzing {symbol} ({timeframe}) ===")
        
        # Set default dates if not provided
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if start_date is None:
            # Use different lookback periods based on timeframe
            lookback_days = {
                '1m': 2,    # 2 days for 1-minute data
                '5m': 7,    # 1 week for 5-minute data
                '15m': 14,  # 2 weeks for 15-minute data
                '30m': 30,  # 1 month for 30-minute data
                '1h': 60    # 2 months for 1-hour data
            }
            days_back = lookback_days.get(timeframe, 14)
            start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        try:
            # Step 1: Fetch intraday data
            print(f"Fetching {timeframe} data from {start_date} to {end_date}...")
            data, source = self.data_loader.fetch_intraday_data(
                symbol=symbol,
                interval=timeframe,
                start_date=start_date,
                end_date=end_date
            )
            
            if data is None or data.empty:
                return {
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'status': 'failed',
                    'error': 'No data available',
                    'data_source': source
                }
            
            print(f"Retrieved {len(data)} data points from {source}")
            
            # Check minimum data requirements
            if len(data) < self.min_data_points:
                print(f"Warning: Only {len(data)} data points available, minimum {self.min_data_points} recommended")
            
            # Step 2: Add technical indicators
            print("Calculating technical indicators...")
            data_with_indicators = self.indicators.add_all_indicators(data, timeframe)
            
            # Step 3: Generate trading strategies
            strategies = []
            if generate_strategies and len(data_with_indicators) >= 50:
                print("Generating trading strategies...")
                strategy_generator = IntradayStrategyGenerator(timeframe)
                strategies = strategy_generator.generate_strategies(
                    data_with_indicators, 
                    max_strategies=20
                )
                print(f"Generated {len(strategies)} viable strategies")
            
            # Step 4: Calculate summary statistics
            summary_stats = self._calculate_summary_stats(data_with_indicators)
            
            # Step 5: Identify trading opportunities
            opportunities = self._identify_opportunities(data_with_indicators, timeframe)
            
            # Compile results
            results = {
                'symbol': symbol,
                'timeframe': timeframe,
                'status': 'success',
                'data_source': source,
                'start_date': start_date,
                'end_date': end_date,
                'data_points': len(data),
                'raw_data': data,
                'data_with_indicators': data_with_indicators,
                'summary_stats': summary_stats,
                'strategies': strategies,
                'opportunities': opportunities,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
            # Store results
            self.analysis_results[f"{symbol}_{timeframe}"] = results
            
            return results
            
        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            return {
                'symbol': symbol,
                'timeframe': timeframe,
                'status': 'error',
                'error': str(e),
                'data_source': 'unknown'
            }
    
    def analyze_portfolio(self, 
                         symbols: List[str], 
                         timeframe: str = '15m',
                         start_date: str = None,
                         end_date: str = None,
                         max_workers: int = 3) -> Dict[str, Any]:
        """
        Analyze multiple symbols for portfolio-level insights
        
        Args:
            symbols: List of stock symbols to analyze
            timeframe: Data timeframe
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            max_workers: Maximum concurrent analysis threads
            
        Returns:
            Dictionary with portfolio analysis results
        """
        print(f"\n=== Portfolio Analysis: {len(symbols)} symbols ({timeframe}) ===")
        
        portfolio_results = {
            'symbols': symbols,
            'timeframe': timeframe,
            'start_date': start_date,
            'end_date': end_date,
            'individual_results': {},
            'portfolio_summary': {},
            'top_opportunities': [],
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Analyze each symbol
        successful_analyses = 0
        total_strategies = 0
        total_opportunities = 0
        
        for symbol in symbols:
            print(f"\nAnalyzing {symbol} ({successful_analyses + 1}/{len(symbols)})...")
            
            result = self.analyze_symbol(
                symbol=symbol,
                timeframe=timeframe,
                start_date=start_date,
                end_date=end_date,
                generate_strategies=True
            )
            
            portfolio_results['individual_results'][symbol] = result
            
            if result['status'] == 'success':
                successful_analyses += 1
                total_strategies += len(result.get('strategies', []))
                total_opportunities += len(result.get('opportunities', []))
            
            # Add delay to respect rate limits
            time.sleep(0.5)
        
        # Generate portfolio summary
        portfolio_results['portfolio_summary'] = {
            'total_symbols': len(symbols),
            'successful_analyses': successful_analyses,
            'failed_analyses': len(symbols) - successful_analyses,
            'total_strategies': total_strategies,
            'total_opportunities': total_opportunities,
            'avg_strategies_per_symbol': total_strategies / max(successful_analyses, 1),
            'avg_opportunities_per_symbol': total_opportunities / max(successful_analyses, 1)
        }
        
        # Identify top opportunities across portfolio
        all_opportunities = []
        for symbol, result in portfolio_results['individual_results'].items():
            if result['status'] == 'success':
                for opp in result.get('opportunities', []):
                    opp['symbol'] = symbol
                    all_opportunities.append(opp)
        
        # Sort opportunities by strength/confidence
        all_opportunities.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        portfolio_results['top_opportunities'] = all_opportunities[:20]  # Top 20 opportunities
        
        print(f"\n=== Portfolio Analysis Complete ===")
        print(f"Successfully analyzed: {successful_analyses}/{len(symbols)} symbols")
        print(f"Total strategies generated: {total_strategies}")
        print(f"Total opportunities identified: {total_opportunities}")
        
        return portfolio_results
    
    def _calculate_summary_stats(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Calculate summary statistics for the data"""
        if data.empty:
            return {}
        
        try:
            stats = {
                'price_stats': {
                    'current_price': float(data['Close'].iloc[-1]),
                    'price_change': float(data['Close'].iloc[-1] - data['Close'].iloc[0]),
                    'price_change_pct': float((data['Close'].iloc[-1] / data['Close'].iloc[0] - 1) * 100),
                    'high': float(data['High'].max()),
                    'low': float(data['Low'].min()),
                    'avg_volume': float(data['Volume'].mean()),
                    'volatility': float(data['Close'].pct_change().std() * 100)
                },
                'technical_stats': {},
                'trading_stats': {
                    'data_points': len(data),
                    'timespan_hours': len(data) * 0.25,  # Assuming 15-minute intervals
                    'avg_true_range': float(data['ATR'].iloc[-1]) if 'ATR' in data.columns else 0,
                    'current_rsi': float(data['RSI'].iloc[-1]) if 'RSI' in data.columns else 50
                }
            }
            
            # Add technical indicator stats if available
            if 'RSI' in data.columns:
                stats['technical_stats']['rsi_oversold_periods'] = int((data['RSI'] < 30).sum())
                stats['technical_stats']['rsi_overbought_periods'] = int((data['RSI'] > 70).sum())
            
            if 'MACD' in data.columns and 'MACD_Signal' in data.columns:
                macd_crosses = ((data['MACD'] > data['MACD_Signal']) != 
                               (data['MACD'].shift(1) > data['MACD_Signal'].shift(1))).sum()
                stats['technical_stats']['macd_crosses'] = int(macd_crosses)
            
            if 'BB_Upper' in data.columns and 'BB_Lower' in data.columns:
                bb_breaks_upper = (data['Close'] > data['BB_Upper']).sum()
                bb_breaks_lower = (data['Close'] < data['BB_Lower']).sum()
                stats['technical_stats']['bb_upper_breaks'] = int(bb_breaks_upper)
                stats['technical_stats']['bb_lower_breaks'] = int(bb_breaks_lower)
            
            return stats
            
        except Exception as e:
            print(f"Error calculating summary stats: {e}")
            return {}
    
    def _identify_opportunities(self, data: pd.DataFrame, timeframe: str) -> List[Dict[str, Any]]:
        """Identify current trading opportunities"""
        if data.empty or len(data) < 10:
            return []
        
        opportunities = []
        latest = data.iloc[-1]
        
        try:
            # RSI opportunities
            if 'RSI' in data.columns:
                rsi = latest['RSI']
                if rsi < 30:
                    opportunities.append({
                        'type': 'RSI_Oversold',
                        'signal': 'BUY',
                        'confidence': min(100, (30 - rsi) * 3),
                        'description': f"RSI oversold at {rsi:.1f}",
                        'timeframe': timeframe
                    })
                elif rsi > 70:
                    opportunities.append({
                        'type': 'RSI_Overbought',
                        'signal': 'SELL',
                        'confidence': min(100, (rsi - 70) * 3),
                        'description': f"RSI overbought at {rsi:.1f}",
                        'timeframe': timeframe
                    })
            
            # MACD opportunities
            if all(col in data.columns for col in ['MACD', 'MACD_Signal']):
                macd = latest['MACD']
                macd_signal = latest['MACD_Signal']
                prev_macd = data['MACD'].iloc[-2] if len(data) > 1 else macd
                prev_signal = data['MACD_Signal'].iloc[-2] if len(data) > 1 else macd_signal
                
                # Bullish crossover
                if macd > macd_signal and prev_macd <= prev_signal:
                    opportunities.append({
                        'type': 'MACD_Bullish_Cross',
                        'signal': 'BUY',
                        'confidence': min(100, abs(macd - macd_signal) * 1000),
                        'description': f"MACD bullish crossover",
                        'timeframe': timeframe
                    })
                # Bearish crossover
                elif macd < macd_signal and prev_macd >= prev_signal:
                    opportunities.append({
                        'type': 'MACD_Bearish_Cross',
                        'signal': 'SELL',
                        'confidence': min(100, abs(macd - macd_signal) * 1000),
                        'description': f"MACD bearish crossover",
                        'timeframe': timeframe
                    })
            
            # Bollinger Bands opportunities
            if all(col in data.columns for col in ['BB_Upper', 'BB_Lower', 'Close']):
                close = latest['Close']
                bb_upper = latest['BB_Upper']
                bb_lower = latest['BB_Lower']
                
                if close < bb_lower:
                    opportunities.append({
                        'type': 'BB_Oversold',
                        'signal': 'BUY',
                        'confidence': min(100, (bb_lower - close) / close * 1000),
                        'description': f"Price below lower Bollinger Band",
                        'timeframe': timeframe
                    })
                elif close > bb_upper:
                    opportunities.append({
                        'type': 'BB_Overbought',
                        'signal': 'SELL',
                        'confidence': min(100, (close - bb_upper) / close * 1000),
                        'description': f"Price above upper Bollinger Band",
                        'timeframe': timeframe
                    })
            
            # Volume opportunities
            if all(col in data.columns for col in ['Volume', 'Volume_SMA']):
                volume = latest['Volume']
                volume_sma = latest['Volume_SMA']
                
                if volume > volume_sma * 2:
                    opportunities.append({
                        'type': 'High_Volume',
                        'signal': 'WATCH',
                        'confidence': min(100, (volume / volume_sma - 1) * 50),
                        'description': f"High volume: {volume/volume_sma:.1f}x average",
                        'timeframe': timeframe
                    })
            
            # VWAP opportunities
            if all(col in data.columns for col in ['Close', 'VWAP']):
                close = latest['Close']
                vwap = latest['VWAP']
                distance = (close - vwap) / vwap * 100
                
                if abs(distance) > 1:  # More than 1% from VWAP
                    signal = 'BUY' if distance < 0 else 'SELL'
                    opportunities.append({
                        'type': 'VWAP_Distance',
                        'signal': signal,
                        'confidence': min(100, abs(distance) * 20),
                        'description': f"Price {distance:.1f}% from VWAP",
                        'timeframe': timeframe
                    })
            
            # Sort opportunities by confidence
            opportunities.sort(key=lambda x: x['confidence'], reverse=True)
            
        except Exception as e:
            print(f"Error identifying opportunities: {e}")
        
        return opportunities
    
    def create_analysis_chart(self, symbol: str, timeframe: str = '15m') -> go.Figure:
        """
        Create comprehensive analysis chart for a symbol
        
        Args:
            symbol: Stock symbol
            timeframe: Data timeframe
            
        Returns:
            Plotly figure with technical analysis
        """
        key = f"{symbol}_{timeframe}"
        if key not in self.analysis_results:
            print(f"No analysis results found for {symbol} ({timeframe})")
            return go.Figure()
        
        result = self.analysis_results[key]
        if result['status'] != 'success':
            print(f"Analysis failed for {symbol}: {result.get('error', 'Unknown error')}")
            return go.Figure()
        
        data = result['data_with_indicators']
        
        # Create subplots
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.05,
            subplot_titles=(
                f'{symbol} Price & Indicators ({timeframe})',
                'RSI',
                'MACD',
                'Volume'
            ),
            row_heights=[0.5, 0.2, 0.2, 0.1]
        )
        
        # Main price chart with Bollinger Bands
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Add Bollinger Bands if available
        if all(col in data.columns for col in ['BB_Upper', 'BB_Middle', 'BB_Lower']):
            fig.add_trace(
                go.Scatter(x=data.index, y=data['BB_Upper'], name='BB Upper', 
                          line=dict(color='gray', dash='dash')),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=data['BB_Middle'], name='BB Middle',
                          line=dict(color='blue', dash='dot')),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=data['BB_Lower'], name='BB Lower',
                          line=dict(color='gray', dash='dash')),
                row=1, col=1
            )
        
        # Add VWAP if available
        if 'VWAP' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['VWAP'], name='VWAP',
                          line=dict(color='orange', width=2)),
                row=1, col=1
            )
        
        # RSI
        if 'RSI' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['RSI'], name='RSI',
                          line=dict(color='purple')),
                row=2, col=1
            )
            # RSI levels
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
        # MACD
        if all(col in data.columns for col in ['MACD', 'MACD_Signal', 'MACD_Histogram']):
            fig.add_trace(
                go.Scatter(x=data.index, y=data['MACD'], name='MACD',
                          line=dict(color='blue')),
                row=3, col=1
            )
            fig.add_trace(
                go.Scatter(x=data.index, y=data['MACD_Signal'], name='MACD Signal',
                          line=dict(color='red')),
                row=3, col=1
            )
            fig.add_trace(
                go.Bar(x=data.index, y=data['MACD_Histogram'], name='MACD Histogram',
                       marker_color='gray', opacity=0.6),
                row=3, col=1
            )
        
        # Volume
        fig.add_trace(
            go.Bar(x=data.index, y=data['Volume'], name='Volume',
                   marker_color='lightblue', opacity=0.7),
            row=4, col=1
        )
        
        if 'Volume_SMA' in data.columns:
            fig.add_trace(
                go.Scatter(x=data.index, y=data['Volume_SMA'], name='Volume SMA',
                          line=dict(color='red')),
                row=4, col=1
            )
        
        # Update layout
        fig.update_layout(
            title=f'{symbol} Technical Analysis ({timeframe})',
            xaxis_rangeslider_visible=False,
            height=800,
            showlegend=True
        )
        
        # Update y-axis labels
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="RSI", row=2, col=1, range=[0, 100])
        fig.update_yaxes(title_text="MACD", row=3, col=1)
        fig.update_yaxes(title_text="Volume", row=4, col=1)
        
        return fig
    
    def export_results(self, output_dir: str = "/home/ubuntu/analysis_results"):
        """
        Export analysis results to files
        
        Args:
            output_dir: Directory to save results
        """
        os.makedirs(output_dir, exist_ok=True)
        
        for key, result in self.analysis_results.items():
            if result['status'] == 'success':
                symbol = result['symbol']
                timeframe = result['timeframe']
                
                # Export data to CSV
                data_file = os.path.join(output_dir, f"{symbol}_{timeframe}_data.csv")
                result['data_with_indicators'].to_csv(data_file)
                
                # Export summary to JSON
                summary_file = os.path.join(output_dir, f"{symbol}_{timeframe}_summary.json")
                summary = {
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'summary_stats': result['summary_stats'],
                    'opportunities': result['opportunities'],
                    'strategy_count': len(result.get('strategies', [])),
                    'analysis_timestamp': result['analysis_timestamp']
                }
                
                with open(summary_file, 'w') as f:
                    json.dump(summary, f, indent=2, default=str)
                
                # Export chart
                chart_file = os.path.join(output_dir, f"{symbol}_{timeframe}_chart.html")
                fig = self.create_analysis_chart(symbol, timeframe)
                fig.write_html(chart_file)
        
        print(f"Results exported to {output_dir}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status and statistics"""
        return {
            'supported_timeframes': self.supported_timeframes,
            'default_timeframe': self.default_timeframe,
            'cache_dir': self.cache_dir,
            'analyses_completed': len(self.analysis_results),
            'successful_analyses': len([r for r in self.analysis_results.values() if r['status'] == 'success']),
            'data_sources_available': ['yfinance', 'alpha_vantage', 'daily_fallback'],
            'min_data_points': self.min_data_points
        }


def main():
    """Main function for testing the system"""
    # Initialize system
    system = IntradayTradingSystem()
    
    # Test symbols (high SCTR TSX stocks)
    test_symbols = ['SHOP.TO', 'CNR.TO', 'RY.TO', 'TD.TO', 'WEED.TO']
    
    print("=== Intraday Trading System Test ===")
    print(f"Testing with symbols: {test_symbols}")
    
    # Test single symbol analysis
    print("\n1. Testing single symbol analysis...")
    result = system.analyze_symbol('SHOP.TO', '15m')
    
    if result['status'] == 'success':
        print(f"✓ Successfully analyzed {result['symbol']}")
        print(f"  Data points: {result['data_points']}")
        print(f"  Data source: {result['data_source']}")
        print(f"  Strategies generated: {len(result.get('strategies', []))}")
        print(f"  Opportunities found: {len(result.get('opportunities', []))}")
        
        # Show top opportunities
        if result.get('opportunities'):
            print("  Top opportunities:")
            for opp in result['opportunities'][:3]:
                print(f"    - {opp['type']}: {opp['signal']} (confidence: {opp['confidence']:.1f}%)")
    else:
        print(f"✗ Failed to analyze {result['symbol']}: {result.get('error', 'Unknown error')}")
    
    # Test portfolio analysis
    print(f"\n2. Testing portfolio analysis...")
    portfolio_result = system.analyze_portfolio(test_symbols[:3], '15m')  # Test with 3 symbols
    
    summary = portfolio_result['portfolio_summary']
    print(f"✓ Portfolio analysis complete")
    print(f"  Symbols analyzed: {summary['successful_analyses']}/{summary['total_symbols']}")
    print(f"  Total strategies: {summary['total_strategies']}")
    print(f"  Total opportunities: {summary['total_opportunities']}")
    
    # Show top portfolio opportunities
    if portfolio_result['top_opportunities']:
        print("  Top portfolio opportunities:")
        for opp in portfolio_result['top_opportunities'][:5]:
            print(f"    - {opp['symbol']}: {opp['type']} {opp['signal']} (confidence: {opp['confidence']:.1f}%)")
    
    # Export results
    print(f"\n3. Exporting results...")
    system.export_results()
    
    # System status
    print(f"\n4. System status:")
    status = system.get_system_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    print("\n=== Test Complete ===")


if __name__ == "__main__":
    main()
