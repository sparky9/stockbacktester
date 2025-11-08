#!/usr/bin/env python3
"""
Enhanced Stock Analyzer - Comprehensive Command Line Interface
Configurable trading system that can test 1000+ rule combinations

Features:
- Interactive configuration wizard
- Batch processing of multiple strategies
- Flexible parameter ranges and indicator selection
- Comprehensive reporting and analysis
- Configuration file management
- Progress tracking and parallel processing

Usage:
    python enhanced_stock_analyzer_cli.py --wizard          # Interactive setup
    python enhanced_stock_analyzer_cli.py AAPL 2023-01-01 2023-12-31 --strategies 1000
    python enhanced_stock_analyzer_cli.py --config my_config.yaml --batch symbols.txt

Author: Enhanced Stock Analyzer
"""

import argparse
import sys
import os
import yaml
import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import time
from dataclasses import asdict
import inquirer
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.text import Text
from rich import print as rprint
import yfinance as yf

# Import our custom modules
from enhanced_rule_generator import StrategyGenerator, StrategyExporter
from enhanced_technical_indicators import EnhancedIndicatorLibrary
from advanced_stock_analyzer_enhanced import (
    ComprehensiveBacktestEngine, 
    EnhancedVisualization,
    AdaptiveTimeframeManager
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

console = Console()

class ConfigurationWizard:
    """Interactive configuration wizard for setting up trading parameters"""
    
    def __init__(self):
        self.config = {}
    
    def run_wizard(self) -> Dict[str, Any]:
        """Run the interactive configuration wizard"""
        console.print(Panel.fit("🧙 Enhanced Stock Analyzer Configuration Wizard", style="bold blue"))
        
        # Basic settings
        self._configure_basic_settings()
        
        # Technical indicators
        self._configure_indicators()
        
        # Strategy generation
        self._configure_strategy_generation()
        
        # Backtesting parameters
        self._configure_backtesting()
        
        # Output settings
        self._configure_output()
        
        # Save configuration
        self._save_configuration()
        
        return self.config
    
    def _configure_basic_settings(self):
        """Configure basic analysis settings"""
        console.print("\n[bold]Basic Settings[/bold]")
        
        questions = [
            inquirer.List('analysis_mode',
                         message="What type of analysis do you want to run?",
                         choices=['comprehensive', 'quick_test', 'custom'],
                         default='comprehensive'),
            
            inquirer.Text('max_strategies',
                         message="Maximum number of strategies to test (1-5000)",
                         default='1000',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 5000),
            
            inquirer.List('parallel_processing',
                         message="Enable parallel processing?",
                         choices=['yes', 'no'],
                         default='yes'),
            
            inquirer.Text('max_workers',
                         message="Number of CPU cores to use (1-16)",
                         default='4',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 16),
        ]
        
        answers = inquirer.prompt(questions)
        
        self.config['execution'] = {
            'analysis_mode': answers['analysis_mode'],
            'max_strategies': int(answers['max_strategies']),
            'parallel_processing': answers['parallel_processing'] == 'yes',
            'max_workers': int(answers['max_workers']),
            'progress_updates': True,
            'log_level': 'INFO'
        }
    
    def _configure_indicators(self):
        """Configure technical indicators"""
        console.print("\n[bold]Technical Indicators[/bold]")
        
        available_indicators = [
            'sma', 'ema', 'dema', 'wma',
            'rsi', 'stochastic', 'williams_r', 'cci',
            'macd', 'adx', 'parabolic_sar',
            'bollinger_bands', 'atr', 'keltner_channels',
            'cmf', 'obv', 'vwap', 'ad_line'
        ]
        
        questions = [
            inquirer.Checkbox('selected_indicators',
                             message="Select technical indicators to use (space to select, enter to confirm)",
                             choices=available_indicators,
                             default=['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'atr', 'cmf']),
        ]
        
        answers = inquirer.prompt(questions)
        
        # Configure parameters for selected indicators
        self.config['technical_indicators'] = {}
        
        for indicator in answers['selected_indicators']:
            self.config['technical_indicators'][indicator] = {
                'enabled': True,
                'parameter_ranges': self._get_default_parameter_ranges(indicator)
            }
    
    def _configure_strategy_generation(self):
        """Configure strategy generation settings"""
        console.print("\n[bold]Strategy Generation[/bold]")
        
        questions = [
            inquirer.List('generation_method',
                         message="Strategy generation method",
                         choices=['comprehensive', 'random', 'template_based', 'mixed'],
                         default='mixed'),
            
            inquirer.Text('min_entry_conditions',
                         message="Minimum entry conditions per strategy",
                         default='1',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 5),
            
            inquirer.Text('max_entry_conditions',
                         message="Maximum entry conditions per strategy",
                         default='3',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 5),
            
            inquirer.Text('min_exit_conditions',
                         message="Minimum exit conditions per strategy",
                         default='1',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 3),
            
            inquirer.Text('max_exit_conditions',
                         message="Maximum exit conditions per strategy",
                         default='2',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 3),
        ]
        
        answers = inquirer.prompt(questions)
        
        self.config['rule_generation'] = {
            'max_combinations': self.config['execution']['max_strategies'],
            'generation_method': answers['generation_method'],
            'entry_rules': {
                'min_conditions': int(answers['min_entry_conditions']),
                'max_conditions': int(answers['max_entry_conditions'])
            },
            'exit_rules': {
                'min_conditions': int(answers['min_exit_conditions']),
                'max_conditions': int(answers['max_exit_conditions'])
            },
            'logical_operators': ['AND', 'OR'],
            'random_seed': 42
        }
    
    def _configure_backtesting(self):
        """Configure backtesting parameters"""
        console.print("\n[bold]Backtesting Parameters[/bold]")
        
        questions = [
            inquirer.Text('initial_capital',
                         message="Initial capital ($)",
                         default='10000',
                         validate=lambda _, x: x.replace('.', '').isdigit() and float(x) > 0),
            
            inquirer.Text('commission',
                         message="Commission rate (0.001 = 0.1%)",
                         default='0.001',
                         validate=lambda _, x: x.replace('.', '').isdigit() and 0 <= float(x) <= 0.1),
            
            inquirer.List('position_sizing',
                         message="Position sizing method",
                         choices=['fixed_percentage', 'fixed_amount', 'risk_based'],
                         default='fixed_percentage'),
            
            inquirer.Text('position_percentage',
                         message="Position size (% of capital, 0.95 = 95%)",
                         default='0.95',
                         validate=lambda _, x: x.replace('.', '').isdigit() and 0 < float(x) <= 1),
            
            inquirer.Text('stop_loss_atr',
                         message="Stop loss (ATR multiplier, 2.0 = 2x ATR)",
                         default='2.0',
                         validate=lambda _, x: x.replace('.', '').isdigit() and float(x) > 0),
        ]
        
        answers = inquirer.prompt(questions)
        
        self.config['backtesting'] = {
            'initial_capital': float(answers['initial_capital']),
            'commission': float(answers['commission']),
            'position_sizing': {
                'method': answers['position_sizing'],
                'percentage': float(answers['position_percentage'])
            },
            'risk_management': {
                'stop_loss_atr_multiple': float(answers['stop_loss_atr']),
                'max_portfolio_risk': 0.02
            },
            'performance_filters': {
                'min_trades': 5,
                'min_win_rate': 0.30,
                'min_profit_factor': 1.0,
                'max_drawdown': 0.30
            }
        }
    
    def _configure_output(self):
        """Configure output and reporting settings"""
        console.print("\n[bold]Output Settings[/bold]")
        
        questions = [
            inquirer.Checkbox('output_formats',
                             message="Select output formats",
                             choices=['csv', 'json', 'html', 'excel'],
                             default=['csv', 'html']),
            
            inquirer.List('generate_charts',
                         message="Generate charts for top strategies?",
                         choices=['yes', 'no'],
                         default='yes'),
            
            inquirer.Text('top_strategies_charts',
                         message="Number of top strategies to chart",
                         default='10',
                         validate=lambda _, x: x.isdigit() and 1 <= int(x) <= 50),
            
            inquirer.List('detailed_reports',
                         message="Generate detailed performance reports?",
                         choices=['yes', 'no'],
                         default='yes'),
        ]
        
        answers = inquirer.prompt(questions)
        
        self.config['output'] = {
            'save_results': True,
            'output_formats': answers['output_formats'],
            'generate_charts': answers['generate_charts'] == 'yes',
            'top_strategies_charts': int(answers['top_strategies_charts']),
            'detailed_reports': answers['detailed_reports'] == 'yes',
            'include_trade_list': True,
            'include_monthly_breakdown': True,
            'ranking_criteria': {
                'primary': 'risk_adjusted_return',
                'secondary': 'max_drawdown',
                'tertiary': 'win_rate'
            }
        }
    
    def _save_configuration(self):
        """Save configuration to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"trading_config_{timestamp}.yaml"
        
        with open(filename, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False, indent=2)
        
        console.print(f"\n✅ Configuration saved to: [bold green]{filename}[/bold green]")
        
        # Ask if user wants to run analysis now
        run_now = inquirer.list_input(
            "Run analysis now with this configuration?",
            choices=['yes', 'no'],
            default='yes'
        )
        
        if run_now == 'yes':
            self.config['_run_immediately'] = True
            self.config['_config_file'] = filename
    
    def _get_default_parameter_ranges(self, indicator: str) -> Dict[str, List]:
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

class EnhancedStockAnalyzerCLI:
    """Main CLI application class"""
    
    def __init__(self):
        self.config = {}
        self.results_dir = Path("./results")
        self.results_dir.mkdir(exist_ok=True)
        
    def run(self, args: argparse.Namespace):
        """Main execution method"""
        
        if args.wizard:
            wizard = ConfigurationWizard()
            self.config = wizard.run_wizard()
            
            if self.config.get('_run_immediately'):
                # Get additional parameters for immediate run
                if not args.ticker:
                    args.ticker = input("Enter ticker symbol: ").upper()
                if not args.start_date:
                    args.start_date = input("Enter start date (YYYY-MM-DD): ")
                if not args.end_date:
                    args.end_date = input("Enter end date (YYYY-MM-DD): ")
                
                return self._run_analysis(args.ticker, args.start_date, args.end_date)
            else:
                console.print("Configuration saved. Run analysis using the generated config file.")
                return
        
        # Load configuration
        if args.config:
            self._load_config(args.config)
        else:
            self._load_default_config()
        
        # Override config with command line arguments
        self._apply_cli_overrides(args)
        
        # Run analysis
        if args.batch:
            return self._run_batch_analysis(args.batch, args.start_date, args.end_date)
        elif args.ticker:
            return self._run_analysis(args.ticker, args.start_date, args.end_date)
        else:
            console.print("[red]Error: No ticker or batch file specified[/red]")
            return False
    
    def _load_config(self, config_file: str):
        """Load configuration from file"""
        try:
            with open(config_file, 'r') as f:
                self.config = yaml.safe_load(f)
            console.print(f"✅ Loaded configuration from: {config_file}")
        except Exception as e:
            console.print(f"[red]Error loading config file {config_file}: {e}[/red]")
            self._load_default_config()
    
    def _load_default_config(self):
        """Load default configuration"""
        try:
            with open('/home/ubuntu/config_system_design.yaml', 'r') as f:
                self.config = yaml.safe_load(f)
            console.print("✅ Loaded default configuration")
        except Exception as e:
            console.print(f"[yellow]Warning: Could not load default config: {e}[/yellow]")
            self.config = self._get_minimal_config()
    
    def _get_minimal_config(self) -> Dict[str, Any]:
        """Get minimal working configuration"""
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
                'commission': 0.001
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
    
    def _apply_cli_overrides(self, args: argparse.Namespace):
        """Apply command line argument overrides to config"""
        
        if args.strategies:
            self.config.setdefault('rule_generation', {})['max_combinations'] = args.strategies
        
        if args.capital:
            self.config.setdefault('backtesting', {})['initial_capital'] = args.capital
        
        if args.workers:
            self.config.setdefault('execution', {})['max_workers'] = args.workers
        
        if args.no_charts:
            self.config.setdefault('output', {})['generate_charts'] = False
        
        if args.output_dir:
            self.results_dir = Path(args.output_dir)
            self.results_dir.mkdir(exist_ok=True)
    
    def _run_analysis(self, ticker: str, start_date: str, end_date: str) -> bool:
        """Run analysis for a single ticker"""
        
        console.print(f"\n🚀 [bold]Starting Enhanced Stock Analysis[/bold]")
        console.print(f"📊 Ticker: {ticker}")
        console.print(f"📅 Date Range: {start_date} to {end_date}")
        console.print(f"🎯 Max Strategies: {self.config.get('rule_generation', {}).get('max_combinations', 100)}")
        
        try:
            # Validate dates
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            
            if start_dt >= end_dt:
                console.print("[red]Error: Start date must be before end date[/red]")
                return False
            
            # Initialize components
            console.print("\n📋 Initializing analysis components...")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                transient=True,
            ) as progress:
                
                # Generate strategies
                task1 = progress.add_task("Generating trading strategies...", total=None)
                generator = StrategyGenerator(self.config)
                strategies = generator.generate_strategies(method='comprehensive')
                progress.update(task1, completed=True)
                
                if not strategies:
                    console.print("[red]No valid strategies generated![/red]")
                    return False
                
                console.print(f"✅ Generated {len(strategies)} unique strategies")
                
                # Initialize data and indicators
                task2 = progress.add_task("Fetching market data and calculating indicators...", total=None)
                
                # Get market data
                timeframe_manager = AdaptiveTimeframeManager(ticker)
                data, timeframe = timeframe_manager.fetch_adaptive_data(start_date, end_date)
                
                if data.empty:
                    console.print(f"[red]No market data available for {ticker}[/red]")
                    return False
                
                progress.update(task2, completed=True)
                console.print(f"✅ Fetched {len(data)} {timeframe} candles")
            
            # Run backtests
            console.print(f"\n🔬 [bold]Running Backtests[/bold]")
            results = self._run_backtests(strategies, data, ticker, timeframe)
            
            if not results:
                console.print("[red]No successful backtests completed[/red]")
                return False
            
            # Analyze and report results
            console.print(f"\n📊 [bold]Analyzing Results[/bold]")
            self._analyze_and_report_results(results, ticker, start_date, end_date)
            
            return True
            
        except Exception as e:
            console.print(f"[red]Error during analysis: {e}[/red]")
            logger.exception("Analysis error")
            return False
    
    def _run_backtests(self, strategies: List, data: pd.DataFrame, ticker: str, timeframe: str) -> List[Dict]:
        """Run backtests for all strategies"""
        
        results = []
        initial_capital = self.config.get('backtesting', {}).get('initial_capital', 10000)
        commission = self.config.get('backtesting', {}).get('commission', 0.001)
        
        # Progress tracking
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("({task.completed}/{task.total})"),
            TimeElapsedColumn(),
        ) as progress:
            
            task = progress.add_task(f"Testing strategies", total=len(strategies))
            
            if self.config.get('execution', {}).get('parallel_processing', False):
                # Parallel execution
                max_workers = self.config.get('execution', {}).get('max_workers', 2)
                
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    # Submit all tasks
                    future_to_strategy = {
                        executor.submit(self._backtest_strategy, strategy, data, initial_capital, commission): strategy
                        for strategy in strategies
                    }
                    
                    # Collect results
                    for future in as_completed(future_to_strategy):
                        strategy = future_to_strategy[future]
                        try:
                            result = future.result()
                            if result and result['metrics']['total_trades'] > 0:
                                result.update({
                                    'ticker': ticker,
                                    'timeframe': timeframe,
                                    'strategy_info': strategy
                                })
                                results.append(result)
                        except Exception as e:
                            logger.warning(f"Strategy {strategy.strategy_id} failed: {e}")
                        
                        progress.update(task, advance=1)
            
            else:
                # Sequential execution
                for strategy in strategies:
                    try:
                        result = self._backtest_strategy(strategy, data, initial_capital, commission)
                        if result and result['metrics']['total_trades'] > 0:
                            result.update({
                                'ticker': ticker,
                                'timeframe': timeframe,
                                'strategy_info': strategy
                            })
                            results.append(result)
                    except Exception as e:
                        logger.warning(f"Strategy {strategy.strategy_id} failed: {e}")
                    
                    progress.update(task, advance=1)
        
        # Filter results based on performance criteria
        filtered_results = self._filter_results(results)
        
        console.print(f"✅ Completed {len(results)} successful backtests")
        console.print(f"🎯 {len(filtered_results)} strategies passed performance filters")
        
        return filtered_results
    
    def _backtest_strategy(self, strategy, data: pd.DataFrame, initial_capital: float, 
                          commission: float) -> Optional[Dict]:
        """Run backtest for a single strategy"""
        
        try:
            # Apply strategy rules to generate signals
            from enhanced_rule_generator import SmartRuleEngine
            
            # Create a simple rule engine for this specific strategy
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
            
            return {
                'strategy_id': strategy.strategy_id,
                'strategy_name': strategy.name,
                'description': strategy.description,
                'data': data_with_signals,
                'portfolio': portfolio,
                'metrics': metrics,
                'complexity_score': strategy.complexity_score
            }
            
        except Exception as e:
            logger.warning(f"Backtest failed for {strategy.strategy_id}: {e}")
            return None
    
    def _filter_results(self, results: List[Dict]) -> List[Dict]:
        """Filter results based on performance criteria"""
        
        filters = self.config.get('backtesting', {}).get('performance_filters', {})
        min_trades = filters.get('min_trades', 5)
        min_win_rate = filters.get('min_win_rate', 0.30)
        min_profit_factor = filters.get('min_profit_factor', 1.0)
        max_drawdown = filters.get('max_drawdown', 0.30)
        
        filtered = []
        
        for result in results:
            metrics = result['metrics']
            
            # Apply filters
            if (metrics['total_trades'] >= min_trades and
                metrics['win_rate'] >= min_win_rate * 100 and
                metrics['profit_factor'] >= min_profit_factor and
                abs(metrics['max_drawdown']) <= max_drawdown * 100):
                
                filtered.append(result)
        
        return filtered
    
    def _analyze_and_report_results(self, results: List[Dict], ticker: str, 
                                   start_date: str, end_date: str):
        """Analyze and report results"""
        
        if not results:
            console.print("[yellow]No results to analyze[/yellow]")
            return
        
        # Sort by performance metric
        ranking_criteria = self.config.get('output', {}).get('ranking_criteria', {})
        primary_metric = ranking_criteria.get('primary', 'total_return')
        
        # Sort results
        if primary_metric == 'risk_adjusted_return':
            # Custom risk-adjusted return calculation
            for result in results:
                m = result['metrics']
                risk_adj_return = m['total_return'] / (abs(m['max_drawdown']) + 1)
                result['risk_adjusted_return'] = risk_adj_return
            
            results.sort(key=lambda x: x['risk_adjusted_return'], reverse=True)
        else:
            results.sort(key=lambda x: x['metrics'].get(primary_metric, 0), reverse=True)
        
        # Display top results
        self._display_results_table(results[:20], ticker)  # Top 20
        
        # Generate detailed reports
        if self.config.get('output', {}).get('detailed_reports', True):
            self._generate_detailed_reports(results, ticker, start_date, end_date)
        
        # Generate charts
        if self.config.get('output', {}).get('generate_charts', True):
            self._generate_charts(results, ticker)
    
    def _display_results_table(self, results: List[Dict], ticker: str):
        """Display results in a formatted table"""
        
        console.print(f"\n🏆 [bold]Top Performing Strategies for {ticker}[/bold]")
        
        table = Table(title=f"Strategy Performance Summary", show_header=True, header_style="bold magenta")
        table.add_column("Rank", style="dim", width=6)
        table.add_column("Strategy", style="bold", width=25)
        table.add_column("Return %", justify="right", width=10)
        table.add_column("Sharpe", justify="right", width=8)
        table.add_column("Win Rate %", justify="right", width=10)
        table.add_column("Max DD %", justify="right", width=10)
        table.add_column("Trades", justify="right", width=8)
        table.add_column("Profit Factor", justify="right", width=12)
        
        for i, result in enumerate(results[:15], 1):  # Top 15
            metrics = result['metrics']
            
            # Color coding for returns
            return_color = "green" if metrics['total_return'] > 0 else "red"
            win_rate_color = "green" if metrics['win_rate'] > 50 else "yellow" if metrics['win_rate'] > 40 else "red"
            
            table.add_row(
                str(i),
                result['strategy_name'][:22] + "..." if len(result['strategy_name']) > 25 else result['strategy_name'],
                f"[{return_color}]{metrics['total_return']:.1f}[/{return_color}]",
                f"{metrics['sharpe_ratio']:.2f}",
                f"[{win_rate_color}]{metrics['win_rate']:.1f}[/{win_rate_color}]",
                f"{metrics['max_drawdown']:.1f}",
                str(metrics['total_trades']),
                f"{metrics['profit_factor']:.2f}"
            )
        
        console.print(table)
        
        # Summary statistics
        if results:
            best_return = max(r['metrics']['total_return'] for r in results)
            best_sharpe = max(r['metrics']['sharpe_ratio'] for r in results)
            avg_win_rate = np.mean([r['metrics']['win_rate'] for r in results])
            
            console.print(f"\n📈 [bold]Summary Statistics:[/bold]")
            console.print(f"   Best Return: {best_return:.1f}%")
            console.print(f"   Best Sharpe Ratio: {best_sharpe:.2f}")
            console.print(f"   Average Win Rate: {avg_win_rate:.1f}%")
            console.print(f"   Strategies Tested: {len(results)}")
    
    def _generate_detailed_reports(self, results: List[Dict], ticker: str, 
                                  start_date: str, end_date: str):
        """Generate detailed reports in multiple formats"""
        
        console.print("\n📝 Generating detailed reports...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Summary report
        summary_data = []
        for i, result in enumerate(results, 1):
            metrics = result['metrics']
            summary_data.append({
                'rank': i,
                'strategy_id': result['strategy_id'],
                'strategy_name': result['strategy_name'],
                'description': result['description'],
                'total_return': metrics['total_return'],
                'annualized_return': metrics['annualized_return'],
                'sharpe_ratio': metrics['sharpe_ratio'],
                'win_rate': metrics['win_rate'],
                'profit_factor': metrics['profit_factor'],
                'max_drawdown': metrics['max_drawdown'],
                'total_trades': metrics['total_trades'],
                'avg_holding_period': metrics['avg_holding_period'],
                'complexity_score': result.get('complexity_score', 0)
            })
        
        # Save to different formats
        output_formats = self.config.get('output', {}).get('output_formats', ['csv'])
        base_filename = self.results_dir / f"{ticker}_strategy_results_{timestamp}"
        
        df_summary = pd.DataFrame(summary_data)
        
        if 'csv' in output_formats:
            df_summary.to_csv(f"{base_filename}.csv", index=False)
        
        if 'json' in output_formats:
            with open(f"{base_filename}.json", 'w') as f:
                json.dump([result['metrics'] for result in results], f, indent=2, default=str)
        
        if 'excel' in output_formats:
            with pd.ExcelWriter(f"{base_filename}.xlsx", engine='openpyxl') as writer:
                df_summary.to_excel(writer, sheet_name='Summary', index=False)
                
                # Add detailed trades for top 10 strategies
                for i, result in enumerate(results[:10]):
                    if result['metrics']['trades']:
                        trades_df = pd.DataFrame(result['metrics']['trades'])
                        trades_df.to_excel(writer, sheet_name=f'Trades_Rank_{i+1}', index=False)
        
        console.print(f"✅ Reports saved with base name: {base_filename}")
    
    def _generate_charts(self, results: List[Dict], ticker: str):
        """Generate charts for top strategies"""
        
        top_n = self.config.get('output', {}).get('top_strategies_charts', 10)
        console.print(f"\n📊 Generating charts for top {top_n} strategies...")
        
        chart_files = []
        
        with Progress() as progress:
            task = progress.add_task("Generating charts...", total=min(top_n, len(results)))
            
            for i, result in enumerate(results[:top_n]):
                try:
                    # Use the enhanced visualization from the original system
                    timeframe_manager = AdaptiveTimeframeManager(ticker)
                    visualization = EnhancedVisualization(timeframe_manager)
                    
                    fig = visualization.create_comprehensive_chart(
                        result['data'], 
                        result['portfolio'], 
                        result['metrics'],
                        result.get('timeframe', '1d'),
                        result['strategy_name']
                    )
                    
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = self.results_dir / f"{ticker}_rank_{i+1}_{result['strategy_id']}_{timestamp}.html"
                    
                    fig.write_html(str(filename), include_plotlyjs='cdn')
                    chart_files.append(str(filename))
                    
                except Exception as e:
                    logger.warning(f"Could not generate chart for rank {i+1}: {e}")
                
                progress.update(task, advance=1)
        
        console.print(f"✅ Generated {len(chart_files)} charts")
        
        # Create summary chart
        try:
            self._create_summary_chart(results[:20], ticker)
        except Exception as e:
            logger.warning(f"Could not create summary chart: {e}")
    
    def _create_summary_chart(self, results: List[Dict], ticker: str):
        """Create summary performance chart"""
        
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Total Return (%)', 'Win Rate (%)', 'Sharpe Ratio', 'Max Drawdown (%)'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        strategy_names = [f"Rank {i+1}" for i in range(len(results))]
        returns = [r['metrics']['total_return'] for r in results]
        win_rates = [r['metrics']['win_rate'] for r in results]
        sharpe_ratios = [r['metrics']['sharpe_ratio'] for r in results]
        max_drawdowns = [abs(r['metrics']['max_drawdown']) for r in results]
        
        # Total Return
        fig.add_trace(
            go.Bar(x=strategy_names, y=returns, name='Return %', marker_color='green'),
            row=1, col=1
        )
        
        # Win Rate
        fig.add_trace(
            go.Bar(x=strategy_names, y=win_rates, name='Win Rate %', marker_color='blue'),
            row=1, col=2
        )
        
        # Sharpe Ratio
        fig.add_trace(
            go.Bar(x=strategy_names, y=sharpe_ratios, name='Sharpe Ratio', marker_color='orange'),
            row=2, col=1
        )
        
        # Max Drawdown
        fig.add_trace(
            go.Bar(x=strategy_names, y=max_drawdowns, name='Max Drawdown %', marker_color='red'),
            row=2, col=2
        )
        
        fig.update_layout(
            title=f'{ticker} - Strategy Performance Summary',
            height=800,
            showlegend=False
        )
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = self.results_dir / f"{ticker}_performance_summary_{timestamp}.html"
        
        fig.write_html(str(filename), include_plotlyjs='cdn')
        console.print(f"✅ Summary chart saved: {filename}")
    
    def _run_batch_analysis(self, batch_file: str, start_date: str, end_date: str) -> bool:
        """Run analysis for multiple tickers from batch file"""
        
        console.print(f"🚀 [bold]Starting Batch Analysis[/bold]")
        
        try:
            # Read ticker symbols
            with open(batch_file, 'r') as f:
                tickers = [line.strip().upper() for line in f if line.strip()]
            
            if not tickers:
                console.print("[red]No tickers found in batch file[/red]")
                return False
            
            console.print(f"📊 Processing {len(tickers)} tickers: {', '.join(tickers)}")
            
            batch_results = {}
            
            for i, ticker in enumerate(tickers, 1):
                console.print(f"\n[bold]Processing {ticker} ({i}/{len(tickers)})[/bold]")
                
                try:
                    success = self._run_analysis(ticker, start_date, end_date)
                    batch_results[ticker] = success
                    
                    if success:
                        console.print(f"✅ {ticker} analysis completed")
                    else:
                        console.print(f"❌ {ticker} analysis failed")
                        
                except Exception as e:
                    console.print(f"❌ {ticker} analysis error: {e}")
                    batch_results[ticker] = False
            
            # Summary
            successful = sum(batch_results.values())
            console.print(f"\n📊 [bold]Batch Analysis Summary:[/bold]")
            console.print(f"   Total Tickers: {len(tickers)}")
            console.print(f"   Successful: {successful}")
            console.print(f"   Failed: {len(tickers) - successful}")
            
            return successful > 0
            
        except Exception as e:
            console.print(f"[red]Batch analysis error: {e}[/red]")
            return False

def create_argument_parser() -> argparse.ArgumentParser:
    """Create command line argument parser"""
    
    parser = argparse.ArgumentParser(
        description='Enhanced Stock Analyzer - Test 1000+ trading strategies',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive configuration wizard
  python enhanced_stock_analyzer_cli.py --wizard
  
  # Quick analysis with defaults
  python enhanced_stock_analyzer_cli.py AAPL 2023-01-01 2023-12-31
  
  # Custom configuration
  python enhanced_stock_analyzer_cli.py TSLA 2023-01-01 2023-12-31 --strategies 2000 --capital 50000
  
  # Batch processing
  python enhanced_stock_analyzer_cli.py --batch symbols.txt 2023-01-01 2023-12-31
  
  # Use custom config file
  python enhanced_stock_analyzer_cli.py --config my_config.yaml GOOGL 2023-01-01 2023-12-31
        """
    )
    
    # Wizard mode
    parser.add_argument('--wizard', action='store_true',
                       help='Run interactive configuration wizard')
    
    # Basic arguments
    parser.add_argument('ticker', nargs='?', type=str,
                       help='Stock ticker symbol (e.g., AAPL)')
    parser.add_argument('start_date', nargs='?', type=str,
                       help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', nargs='?', type=str,
                       help='End date (YYYY-MM-DD)')
    
    # Configuration
    parser.add_argument('--config', '-c', type=str,
                       help='Configuration file (YAML format)')
    
    # Strategy generation
    parser.add_argument('--strategies', '-s', type=int, default=None,
                       help='Number of strategies to test (default: 1000)')
    
    # Backtesting parameters
    parser.add_argument('--capital', type=float, default=None,
                       help='Initial capital (default: $10,000)')
    
    # Execution
    parser.add_argument('--workers', '-w', type=int, default=None,
                       help='Number of parallel workers (default: 4)')
    parser.add_argument('--no-parallel', action='store_true',
                       help='Disable parallel processing')
    
    # Output
    parser.add_argument('--output-dir', '-o', type=str, default='./results',
                       help='Output directory (default: ./results)')
    parser.add_argument('--no-charts', action='store_true',
                       help='Skip chart generation')
    
    # Batch processing
    parser.add_argument('--batch', '-b', type=str,
                       help='Batch file with ticker symbols (one per line)')
    
    # Logging
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    parser.add_argument('--quiet', '-q', action='store_true',
                       help='Suppress progress output')
    
    return parser

def main():
    """Main entry point"""
    
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # Configure logging
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    elif args.quiet:
        logging.getLogger().setLevel(logging.ERROR)
    
    # Validate arguments
    if not args.wizard and not args.batch and not args.ticker:
        console.print("[red]Error: Must specify ticker, use --batch, or run --wizard[/red]")
        parser.print_help()
        sys.exit(1)
    
    if not args.wizard and not args.batch and (not args.start_date or not args.end_date):
        console.print("[red]Error: Start date and end date required[/red]")
        parser.print_help()
        sys.exit(1)
    
    # Run CLI
    try:
        cli = EnhancedStockAnalyzerCLI()
        success = cli.run(args)
        
        if success:
            console.print("\n🎉 [bold green]Analysis completed successfully![/bold green]")
            sys.exit(0)
        else:
            console.print("\n❌ [bold red]Analysis failed[/bold red]")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print("\n⏹️ Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n💥 [bold red]Unexpected error: {e}[/bold red]")
        logger.exception("Unexpected error")
        sys.exit(1)

if __name__ == "__main__":
    main()
