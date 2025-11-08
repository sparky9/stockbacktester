#!/usr/bin/env python3
"""
Detailed Performance Analyzer
Advanced analysis of trading rule performance and parameter sensitivity

This system provides deep insights into:
1. Which specific entry/exit rules perform best
2. Parameter sensitivity analysis across all indicators  
3. Rule combination effectiveness analysis
4. Market condition performance breakdown
5. Statistical significance testing
6. Performance attribution and ranking
7. Interactive reports and visualizations

Author: Enhanced Stock Analyzer
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Any, Tuple, Optional
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict
import logging
from collections import defaultdict, Counter
from scipy import stats
import itertools
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import warnings

warnings.filterwarnings('ignore')
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class RulePerformanceMetrics:
    """Performance metrics for individual trading rules"""
    rule_name: str
    rule_type: str  # 'entry' or 'exit'
    usage_count: int
    success_rate: float
    avg_return_contribution: float
    avg_sharpe_contribution: float
    avg_win_rate_contribution: float
    parameter_variations: Dict[str, Any]
    best_parameters: Dict[str, Any]
    market_condition_performance: Dict[str, float]
    statistical_significance: float
    confidence_interval: Tuple[float, float]

@dataclass
class ParameterSensitivityResult:
    """Results of parameter sensitivity analysis"""
    indicator_name: str
    parameter_name: str
    parameter_values: List[Any]
    performance_metrics: List[float]
    optimal_value: Any
    sensitivity_score: float
    performance_range: Tuple[float, float]
    stability_score: float

@dataclass
class RuleCombinationAnalysis:
    """Analysis of rule combination effectiveness"""
    combination_signature: str
    rules: List[str]
    usage_count: int
    avg_performance: float
    best_performance: float
    worst_performance: float
    consistency_score: float
    synergy_score: float

class DetailedPerformanceAnalyzer:
    """Comprehensive performance analysis engine"""
    
    def __init__(self, results: List[Dict], config: Dict[str, Any]):
        """
        Initialize with strategy results and configuration
        
        Args:
            results: List of strategy backtest results
            config: System configuration dictionary
        """
        self.results = results
        self.config = config
        self.rule_performance = {}
        self.parameter_sensitivity = {}
        self.combination_analysis = {}
        self.market_conditions = {}
        
        # Initialize analysis
        self._analyze_all_components()
    
    def _analyze_all_components(self):
        """Run all analysis components"""
        logger.info("Starting comprehensive performance analysis...")
        
        # Core analyses
        self._analyze_individual_rules()
        self._analyze_parameter_sensitivity()
        self._analyze_rule_combinations()
        self._analyze_market_conditions()
        self._perform_statistical_tests()
        
        logger.info("Performance analysis completed")
    
    def _analyze_individual_rules(self):
        """Analyze performance of individual trading rules"""
        logger.info("Analyzing individual rule performance...")
        
        rule_stats = defaultdict(lambda: {
            'usage_count': 0,
            'total_return': [],
            'sharpe_ratios': [],
            'win_rates': [],
            'max_drawdowns': [],
            'parameter_sets': [],
            'market_conditions': defaultdict(list)
        })
        
        # Collect statistics for each rule
        for result in self.results:
            if 'strategy_info' not in result:
                continue
                
            strategy_info = result['strategy_info']
            metrics = result['metrics']
            
            # Process entry rules
            for condition in strategy_info.entry_conditions:
                rule_name = condition.rule_name
                rule_stats[f"entry_{rule_name}"]['usage_count'] += 1
                rule_stats[f"entry_{rule_name}"]['total_return'].append(metrics['total_return'])
                rule_stats[f"entry_{rule_name}"]['sharpe_ratios'].append(metrics['sharpe_ratio'])
                rule_stats[f"entry_{rule_name}"]['win_rates'].append(metrics['win_rate'])
                rule_stats[f"entry_{rule_name}"]['max_drawdowns'].append(metrics['max_drawdown'])
                rule_stats[f"entry_{rule_name}"]['parameter_sets'].append(condition.parameters)
                
                # Market condition analysis (simplified)
                market_condition = self._classify_market_condition(result)
                rule_stats[f"entry_{rule_name}"]['market_conditions'][market_condition].append(
                    metrics['total_return']
                )
            
            # Process exit rules
            for condition in strategy_info.exit_conditions:
                rule_name = condition.rule_name
                rule_stats[f"exit_{rule_name}"]['usage_count'] += 1
                rule_stats[f"exit_{rule_name}"]['total_return'].append(metrics['total_return'])
                rule_stats[f"exit_{rule_name}"]['sharpe_ratios'].append(metrics['sharpe_ratio'])
                rule_stats[f"exit_{rule_name}"]['win_rates'].append(metrics['win_rate'])
                rule_stats[f"exit_{rule_name}"]['max_drawdowns'].append(metrics['max_drawdown'])
                rule_stats[f"exit_{rule_name}"]['parameter_sets'].append(condition.parameters)
                
                market_condition = self._classify_market_condition(result)
                rule_stats[f"exit_{rule_name}"]['market_conditions'][market_condition].append(
                    metrics['total_return']
                )
        
        # Calculate performance metrics for each rule
        for rule_key, stats in rule_stats.items():
            if stats['usage_count'] < 3:  # Skip rules with insufficient data
                continue
                
            rule_type = rule_key.split('_')[0]
            rule_name = '_'.join(rule_key.split('_')[1:])
            
            # Calculate averages and statistics
            returns = np.array(stats['total_return'])
            sharpe_ratios = np.array(stats['sharpe_ratios'])
            win_rates = np.array(stats['win_rates'])
            
            # Success rate (percentage of positive return strategies)
            success_rate = (returns > 0).mean() * 100
            
            # Statistical significance test
            t_stat, p_value = stats.ttest_1samp(returns, 0)
            
            # Confidence interval
            confidence_interval = stats.t.interval(
                0.95, len(returns)-1, loc=np.mean(returns), scale=stats.sem(returns)
            )
            
            # Market condition performance
            market_perf = {}
            for condition, condition_returns in stats['market_conditions'].items():
                if condition_returns:
                    market_perf[condition] = np.mean(condition_returns)
            
            # Parameter analysis
            best_params = self._find_best_parameters(stats['parameter_sets'], returns)
            param_variations = self._analyze_parameter_variations(stats['parameter_sets'])
            
            self.rule_performance[rule_key] = RulePerformanceMetrics(
                rule_name=rule_name,
                rule_type=rule_type,
                usage_count=stats['usage_count'],
                success_rate=success_rate,
                avg_return_contribution=np.mean(returns),
                avg_sharpe_contribution=np.mean(sharpe_ratios),
                avg_win_rate_contribution=np.mean(win_rates),
                parameter_variations=param_variations,
                best_parameters=best_params,
                market_condition_performance=market_perf,
                statistical_significance=p_value,
                confidence_interval=confidence_interval
            )
        
        logger.info(f"Analyzed {len(self.rule_performance)} individual rules")
    
    def _analyze_parameter_sensitivity(self):
        """Analyze sensitivity of performance to parameter changes"""
        logger.info("Analyzing parameter sensitivity...")
        
        # Group results by indicator and parameter combinations
        indicator_params = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        
        for result in self.results:
            if 'strategy_info' not in result:
                continue
                
            strategy_info = result['strategy_info']
            metrics = result['metrics']
            
            # Extract parameters from all conditions
            all_params = {}
            for condition in strategy_info.entry_conditions + strategy_info.exit_conditions:
                all_params.update(condition.parameters)
            
            # Group by parameter types
            for param_name, param_value in all_params.items():
                # Determine indicator from parameter name
                indicator = self._map_parameter_to_indicator(param_name)
                indicator_params[indicator][param_name][param_value].append(
                    metrics['total_return']
                )
        
        # Analyze sensitivity for each parameter
        for indicator, params in indicator_params.items():
            for param_name, param_values in params.items():
                if len(param_values) < 3:  # Need at least 3 different values
                    continue
                
                # Calculate performance for each parameter value
                values = []
                performances = []
                
                for value, returns in param_values.items():
                    if len(returns) >= 3:  # Minimum sample size
                        values.append(value)
                        performances.append(np.mean(returns))
                
                if len(values) < 3:
                    continue
                
                # Sort by parameter value for analysis
                sorted_pairs = sorted(zip(values, performances))
                sorted_values, sorted_performances = zip(*sorted_pairs)
                
                # Calculate sensitivity metrics
                sensitivity_score = np.std(sorted_performances) / (np.mean(sorted_performances) + 0.001)
                performance_range = (min(sorted_performances), max(sorted_performances))
                
                # Find optimal value
                optimal_idx = np.argmax(sorted_performances)
                optimal_value = sorted_values[optimal_idx]
                
                # Stability score (how consistent performance is across values)
                stability_score = 1.0 / (1.0 + sensitivity_score)
                
                param_key = f"{indicator}_{param_name}"
                self.parameter_sensitivity[param_key] = ParameterSensitivityResult(
                    indicator_name=indicator,
                    parameter_name=param_name,
                    parameter_values=list(sorted_values),
                    performance_metrics=list(sorted_performances),
                    optimal_value=optimal_value,
                    sensitivity_score=sensitivity_score,
                    performance_range=performance_range,
                    stability_score=stability_score
                )
        
        logger.info(f"Analyzed sensitivity for {len(self.parameter_sensitivity)} parameters")
    
    def _analyze_rule_combinations(self):
        """Analyze effectiveness of rule combinations"""
        logger.info("Analyzing rule combinations...")
        
        combination_stats = defaultdict(lambda: {
            'usage_count': 0,
            'performances': [],
            'strategies': []
        })
        
        for result in self.results:
            if 'strategy_info' not in result:
                continue
                
            strategy_info = result['strategy_info']
            metrics = result['metrics']
            
            # Create signature for entry rules
            entry_rules = sorted([c.rule_name for c in strategy_info.entry_conditions])
            exit_rules = sorted([c.rule_name for c in strategy_info.exit_conditions])
            
            # Analyze different combination types
            combinations = [
                ('entry_only', tuple(entry_rules)),
                ('exit_only', tuple(exit_rules)),
                ('full_combination', tuple(entry_rules + exit_rules)),
                ('entry_exit_pair', (tuple(entry_rules), tuple(exit_rules)))
            ]
            
            for combo_type, combo_signature in combinations:
                if isinstance(combo_signature, tuple) and len(combo_signature) > 0:
                    combo_key = f"{combo_type}_{hash(combo_signature)}"
                    combination_stats[combo_key]['usage_count'] += 1
                    combination_stats[combo_key]['performances'].append(metrics['total_return'])
                    combination_stats[combo_key]['strategies'].append(result['strategy_id'])
                    
                    if 'rules' not in combination_stats[combo_key]:
                        if combo_type == 'entry_exit_pair':
                            combination_stats[combo_key]['rules'] = list(combo_signature[0]) + list(combo_signature[1])
                        else:
                            combination_stats[combo_key]['rules'] = list(combo_signature) if isinstance(combo_signature, tuple) else [combo_signature]
        
        # Calculate combination metrics
        for combo_key, stats in combination_stats.items():
            if stats['usage_count'] < 3:  # Skip combinations with insufficient data
                continue
            
            performances = np.array(stats['performances'])
            
            # Calculate metrics
            avg_performance = np.mean(performances)
            best_performance = np.max(performances)
            worst_performance = np.min(performances)
            consistency_score = 1.0 / (1.0 + np.std(performances) / (np.abs(avg_performance) + 0.001))
            
            # Synergy score (how much better than individual components)
            individual_performances = []
            for rule in stats.get('rules', []):
                rule_key = f"entry_{rule}" if f"entry_{rule}" in self.rule_performance else f"exit_{rule}"
                if rule_key in self.rule_performance:
                    individual_performances.append(self.rule_performance[rule_key].avg_return_contribution)
            
            expected_individual_performance = np.mean(individual_performances) if individual_performances else 0
            synergy_score = avg_performance - expected_individual_performance
            
            self.combination_analysis[combo_key] = RuleCombinationAnalysis(
                combination_signature=combo_key,
                rules=stats.get('rules', []),
                usage_count=stats['usage_count'],
                avg_performance=avg_performance,
                best_performance=best_performance,
                worst_performance=worst_performance,
                consistency_score=consistency_score,
                synergy_score=synergy_score
            )
        
        logger.info(f"Analyzed {len(self.combination_analysis)} rule combinations")
    
    def _analyze_market_conditions(self):
        """Analyze performance under different market conditions"""
        logger.info("Analyzing market condition performance...")
        
        condition_stats = defaultdict(lambda: {
            'bull_market': [],
            'bear_market': [],
            'sideways_market': [],
            'high_volatility': [],
            'low_volatility': []
        })
        
        for result in self.results:
            market_condition = self._classify_market_condition(result)
            condition_stats['overall'][market_condition].append(result['metrics']['total_return'])
            
            # Analyze by rule type
            if 'strategy_info' in result:
                for condition in result['strategy_info'].entry_conditions:
                    rule_key = f"entry_{condition.rule_name}"
                    condition_stats[rule_key][market_condition].append(result['metrics']['total_return'])
                
                for condition in result['strategy_info'].exit_conditions:
                    rule_key = f"exit_{condition.rule_name}"
                    condition_stats[rule_key][market_condition].append(result['metrics']['total_return'])
        
        # Calculate condition-based performance
        self.market_conditions = {}
        for rule_or_overall, conditions in condition_stats.items():
            self.market_conditions[rule_or_overall] = {}
            for condition, returns in conditions.items():
                if returns:
                    self.market_conditions[rule_or_overall][condition] = {
                        'avg_return': np.mean(returns),
                        'success_rate': (np.array(returns) > 0).mean() * 100,
                        'sample_size': len(returns),
                        'std_dev': np.std(returns)
                    }
        
        logger.info("Market condition analysis completed")
    
    def _perform_statistical_tests(self):
        """Perform statistical significance tests"""
        logger.info("Performing statistical significance tests...")
        
        # Test rule effectiveness
        for rule_key, rule_metrics in self.rule_performance.items():
            # Get returns for strategies using this rule vs not using it
            with_rule = []
            without_rule = []
            
            rule_name = rule_metrics.rule_name
            rule_type = rule_metrics.rule_type
            
            for result in self.results:
                if 'strategy_info' not in result:
                    continue
                    
                strategy_info = result['strategy_info']
                uses_rule = False
                
                if rule_type == 'entry':
                    uses_rule = any(c.rule_name == rule_name for c in strategy_info.entry_conditions)
                elif rule_type == 'exit':
                    uses_rule = any(c.rule_name == rule_name for c in strategy_info.exit_conditions)
                
                if uses_rule:
                    with_rule.append(result['metrics']['total_return'])
                else:
                    without_rule.append(result['metrics']['total_return'])
            
            # Perform t-test if we have enough samples
            if len(with_rule) >= 3 and len(without_rule) >= 3:
                t_stat, p_value = stats.ttest_ind(with_rule, without_rule)
                rule_metrics.statistical_significance = p_value
        
        logger.info("Statistical tests completed")
    
    def generate_comprehensive_report(self, output_dir: str = "./detailed_analysis") -> Dict[str, str]:
        """Generate comprehensive performance analysis report"""
        
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_files = {}
        
        # 1. Rule Performance Report
        report_files['rule_performance'] = self._generate_rule_performance_report(output_path, timestamp)
        
        # 2. Parameter Sensitivity Report
        report_files['parameter_sensitivity'] = self._generate_parameter_sensitivity_report(output_path, timestamp)
        
        # 3. Combination Analysis Report
        report_files['combination_analysis'] = self._generate_combination_analysis_report(output_path, timestamp)
        
        # 4. Market Condition Report
        report_files['market_conditions'] = self._generate_market_condition_report(output_path, timestamp)
        
        # 5. Interactive Dashboard
        report_files['interactive_dashboard'] = self._generate_interactive_dashboard(output_path, timestamp)
        
        # 6. Summary Report
        report_files['executive_summary'] = self._generate_executive_summary(output_path, timestamp)
        
        logger.info(f"Generated comprehensive reports in {output_path}")
        return report_files
    
    def _generate_rule_performance_report(self, output_path: Path, timestamp: str) -> str:
        """Generate detailed rule performance report"""
        
        # Sort rules by performance
        sorted_rules = sorted(
            self.rule_performance.values(),
            key=lambda x: x.avg_return_contribution,
            reverse=True
        )
        
        # Create HTML report
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Trading Rule Performance Analysis</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .header { background-color: #2E86AB; color: white; padding: 20px; text-align: center; }
                .metric-box { background-color: #f8f9fa; border-left: 4px solid #007bff; padding: 15px; margin: 10px 0; }
                .rule-entry { border: 1px solid #ddd; margin: 20px 0; padding: 20px; border-radius: 8px; }
                .performance-good { border-left: 4px solid #28a745; }
                .performance-bad { border-left: 4px solid #dc3545; }
                .performance-neutral { border-left: 4px solid #ffc107; }
                table { border-collapse: collapse; width: 100%; margin: 20px 0; }
                th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
                th { background-color: #f2f2f2; }
                .stat-significant { background-color: #d4edda; }
                .stat-not-significant { background-color: #f8d7da; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>📊 Trading Rule Performance Analysis</h1>
                <p>Comprehensive analysis of individual rule effectiveness</p>
            </div>
        """
        
        # Top performing rules summary
        html_content += f"""
            <div class="metric-box">
                <h2>🏆 Top Performing Rules</h2>
                <p><strong>Total Rules Analyzed:</strong> {len(sorted_rules)}</p>
                <p><strong>Best Entry Rule:</strong> {next((r.rule_name for r in sorted_rules if r.rule_type == 'entry'), 'N/A')}</p>
                <p><strong>Best Exit Rule:</strong> {next((r.rule_name for r in sorted_rules if r.rule_type == 'exit'), 'N/A')}</p>
            </div>
        """
        
        # Detailed rule analysis
        html_content += "<h2>📈 Detailed Rule Analysis</h2>"
        
        for rule in sorted_rules[:20]:  # Top 20 rules
            performance_class = (
                "performance-good" if rule.avg_return_contribution > 5 else
                "performance-bad" if rule.avg_return_contribution < -2 else
                "performance-neutral"
            )
            
            significance_class = (
                "stat-significant" if rule.statistical_significance < 0.05 else
                "stat-not-significant"
            )
            
            html_content += f"""
                <div class="rule-entry {performance_class}">
                    <h3>{rule.rule_type.upper()}: {rule.rule_name}</h3>
                    
                    <table>
                        <tr>
                            <th>Metric</th>
                            <th>Value</th>
                            <th>Interpretation</th>
                        </tr>
                        <tr class="{significance_class}">
                            <td>Average Return Contribution</td>
                            <td>{rule.avg_return_contribution:.2f}%</td>
                            <td>{'Strong positive' if rule.avg_return_contribution > 5 else 'Positive' if rule.avg_return_contribution > 0 else 'Negative'} impact</td>
                        </tr>
                        <tr>
                            <td>Success Rate</td>
                            <td>{rule.success_rate:.1f}%</td>
                            <td>{'High' if rule.success_rate > 60 else 'Medium' if rule.success_rate > 40 else 'Low'} success rate</td>
                        </tr>
                        <tr>
                            <td>Usage Count</td>
                            <td>{rule.usage_count}</td>
                            <td>Used in {rule.usage_count} strategies</td>
                        </tr>
                        <tr>
                            <td>Statistical Significance</td>
                            <td>{rule.statistical_significance:.4f}</td>
                            <td>{'Statistically significant' if rule.statistical_significance < 0.05 else 'Not statistically significant'}</td>
                        </tr>
                        <tr>
                            <td>Confidence Interval (95%)</td>
                            <td>[{rule.confidence_interval[0]:.2f}%, {rule.confidence_interval[1]:.2f}%]</td>
                            <td>Expected performance range</td>
                        </tr>
                    </table>
                    
                    <h4>📊 Market Condition Performance</h4>
                    <table>
                        <tr>
                            <th>Market Condition</th>
                            <th>Average Return</th>
                        </tr>
            """
            
            for condition, performance in rule.market_condition_performance.items():
                html_content += f"""
                        <tr>
                            <td>{condition.replace('_', ' ').title()}</td>
                            <td>{performance:.2f}%</td>
                        </tr>
                """
            
            html_content += """
                    </table>
                    
                    <h4>⚙️ Best Parameters</h4>
                    <ul>
            """
            
            for param, value in rule.best_parameters.items():
                html_content += f"<li><strong>{param}:</strong> {value}</li>"
            
            html_content += """
                    </ul>
                </div>
            """
        
        html_content += """
        </body>
        </html>
        """
        
        filename = output_path / f"rule_performance_analysis_{timestamp}.html"
        with open(filename, 'w') as f:
            f.write(html_content)
        
        return str(filename)
    
    def _generate_parameter_sensitivity_report(self, output_path: Path, timestamp: str) -> str:
        """Generate parameter sensitivity analysis report"""
        
        # Sort parameters by sensitivity
        sorted_params = sorted(
            self.parameter_sensitivity.values(),
            key=lambda x: x.sensitivity_score,
            reverse=True
        )
        
        # Create interactive plot
        fig = make_subplots(
            rows=len(sorted_params[:12]) if len(sorted_params) > 12 else len(sorted_params),
            cols=1,
            subplot_titles=[f"{p.indicator_name} - {p.parameter_name}" for p in sorted_params[:12]],
            vertical_spacing=0.05
        )
        
        for i, param in enumerate(sorted_params[:12]):
            fig.add_trace(
                go.Scatter(
                    x=param.parameter_values,
                    y=param.performance_metrics,
                    mode='lines+markers',
                    name=f"{param.indicator_name}_{param.parameter_name}",
                    line=dict(width=3),
                    marker=dict(size=8)
                ),
                row=i+1, col=1
            )
            
            # Highlight optimal value
            optimal_idx = param.parameter_values.index(param.optimal_value)
            fig.add_trace(
                go.Scatter(
                    x=[param.optimal_value],
                    y=[param.performance_metrics[optimal_idx]],
                    mode='markers',
                    name=f"Optimal {param.parameter_name}",
                    marker=dict(size=12, color='red', symbol='star'),
                    showlegend=False
                ),
                row=i+1, col=1
            )
        
        fig.update_layout(
            title="Parameter Sensitivity Analysis",
            height=300 * min(len(sorted_params), 12),
            showlegend=False
        )
        
        # Update y-axis labels
        for i in range(min(len(sorted_params), 12)):
            fig.update_yaxes(title_text="Avg Return %", row=i+1, col=1)
        
        filename = output_path / f"parameter_sensitivity_{timestamp}.html"
        fig.write_html(str(filename), include_plotlyjs='cdn')
        
        # Also create CSV summary
        csv_data = []
        for param in sorted_params:
            csv_data.append({
                'indicator': param.indicator_name,
                'parameter': param.parameter_name,
                'optimal_value': param.optimal_value,
                'sensitivity_score': param.sensitivity_score,
                'stability_score': param.stability_score,
                'performance_range_min': param.performance_range[0],
                'performance_range_max': param.performance_range[1],
                'optimal_performance': param.performance_metrics[param.parameter_values.index(param.optimal_value)]
            })
        
        csv_filename = output_path / f"parameter_sensitivity_summary_{timestamp}.csv"
        pd.DataFrame(csv_data).to_csv(csv_filename, index=False)
        
        return str(filename)
    
    def _generate_combination_analysis_report(self, output_path: Path, timestamp: str) -> str:
        """Generate rule combination analysis report"""
        
        # Sort combinations by performance
        sorted_combos = sorted(
            self.combination_analysis.values(),
            key=lambda x: x.avg_performance,
            reverse=True
        )
        
        # Create visualization
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Average Performance', 'Consistency Score', 'Synergy Score', 'Usage Distribution'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"type": "domain"}]]
        )
        
        top_combos = sorted_combos[:20]  # Top 20
        combo_names = [f"Combo {i+1}" for i in range(len(top_combos))]
        
        # Average Performance
        fig.add_trace(
            go.Bar(x=combo_names, 
                   y=[c.avg_performance for c in top_combos],
                   name='Avg Performance',
                   marker_color='blue'),
            row=1, col=1
        )
        
        # Consistency Score
        fig.add_trace(
            go.Bar(x=combo_names,
                   y=[c.consistency_score for c in top_combos],
                   name='Consistency',
                   marker_color='green'),
            row=1, col=2
        )
        
        # Synergy Score
        fig.add_trace(
            go.Bar(x=combo_names,
                   y=[c.synergy_score for c in top_combos],
                   name='Synergy',
                   marker_color='orange'),
            row=2, col=1
        )
        
        # Usage Distribution (pie chart)
        usage_counts = [c.usage_count for c in top_combos[:10]]
        fig.add_trace(
            go.Pie(labels=combo_names[:10],
                   values=usage_counts,
                   name="Usage"),
            row=2, col=2
        )
        
        fig.update_layout(
            title="Rule Combination Analysis",
            height=800,
            showlegend=False
        )
        
        filename = output_path / f"combination_analysis_{timestamp}.html"
        fig.write_html(str(filename), include_plotlyjs='cdn')
        
        return str(filename)
    
    def _generate_market_condition_report(self, output_path: Path, timestamp: str) -> str:
        """Generate market condition performance report"""
        
        # Create heatmap of performance by market condition
        conditions = ['bull_market', 'bear_market', 'sideways_market', 'high_volatility', 'low_volatility']
        
        # Get rule performance data
        rule_names = []
        condition_data = []
        
        for rule_key, rule_perf in self.rule_performance.items():
            if len(rule_perf.market_condition_performance) < 2:
                continue
                
            rule_names.append(f"{rule_perf.rule_type}: {rule_perf.rule_name}")
            row_data = []
            
            for condition in conditions:
                if condition in rule_perf.market_condition_performance:
                    row_data.append(rule_perf.market_condition_performance[condition])
                else:
                    row_data.append(0)
            
            condition_data.append(row_data)
        
        if condition_data:
            fig = go.Figure(data=go.Heatmap(
                z=condition_data,
                x=conditions,
                y=rule_names,
                colorscale='RdYlGn',
                hoverongaps=False
            ))
            
            fig.update_layout(
                title="Rule Performance by Market Condition",
                xaxis_title="Market Condition",
                yaxis_title="Trading Rules",
                height=max(600, len(rule_names) * 30)
            )
            
            filename = output_path / f"market_condition_analysis_{timestamp}.html"
            fig.write_html(str(filename), include_plotlyjs='cdn')
            
            return str(filename)
        
        return ""
    
    def _generate_interactive_dashboard(self, output_path: Path, timestamp: str) -> str:
        """Generate comprehensive interactive dashboard"""
        
        # Create multi-panel dashboard
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=(
                'Top Rule Performance', 'Parameter Sensitivity Overview',
                'Market Condition Heatmap', 'Combination Effectiveness',
                'Statistical Significance', 'Performance Distribution'
            ),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Panel 1: Top Rule Performance
        top_rules = sorted(self.rule_performance.values(), key=lambda x: x.avg_return_contribution, reverse=True)[:10]
        fig.add_trace(
            go.Bar(
                x=[f"{r.rule_type}: {r.rule_name}" for r in top_rules],
                y=[r.avg_return_contribution for r in top_rules],
                name='Rule Performance',
                marker_color='blue'
            ),
            row=1, col=1
        )
        
        # Panel 2: Parameter Sensitivity
        top_params = sorted(self.parameter_sensitivity.values(), key=lambda x: x.sensitivity_score, reverse=True)[:10]
        fig.add_trace(
            go.Scatter(
                x=[f"{p.indicator_name}_{p.parameter_name}" for p in top_params],
                y=[p.sensitivity_score for p in top_params],
                mode='markers',
                marker=dict(
                    size=[p.stability_score * 20 for p in top_params],
                    color=[p.sensitivity_score for p in top_params],
                    colorscale='Viridis',
                    showscale=True
                ),
                name='Parameter Sensitivity'
            ),
            row=1, col=2
        )
        
        # Panel 3: Market Condition Performance (simplified)
        overall_conditions = self.market_conditions.get('overall', {})
        if overall_conditions:
            conditions = list(overall_conditions.keys())
            performances = [overall_conditions[c]['avg_return'] for c in conditions]
            
            fig.add_trace(
                go.Bar(
                    x=conditions,
                    y=performances,
                    name='Market Conditions',
                    marker_color='green'
                ),
                row=2, col=1
            )
        
        # Panel 4: Combination Effectiveness
        top_combos = sorted(self.combination_analysis.values(), key=lambda x: x.avg_performance, reverse=True)[:8]
        fig.add_trace(
            go.Scatter(
                x=[c.consistency_score for c in top_combos],
                y=[c.avg_performance for c in top_combos],
                mode='markers+text',
                marker=dict(
                    size=[c.usage_count for c in top_combos],
                    color='orange',
                    sizemode='diameter',
                    sizeref=2.*max([c.usage_count for c in top_combos])/(40.**2),
                    sizemin=4
                ),
                text=[f"Combo {i+1}" for i in range(len(top_combos))],
                name='Rule Combinations'
            ),
            row=2, col=2
        )
        
        # Panel 5: Statistical Significance
        significant_rules = [r for r in top_rules if r.statistical_significance < 0.05]
        not_significant_rules = [r for r in top_rules if r.statistical_significance >= 0.05]
        
        fig.add_trace(
            go.Bar(
                x=['Significant', 'Not Significant'],
                y=[len(significant_rules), len(not_significant_rules)],
                name='Statistical Significance',
                marker_color=['green', 'red']
            ),
            row=3, col=1
        )
        
        # Panel 6: Performance Distribution
        all_returns = [r.avg_return_contribution for r in self.rule_performance.values()]
        fig.add_trace(
            go.Histogram(
                x=all_returns,
                nbinsx=20,
                name='Performance Distribution',
                marker_color='purple'
            ),
            row=3, col=2
        )
        
        fig.update_layout(
            title="Enhanced Stock Analyzer - Comprehensive Performance Dashboard",
            height=1200,
            showlegend=False
        )
        
        # Update axes labels
        fig.update_xaxes(title_text="Rules", row=1, col=1)
        fig.update_yaxes(title_text="Avg Return %", row=1, col=1)
        
        fig.update_xaxes(title_text="Parameters", row=1, col=2)
        fig.update_yaxes(title_text="Sensitivity Score", row=1, col=2)
        
        filename = output_path / f"interactive_dashboard_{timestamp}.html"
        fig.write_html(str(filename), include_plotlyjs='cdn')
        
        return str(filename)
    
    def _generate_executive_summary(self, output_path: Path, timestamp: str) -> str:
        """Generate executive summary report"""
        
        # Analyze key insights
        top_entry_rules = sorted(
            [r for r in self.rule_performance.values() if r.rule_type == 'entry'],
            key=lambda x: x.avg_return_contribution, reverse=True
        )[:5]
        
        top_exit_rules = sorted(
            [r for r in self.rule_performance.values() if r.rule_type == 'exit'],
            key=lambda x: x.avg_return_contribution, reverse=True
        )[:5]
        
        most_sensitive_params = sorted(
            self.parameter_sensitivity.values(),
            key=lambda x: x.sensitivity_score, reverse=True
        )[:5]
        
        best_combinations = sorted(
            self.combination_analysis.values(),
            key=lambda x: x.avg_performance, reverse=True
        )[:3]
        
        # Create summary report
        summary = {
            'analysis_timestamp': timestamp,
            'total_strategies_analyzed': len(self.results),
            'total_rules_analyzed': len(self.rule_performance),
            'total_parameters_analyzed': len(self.parameter_sensitivity),
            'key_insights': {
                'top_entry_rules': [
                    {
                        'rule_name': rule.rule_name,
                        'avg_return': rule.avg_return_contribution,
                        'success_rate': rule.success_rate,
                        'statistical_significance': rule.statistical_significance
                    } for rule in top_entry_rules
                ],
                'top_exit_rules': [
                    {
                        'rule_name': rule.rule_name,
                        'avg_return': rule.avg_return_contribution,
                        'success_rate': rule.success_rate,
                        'statistical_significance': rule.statistical_significance
                    } for rule in top_exit_rules
                ],
                'most_sensitive_parameters': [
                    {
                        'indicator': param.indicator_name,
                        'parameter': param.parameter_name,
                        'optimal_value': param.optimal_value,
                        'sensitivity_score': param.sensitivity_score
                    } for param in most_sensitive_params
                ],
                'best_rule_combinations': [
                    {
                        'rules': combo.rules,
                        'avg_performance': combo.avg_performance,
                        'consistency_score': combo.consistency_score,
                        'synergy_score': combo.synergy_score
                    } for combo in best_combinations
                ]
            }
        }
        
        filename = output_path / f"executive_summary_{timestamp}.json"
        with open(filename, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        return str(filename)
    
    # Helper methods
    def _classify_market_condition(self, result: Dict) -> str:
        """Classify market condition for a result (simplified)"""
        # This is a simplified classification
        # In practice, you would analyze the actual market data
        total_return = result['metrics']['total_return']
        max_drawdown = abs(result['metrics']['max_drawdown'])
        
        if max_drawdown > 15:
            return 'high_volatility'
        elif max_drawdown < 5:
            return 'low_volatility'
        elif total_return > 10:
            return 'bull_market'
        elif total_return < -5:
            return 'bear_market'
        else:
            return 'sideways_market'
    
    def _find_best_parameters(self, parameter_sets: List[Dict], returns: np.ndarray) -> Dict[str, Any]:
        """Find the parameter set that produced the best average return"""
        if not parameter_sets:
            return {}
        
        best_idx = np.argmax(returns)
        return parameter_sets[best_idx] if best_idx < len(parameter_sets) else {}
    
    def _analyze_parameter_variations(self, parameter_sets: List[Dict]) -> Dict[str, Any]:
        """Analyze variations in parameter sets"""
        if not parameter_sets:
            return {}
        
        param_summary = {}
        all_keys = set()
        for param_set in parameter_sets:
            all_keys.update(param_set.keys())
        
        for key in all_keys:
            values = [ps.get(key) for ps in parameter_sets if key in ps]
            if values:
                param_summary[key] = {
                    'unique_values': list(set(values)),
                    'most_common': Counter(values).most_common(1)[0][0] if values else None,
                    'variation_count': len(set(values))
                }
        
        return param_summary
    
    def _map_parameter_to_indicator(self, param_name: str) -> str:
        """Map parameter name to its indicator"""
        mapping = {
            'window': 'sma_ema_general',
            'fast_period': 'macd',
            'slow_period': 'macd',
            'signal_period': 'macd',
            'std_dev': 'bollinger_bands',
            'k_window': 'stochastic',
            'd_window': 'stochastic',
            'multiplier': 'atr_keltner',
            'af_start': 'parabolic_sar',
            'af_increment': 'parabolic_sar',
            'af_max': 'parabolic_sar',
            'overbought': 'rsi_stochastic',
            'oversold': 'rsi_stochastic'
        }
        
        return mapping.get(param_name, 'unknown')

def main():
    """Example usage of the detailed performance analyzer"""
    
    # This would normally be called with real results from the main analyzer
    print("Detailed Performance Analyzer")
    print("=" * 50)
    print("This module provides comprehensive analysis of trading rule performance.")
    print("It should be integrated with the main enhanced stock analyzer.")
    print("\nKey features:")
    print("- Individual rule performance analysis")
    print("- Parameter sensitivity testing")
    print("- Rule combination effectiveness")
    print("- Market condition performance breakdown")
    print("- Statistical significance testing")
    print("- Interactive reports and dashboards")

if __name__ == "__main__":
    main()
