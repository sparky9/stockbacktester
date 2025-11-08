
#!/usr/bin/env python3
"""
Enhanced Stock Analyzer - Streamlit Web Interface
Browser-based interface for trading strategy analysis

Features:
- Web-based interface accessible from any browser
- Interactive configuration panels
- Real-time progress tracking
- Interactive charts and visualizations
- Export capabilities
- Mobile-friendly responsive design

Author: Enhanced Stock Analyzer
"""

import streamlit as st
import pandas as pd
import numpy as np
import yaml
import json
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime, timedelta
from pathlib import Path
import io
import base64
from typing import Dict, List, Any, Optional, Tuple
import traceback
import time

# Import our custom modules
from enhanced_rule_generator import StrategyGenerator, StrategyExporter, SmartRuleEngine
from enhanced_technical_indicators import EnhancedIndicatorLibrary
from advanced_stock_analyzer_enhanced import (
    ComprehensiveBacktestEngine, 
    EnhancedVisualization,
    AdaptiveTimeframeManager
)

# Page configuration
st.set_page_config(
    page_title="Enhanced Stock Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 0.25rem;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def get_preset_defaults(preset: str) -> Dict[str, Any]:
    """Get default values for different configuration presets"""
    presets = {
        'weekly_optimized': {
            'max_strategies': 2000,
            'min_trades': 2,
            'min_win_rate': 20,
            'min_profit_factor': 0.8,
            'max_drawdown': 50,
            'min_trades_per_week': 0.5,
            'max_holding_period': 10,
            'indicators': ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr', 'stochastic', 'williams_r']
        },
        'aggressive': {
            'max_strategies': 2000,
            'min_trades': 3,
            'min_win_rate': 25,
            'min_profit_factor': 1.5,
            'max_drawdown': 40,
            'min_trades_per_week': 0.3,
            'max_holding_period': 15,
            'indicators': ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr', 'stochastic', 'parabolic_sar']
        },
        'comprehensive': {
            'max_strategies': 1000,
            'min_trades': 10,
            'min_win_rate': 30,
            'min_profit_factor': 1.2,
            'max_drawdown': 30,
            'min_trades_per_week': 0.2,
            'max_holding_period': 20,
            'indicators': ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr']
        },
        'custom': {
            'max_strategies': 100,
            'min_trades': 5,
            'min_win_rate': 30,
            'min_profit_factor': 1.0,
            'max_drawdown': 30,
            'min_trades_per_week': 0.0,
            'max_holding_period': 999,
            'indicators': ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr']
        }
    }
    return presets.get(preset, presets['custom'])

def initialize_session_state():
    """Initialize session state variables"""
    if 'analysis_results' not in st.session_state:
        st.session_state.analysis_results = None
    if 'analysis_running' not in st.session_state:
        st.session_state.analysis_running = False
    if 'config' not in st.session_state:
        st.session_state.config = load_default_config()

def load_default_config() -> Dict[str, Any]:
    """Load default configuration"""
    try:
        config_file = Path('config_default.yaml')
        if config_file.exists():
            with open(config_file, 'r') as f:
                return yaml.safe_load(f)
    except Exception as e:
        st.error(f"Could not load default configuration: {e}")
    
    # Return minimal config if file not found
    return {
        'technical_indicators': {
            'sma': {'enabled': True, 'parameter_ranges': {'window': [20, 50]}},
            'ema': {'enabled': True, 'parameter_ranges': {'window': [12, 26]}},
            'rsi': {'enabled': True, 'parameter_ranges': {'window': [14]}},
            'macd': {'enabled': True, 'parameter_ranges': {'fast_period': [12], 'slow_period': [26], 'signal_period': [9]}},
            'bollinger_bands': {'enabled': True, 'parameter_ranges': {'window': [20], 'std_dev': [2.0]}},
            'atr': {'enabled': True, 'parameter_ranges': {'window': [14]}}
        },
        'rule_generation': {
            'max_combinations': 100,
            'entry_rules': {'min_conditions': 1, 'max_conditions': 2},
            'exit_rules': {'min_conditions': 1, 'max_conditions': 2}
        },
        'backtesting': {
            'initial_capital': 10000,
            'commission': 0.001,
            'performance_filters': {
                'min_trades': 5,
                'min_win_rate': 0.30,
                'min_profit_factor': 1.0,
                'max_drawdown': 0.30
            }
        },
        'execution': {
            'parallel_processing': True,
            'max_workers': 2
        },
        'output': {
            'save_results': True,
            'generate_charts': True,
            'top_strategies_charts': 5
        }
    }

def create_sidebar_config():
    """Create configuration sidebar"""
    st.sidebar.header("📊 Analysis Configuration")
    
    # Basic Settings
    st.sidebar.subheader("Basic Settings")
    
    # Configuration Preset
    config_preset = st.sidebar.selectbox(
        "Configuration Preset",
        ['weekly_optimized', 'comprehensive', 'aggressive', 'custom'],
        index=0,
        help="Pre-configured settings optimized for different trading styles"
    )
    
    analysis_mode = st.sidebar.selectbox(
        "Analysis Mode",
        ['comprehensive', 'quick_test', 'custom'],
        index=0
    )
    
    # Load preset defaults
    preset_defaults = get_preset_defaults(config_preset)
    
    max_strategies = st.sidebar.slider(
        "Max Strategies",
        min_value=10,
        max_value=2000,
        value=preset_defaults.get('max_strategies', 100),
        step=10,
        help="Number of strategies to generate and test"
    )
    
    parallel_processing = st.sidebar.checkbox(
        "Enable Parallel Processing",
        value=True,
        help="Use multiple CPU cores for faster analysis"
    )
    
    if parallel_processing:
        max_workers = st.sidebar.slider(
            "CPU Cores",
            min_value=1,
            max_value=8,
            value=2,
            help="Number of CPU cores to use"
        )
    else:
        max_workers = 1
    
    # Technical Indicators
    st.sidebar.subheader("Technical Indicators")
    
    indicators = {
        'Moving Averages': ['sma', 'ema', 'dema', 'wma'],
        'Momentum': ['rsi', 'stochastic', 'williams_r', 'cci'],
        'Trend': ['macd', 'adx', 'parabolic_sar'],
        'Volatility': ['bollinger_bands', 'atr', 'keltner_channels'],
        'Volume': ['cmf', 'obv', 'vwap', 'ad_line']
    }
    
    selected_indicators = {}
    
    for category, indicator_list in indicators.items():
        st.sidebar.write(f"**{category}**")
        for indicator in indicator_list:
            if st.sidebar.checkbox(
                indicator.replace('_', ' ').title(),
                value=indicator in ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr'],
                key=f"indicator_{indicator}"
            ):
                selected_indicators[indicator] = {
                    'enabled': True,
                    'parameter_ranges': get_default_parameter_ranges(indicator)
                }
    
    # Strategy Generation
    st.sidebar.subheader("Strategy Generation")
    
    generation_method = st.sidebar.selectbox(
        "Generation Method",
        ['comprehensive', 'random', 'template_based', 'mixed'],
        index=0
    )
    
    col1, col2 = st.sidebar.columns(2)
    with col1:
        min_entry_conditions = st.number_input(
            "Min Entry Conditions",
            min_value=1,
            max_value=5,
            value=1,
            key="min_entry"
        )
        min_exit_conditions = st.number_input(
            "Min Exit Conditions",
            min_value=1,
            max_value=3,
            value=1,
            key="min_exit"
        )
    
    with col2:
        max_entry_conditions = st.number_input(
            "Max Entry Conditions",
            min_value=1,
            max_value=5,
            value=3,
            key="max_entry"
        )
        max_exit_conditions = st.number_input(
            "Max Exit Conditions",
            min_value=1,
            max_value=3,
            value=2,
            key="max_exit"
        )
    
    # Backtesting Parameters
    st.sidebar.subheader("Backtesting Parameters")
    
    initial_capital = st.sidebar.number_input(
        "Initial Capital ($)",
        min_value=1000,
        max_value=1000000,
        value=10000,
        step=1000
    )
    
    commission = st.sidebar.number_input(
        "Commission Rate",
        min_value=0.0,
        max_value=0.1,
        value=0.001,
        step=0.0001,
        format="%.4f"
    )
    
    position_percentage = st.sidebar.slider(
        "Position Size (%)",
        min_value=0.1,
        max_value=1.0,
        value=0.95,
        step=0.05
    )
    
    stop_loss_atr = st.sidebar.slider(
        "Stop Loss (ATR Multiplier)",
        min_value=0.5,
        max_value=5.0,
        value=2.0,
        step=0.1
    )
    
    # Performance Filters
    st.sidebar.subheader("Performance Filters")
    
    min_trades = st.sidebar.number_input(
        "Min Trades",
        min_value=1,
        max_value=100,
        value=preset_defaults.get('min_trades', 5)
    )
    
    min_win_rate = st.sidebar.slider(
        "Min Win Rate (%)",
        min_value=0,
        max_value=100,
        value=preset_defaults.get('min_win_rate', 30)
    )
    
    min_profit_factor = st.sidebar.slider(
        "Min Profit Factor",
        min_value=0.1,
        max_value=10.0,
        value=preset_defaults.get('min_profit_factor', 1.0),
        step=0.1
    )
    
    max_drawdown = st.sidebar.slider(
        "Max Drawdown (%)",
        min_value=1,
        max_value=100,
        value=preset_defaults.get('max_drawdown', 30)
    )
    
    # Weekly Trading Optimization Filters
    st.sidebar.write("**Weekly Trading Filters**")
    
    min_trades_per_week = st.sidebar.slider(
        "Min Trades per Week",
        min_value=0.0,
        max_value=5.0,
        value=preset_defaults.get('min_trades_per_week', 0.5),
        step=0.1,
        help="Minimum trading frequency (0.5 = 1 trade every 2 weeks)"
    )
    
    max_holding_period = st.sidebar.slider(
        "Max Holding Period (days)",
        min_value=1,
        max_value=30,
        value=preset_defaults.get('max_holding_period', 10),
        help="Maximum days to hold a position"
    )
    
    # Build configuration
    config = {
        'execution': {
            'analysis_mode': analysis_mode,
            'max_strategies': max_strategies,
            'parallel_processing': parallel_processing,
            'max_workers': max_workers
        },
        'technical_indicators': selected_indicators,
        'rule_generation': {
            'max_combinations': max_strategies,
            'generation_method': generation_method,
            'entry_rules': {
                'min_conditions': min_entry_conditions,
                'max_conditions': max_entry_conditions
            },
            'exit_rules': {
                'min_conditions': min_exit_conditions,
                'max_conditions': max_exit_conditions
            }
        },
        'backtesting': {
            'initial_capital': initial_capital,
            'commission': commission,
            'position_sizing': {
                'method': 'fixed_percentage',
                'percentage': position_percentage
            },
            'risk_management': {
                'stop_loss_atr_multiple': stop_loss_atr
            },
            'performance_filters': {
                'min_trades': min_trades,
                'min_win_rate': min_win_rate / 100,
                'min_profit_factor': min_profit_factor,
                'max_drawdown': max_drawdown / 100,
                'min_trades_per_week': min_trades_per_week,
                'max_avg_holding_period': max_holding_period
            }
        },
        'output': {
            'save_results': True,
            'generate_charts': True,
            'top_strategies_charts': 10
        }
    }
    
    return config

def get_default_parameter_ranges(indicator: str) -> Dict[str, List]:
    """Get default parameter ranges for indicators"""
    defaults = {
        'sma': {'window': [10, 20, 50, 100, 200]},
        'ema': {'window': [8, 12, 21, 26, 50, 100, 200]},
        'dema': {'window': [14, 21, 28]},
        'wma': {'window': [14, 20, 28]},
        'rsi': {'window': [9, 14, 21], 'overbought': [70, 75, 80], 'oversold': [20, 25, 30]},
        'stochastic': {'k_window': [9, 14, 21], 'd_window': [3, 5, 7]},
        'williams_r': {'window': [14, 20, 28]},
        'cci': {'window': [14, 20, 28]},
        'macd': {'fast_period': [8, 12, 16], 'slow_period': [21, 26, 34], 'signal_period': [7, 9, 11]},
        'adx': {'window': [14, 20, 28]},
        'parabolic_sar': {'af_start': [0.02], 'af_increment': [0.02], 'af_max': [0.2]},
        'bollinger_bands': {'window': [15, 20, 25], 'std_dev': [1.5, 2.0, 2.5]},
        'atr': {'window': [14, 20, 28]},
        'keltner_channels': {'window': [20, 25, 30], 'multiplier': [1.5, 2.0, 2.5]},
        'cmf': {'window': [14, 21, 28]},
        'obv': {},
        'vwap': {'window': [14, 20, 30]},
        'ad_line': {}
    }
    return defaults.get(indicator, {})

def run_analysis(config: Dict, ticker: str, start_date: str, end_date: str):
    """Run the analysis with progress tracking"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Initialize analysis
        status_text.text("🔄 Initializing analysis...")
        progress_bar.progress(10)
        
        # Generate strategies
        status_text.text("🎯 Generating trading strategies...")
        generator = StrategyGenerator(config)
        strategies = generator.generate_strategies(method='comprehensive')
        
        if not strategies:
            st.error("❌ No valid strategies generated!")
            return None
        
        progress_bar.progress(30)
        status_text.text(f"✅ Generated {len(strategies)} strategies")
        
        # Get market data
        status_text.text("📊 Fetching market data...")
        timeframe_manager = AdaptiveTimeframeManager(ticker)
        data, timeframe = timeframe_manager.fetch_adaptive_data(start_date, end_date)
        
        if data.empty:
            st.error(f"❌ No market data available for {ticker}")
            return None
        
        progress_bar.progress(50)
        status_text.text(f"📈 Fetched {len(data)} {timeframe} candles")
        
        # Run backtests
        status_text.text("🔬 Running backtests...")
        results = []
        initial_capital = config.get('backtesting', {}).get('initial_capital', 10000)
        commission = config.get('backtesting', {}).get('commission', 0.001)
        
        for i, strategy in enumerate(strategies):
            try:
                # Generate signals using SmartRuleEngine
                rule_engine = SmartRuleEngine()
                
                # Convert strategy to rule combination format
                rule_combo = {
                    'name': strategy.name,
                    'description': strategy.description,
                    'entry_rules': [c.rule_name for c in strategy.entry_conditions],
                    'exit_rules': [c.rule_name for c in strategy.exit_conditions],
                    'params': strategy.parameters
                }
                
                # Generate signals
                data_with_signals = rule_engine.generate_signals(data, rule_combo)
                
                # Run backtest
                portfolio, metrics = ComprehensiveBacktestEngine.backtest_strategy(
                    data_with_signals, initial_capital, commission
                )
                
                if metrics['total_trades'] > 0:
                    result = {
                        'strategy_id': strategy.strategy_id,
                        'strategy_name': strategy.name,
                        'description': strategy.description,
                        'data': data_with_signals,
                        'portfolio': portfolio,
                        'metrics': metrics,
                        'complexity_score': strategy.complexity_score
                    }
                    results.append(result)
                
                # Update progress
                progress = 50 + int((i + 1) / len(strategies) * 40)
                progress_bar.progress(progress)
                status_text.text(f"🧪 Tested {i+1}/{len(strategies)} strategies")
                
            except Exception as e:
                continue
        
        # Filter and sort results
        status_text.text("📊 Analyzing results...")
        progress_bar.progress(95)
        
        filtered_results, failure_analysis = filter_results(results, config)
        filtered_results.sort(key=lambda x: x['metrics'].get('total_return', 0), reverse=True)
        
        progress_bar.progress(100)
        status_text.text("✅ Analysis completed!")
        
        # Return results
        analysis_result = {
            'ticker': ticker,
            'timeframe': timeframe,
            'total_strategies': len(strategies),
            'successful_backtests': len(results),
            'filtered_results': len(filtered_results),
            'results': filtered_results,
            'failure_analysis': failure_analysis,
            'start_date': start_date,
            'end_date': end_date,
            'config': config
        }
        
        return analysis_result
        
    except Exception as e:
        st.error(f"❌ Analysis failed: {str(e)}")
        st.error(f"Error details: {traceback.format_exc()}")
        return None

def filter_results(results: List[Dict], config: Dict) -> Tuple[List[Dict], Dict]:
    """Filter results based on performance criteria and return failure analysis"""
    filters = config.get('backtesting', {}).get('performance_filters', {})
    min_trades = filters.get('min_trades', 5)
    min_win_rate = filters.get('min_win_rate', 0.30)
    min_profit_factor = filters.get('min_profit_factor', 1.0)
    max_drawdown = filters.get('max_drawdown', 0.30)
    min_trades_per_week = filters.get('min_trades_per_week', 0)
    max_avg_holding_period = filters.get('max_avg_holding_period', 999)
    
    filtered = []
    failure_analysis = {
        'total_tested': len(results),
        'failure_reasons': {},
        'metric_distributions': {},
        'weekly_frequency_analysis': {}
    }
    
    # Collect all metrics for analysis
    all_metrics = []
    for result in results:
        metrics = result['metrics']
        if metrics.get('total_trades', 0) > 0:
            all_metrics.append(metrics)
    
    # Calculate metric distributions
    if all_metrics:
        for metric_name in ['total_trades', 'win_rate', 'profit_factor', 'max_drawdown', 'avg_holding_period']:
            values = [m.get(metric_name, 0) for m in all_metrics if m.get(metric_name) is not None]
            if values:
                failure_analysis['metric_distributions'][metric_name] = {
                    'min': min(values),
                    'max': max(values),
                    'mean': np.mean(values),
                    'median': np.median(values),
                    'percentiles': {
                        '25th': np.percentile(values, 25),
                        '75th': np.percentile(values, 75)
                    }
                }
    
    # Filter and track failures
    for result in results:
        metrics = result['metrics']
        failures = []
        
        if metrics.get('total_trades', 0) < min_trades:
            failures.append('min_trades')
        if metrics.get('win_rate', 0) < min_win_rate * 100:
            failures.append('min_win_rate')
        if metrics.get('profit_factor', 0) < min_profit_factor:
            failures.append('min_profit_factor')
        if abs(metrics.get('max_drawdown', 0)) > max_drawdown * 100:
            failures.append('max_drawdown')
        if metrics.get('avg_holding_period', 0) > max_avg_holding_period:
            failures.append('max_avg_holding_period')
        
        # Calculate weekly frequency
        total_trades = metrics.get('total_trades', 0)
        holding_period = metrics.get('avg_holding_period', 0)
        if total_trades > 0 and holding_period > 0:
            trades_per_week = 5 / max(holding_period, 1) * total_trades / 252
            if trades_per_week < min_trades_per_week:
                failures.append('min_trades_per_week')
        
        # Track failure reasons
        for failure in failures:
            if failure not in failure_analysis['failure_reasons']:
                failure_analysis['failure_reasons'][failure] = 0
            failure_analysis['failure_reasons'][failure] += 1
        
        if not failures:
            filtered.append(result)
    
    # Calculate weekly frequency stats
    weekly_frequencies = []
    for metrics in all_metrics:
        total_trades = metrics.get('total_trades', 0)
        holding_period = metrics.get('avg_holding_period', 0)
        if total_trades > 0 and holding_period > 0:
            trades_per_week = 5 / max(holding_period, 1) * total_trades / 252
            weekly_frequencies.append(trades_per_week)
    
    if weekly_frequencies:
        failure_analysis['weekly_frequency_analysis'] = {
            'avg_trades_per_week': np.mean(weekly_frequencies),
            'strategies_with_weekly_trades': sum(1 for f in weekly_frequencies if f >= 1),
            'percentage_weekly_capable': sum(1 for f in weekly_frequencies if f >= 1) / len(weekly_frequencies) * 100
        }
    
    return filtered, failure_analysis

def display_results(results: Dict):
    """Display analysis results"""
    
    st.markdown('<div class="main-header">📊 Analysis Results</div>', unsafe_allow_html=True)
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Strategies",
            results['total_strategies'],
            help="Total number of strategies generated"
        )
    
    with col2:
        st.metric(
            "Successful Backtests",
            results['successful_backtests'],
            help="Strategies that completed backtesting"
        )
    
    with col3:
        st.metric(
            "Passed Filters",
            results['filtered_results'],
            help="Strategies meeting performance criteria"
        )
    
    with col4:
        if results['results']:
            best_return = results['results'][0]['metrics']['total_return']
            st.metric(
                "Best Return",
                f"{best_return:.2f}%",
                help="Highest total return achieved"
            )
        else:
            st.metric("Best Return", "N/A")
    
    # Display failure analysis if no results
    if not results['results']:
        st.warning("⚠️ No strategies passed the performance filters.")
        
        # Show failure analysis
        failure_analysis = results.get('failure_analysis', {})
        if failure_analysis.get('failure_reasons'):
            st.subheader("🔍 Filter Failure Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Failure Reasons:**")
                for reason, count in failure_analysis['failure_reasons'].items():
                    percentage = count / failure_analysis.get('total_tested', 1) * 100
                    st.write(f"• {reason}: {count} strategies ({percentage:.1f}%)")
            
            with col2:
                # Weekly frequency analysis
                weekly_analysis = failure_analysis.get('weekly_frequency_analysis', {})
                if weekly_analysis:
                    st.write("**Weekly Trading Analysis:**")
                    st.write(f"• Avg trades/week: {weekly_analysis.get('avg_trades_per_week', 0):.2f}")
                    st.write(f"• Weekly capable: {weekly_analysis.get('strategies_with_weekly_trades', 0)}")
                    st.write(f"• Weekly %: {weekly_analysis.get('percentage_weekly_capable', 0):.1f}%")
            
            # Recommendations
            st.subheader("💡 Optimization Recommendations")
            
            metric_distributions = failure_analysis.get('metric_distributions', {})
            recommendations = []
            
            if 'min_trades' in failure_analysis['failure_reasons'] and 'total_trades' in metric_distributions:
                median_trades = metric_distributions['total_trades']['median']
                recommendations.append(f"Consider reducing min_trades to {max(1, int(median_trades * 0.5))}")
            
            if 'min_win_rate' in failure_analysis['failure_reasons'] and 'win_rate' in metric_distributions:
                median_wr = metric_distributions['win_rate']['median']
                recommendations.append(f"Consider reducing min_win_rate to {max(15, int(median_wr * 0.8))}%")
            
            if 'min_profit_factor' in failure_analysis['failure_reasons'] and 'profit_factor' in metric_distributions:
                median_pf = metric_distributions['profit_factor']['median']
                recommendations.append(f"Consider reducing min_profit_factor to {max(0.5, median_pf * 0.8):.2f}")
            
            if weekly_analysis.get('avg_trades_per_week', 0) < 1:
                recommendations.append("Generate strategies with shorter timeframes for more frequent signals")
                recommendations.append("Consider mean-reversion strategies for quicker turnaround")
            
            for rec in recommendations:
                st.info(f"💡 {rec}")
        
        return
    
    # Results table
    st.subheader("🏆 Top Performing Strategies")
    
    # Create results DataFrame
    results_data = []
    for i, strategy in enumerate(results['results'][:20]):  # Top 20
        metrics = strategy['metrics']
        results_data.append({
            'Rank': i + 1,
            'Strategy Name': strategy['strategy_name'],
            'Return %': f"{metrics['total_return']:.2f}",
            'Sharpe Ratio': f"{metrics['sharpe_ratio']:.2f}",
            'Win Rate %': f"{metrics['win_rate']:.1f}",
            'Max Drawdown %': f"{metrics['max_drawdown']:.2f}",
            'Total Trades': metrics['total_trades'],
            'Profit Factor': f"{metrics['profit_factor']:.2f}"
        })
    
    df_results = pd.DataFrame(results_data)
    
    # Display table with styling
    st.dataframe(
        df_results,
        use_container_width=True,
        hide_index=True
    )
    
    # Strategy selection for detailed view
    st.subheader("📈 Strategy Details")
    
    strategy_names = [f"#{i+1}: {s['strategy_name']}" for i, s in enumerate(results['results'][:10])]
    selected_strategy_idx = st.selectbox(
        "Select a strategy to view details:",
        range(len(strategy_names)),
        format_func=lambda x: strategy_names[x]
    )
    
    if selected_strategy_idx is not None:
        strategy = results['results'][selected_strategy_idx]
        display_strategy_details(strategy, results['ticker'])
    
    # Export options
    st.subheader("💾 Export Results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Download CSV"):
            csv_data = create_csv_export(results['results'])
            st.download_button(
                label="Download CSV File",
                data=csv_data,
                file_name=f"{results['ticker']}_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    with col2:
        if st.button("📊 Download Excel"):
            excel_data = create_excel_export(results['results'])
            st.download_button(
                label="Download Excel File",
                data=excel_data,
                file_name=f"{results['ticker']}_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    with col3:
        if st.button("📋 Download JSON"):
            json_data = create_json_export(results['results'])
            st.download_button(
                label="Download JSON File",
                data=json_data,
                file_name=f"{results['ticker']}_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

def display_strategy_details(strategy: Dict, ticker: str):
    """Display detailed information for a selected strategy"""
    
    # Strategy information
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write(f"**Strategy:** {strategy['strategy_name']}")
        st.write(f"**Description:** {strategy['description']}")
        st.write(f"**Complexity Score:** {strategy.get('complexity_score', 'N/A')}")
    
    with col2:
        metrics = strategy['metrics']
        st.metric("Total Return", f"{metrics['total_return']:.2f}%")
        st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
        st.metric("Win Rate", f"{metrics['win_rate']:.1f}%")
    
    # Performance metrics table
    st.write("**Performance Metrics:**")
    
    metrics_data = {
        'Metric': [
            'Total Return (%)', 'Annualized Return (%)', 'Sharpe Ratio', 'Win Rate (%)',
            'Profit Factor', 'Max Drawdown (%)', 'Total Trades', 'Avg Holding Period (days)'
        ],
        'Value': [
            f"{metrics['total_return']:.2f}",
            f"{metrics.get('annualized_return', 0):.2f}",
            f"{metrics['sharpe_ratio']:.2f}",
            f"{metrics['win_rate']:.1f}",
            f"{metrics['profit_factor']:.2f}",
            f"{metrics['max_drawdown']:.2f}",
            str(metrics['total_trades']),
            f"{metrics.get('avg_holding_period', 0):.1f}"
        ]
    }
    
    df_metrics = pd.DataFrame(metrics_data)
    st.dataframe(df_metrics, use_container_width=True, hide_index=True)
    
    # Strategy chart
    st.write("**Strategy Performance Chart:**")
    create_strategy_chart(strategy, ticker)

def create_strategy_chart(strategy: Dict, ticker: str):
    """Create and display strategy performance chart"""
    
    try:
        data = strategy['data']
        portfolio = strategy['portfolio']
        
        # Create subplots
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Price & Signals', 'Portfolio Value', 'Drawdown'),
            vertical_spacing=0.08,
            row_heights=[0.5, 0.3, 0.2]
        )
        
        # Price chart with signals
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
        
        # Buy signals
        buy_signals = data[data['signal'] == 1]
        if not buy_signals.empty:
            fig.add_trace(
                go.Scatter(
                    x=buy_signals.index,
                    y=buy_signals['Close'],
                    mode='markers',
                    name='Buy Signal',
                    marker=dict(symbol='triangle-up', size=10, color='green')
                ),
                row=1, col=1
            )
        
        # Sell signals
        sell_signals = data[data['signal'] == -1]
        if not sell_signals.empty:
            fig.add_trace(
                go.Scatter(
                    x=sell_signals.index,
                    y=sell_signals['Close'],
                    mode='markers',
                    name='Sell Signal',
                    marker=dict(symbol='triangle-down', size=10, color='red')
                ),
                row=1, col=1
            )
        
        # Portfolio value
        fig.add_trace(
            go.Scatter(
                x=portfolio.index,
                y=portfolio['total'],
                mode='lines',
                name='Portfolio Value',
                line=dict(color='blue', width=2)
            ),
            row=2, col=1
        )
        
        # Drawdown
        portfolio_values = portfolio['total']
        running_max = portfolio_values.expanding().max()
        drawdown = (portfolio_values - running_max) / running_max * 100
        
        fig.add_trace(
            go.Scatter(
                x=portfolio.index,
                y=drawdown,
                mode='lines',
                name='Drawdown %',
                line=dict(color='red', width=1),
                fill='tonexty'
            ),
            row=3, col=1
        )
        
        # Update layout
        fig.update_layout(
            title=f"{ticker} - {strategy['strategy_name']}",
            height=800,
            showlegend=True,
            xaxis_rangeslider_visible=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error creating chart: {str(e)}")

def create_csv_export(results: List[Dict]) -> str:
    """Create CSV export data"""
    data = []
    for i, strategy in enumerate(results):
        metrics = strategy['metrics']
        data.append({
            'Rank': i + 1,
            'Strategy_Name': strategy['strategy_name'],
            'Description': strategy['description'],
            'Total_Return_%': metrics['total_return'],
            'Sharpe_Ratio': metrics['sharpe_ratio'],
            'Win_Rate_%': metrics['win_rate'],
            'Max_Drawdown_%': metrics['max_drawdown'],
            'Total_Trades': metrics['total_trades'],
            'Profit_Factor': metrics['profit_factor'],
            'Complexity_Score': strategy.get('complexity_score', 0)
        })
    
    df = pd.DataFrame(data)
    return df.to_csv(index=False)

def create_excel_export(results: List[Dict]) -> bytes:
    """Create Excel export data"""
    data = []
    for i, strategy in enumerate(results):
        metrics = strategy['metrics']
        data.append({
            'Rank': i + 1,
            'Strategy_Name': strategy['strategy_name'],
            'Description': strategy['description'],
            'Total_Return_%': metrics['total_return'],
            'Sharpe_Ratio': metrics['sharpe_ratio'],
            'Win_Rate_%': metrics['win_rate'],
            'Max_Drawdown_%': metrics['max_drawdown'],
            'Total_Trades': metrics['total_trades'],
            'Profit_Factor': metrics['profit_factor'],
            'Complexity_Score': strategy.get('complexity_score', 0)
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Strategy_Results', index=False)
    
    return output.getvalue()

def create_json_export(results: List[Dict]) -> str:
    """Create JSON export data"""
    export_data = []
    for i, strategy in enumerate(results):
        metrics = strategy['metrics']
        export_data.append({
            'rank': i + 1,
            'strategy_name': strategy['strategy_name'],
            'description': strategy['description'],
            'metrics': {
                'total_return': metrics['total_return'],
                'sharpe_ratio': metrics['sharpe_ratio'],
                'win_rate': metrics['win_rate'],
                'max_drawdown': metrics['max_drawdown'],
                'total_trades': metrics['total_trades'],
                'profit_factor': metrics['profit_factor']
            },
            'complexity_score': strategy.get('complexity_score', 0)
        })
    
    return json.dumps(export_data, indent=2)

def main():
    """Main application function"""
    
    # Initialize session state
    initialize_session_state()
    
    # App header
    st.markdown('<div class="main-header">📈 Enhanced Stock Analyzer</div>', unsafe_allow_html=True)
    st.markdown("**Professional Trading Strategy Analysis Platform**")
    
    # Create sidebar configuration
    config = create_sidebar_config()
    
    # Main content area
    st.header("🎯 Analysis Setup")
    
    # Input parameters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        ticker = st.text_input(
            "Ticker Symbol",
            value="AAPL",
            placeholder="e.g., AAPL, TSLA, GOOGL",
            help="Enter the stock ticker symbol to analyze"
        ).upper()
    
    with col2:
        start_date = st.date_input(
            "Start Date",
            value=datetime.now().date() - timedelta(days=365),
            help="Start date for the analysis period"
        )
    
    with col3:
        end_date = st.date_input(
            "End Date",
            value=datetime.now().date(),
            help="End date for the analysis period"
        )
    
    # Validation
    if start_date >= end_date:
        st.error("❌ Start date must be before end date")
        return
    
    if not ticker:
        st.error("❌ Please enter a ticker symbol")
        return
    
    # Analysis button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Start Analysis", type="primary", use_container_width=True):
            st.session_state.analysis_running = True
            
            with st.spinner("Running analysis..."):
                results = run_analysis(
                    config, 
                    ticker, 
                    start_date.strftime("%Y-%m-%d"), 
                    end_date.strftime("%Y-%m-%d")
                )
                
                if results:
                    st.session_state.analysis_results = results
                    st.success("✅ Analysis completed successfully!")
                else:
                    st.error("❌ Analysis failed. Please check the parameters and try again.")
                
                st.session_state.analysis_running = False
    
    # Display results if available
    if st.session_state.analysis_results:
        st.markdown("---")
        display_results(st.session_state.analysis_results)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; font-size: 0.9em;'>
        Enhanced Stock Analyzer v2.0 | Built with Streamlit, Plotly, and Python<br>
        Professional trading strategy analysis and backtesting platform
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
