
#!/usr/bin/env python3
"""
Strategy Failure Analysis Tool
Analyzes why strategies are failing performance filters and provides recommendations

This tool helps identify:
1. Which filters are causing the most rejections
2. Distribution of strategy performance metrics
3. Recommendations for filter adjustments
4. Strategy diversity analysis
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
import json
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StrategyFailureAnalyzer:
    """Analyzes strategy failures and provides optimization recommendations"""
    
    def __init__(self):
        self.failure_reasons = []
        self.strategy_metrics = []
        self.filter_stats = {}
        
    def analyze_strategy_results(self, strategies: List[Dict], filters: Dict) -> Dict:
        """Analyze strategy results and failure reasons"""
        
        analysis = {
            'total_strategies': len(strategies),
            'passed_filters': 0,
            'failure_breakdown': {},
            'metric_distributions': {},
            'recommendations': [],
            'filter_impact': {}
        }
        
        # Extract metrics from all strategies
        all_metrics = []
        passed_strategies = []
        failed_strategies = []
        
        for strategy in strategies:
            metrics = strategy.get('metrics', {})
            if not metrics or metrics.get('total_trades', 0) == 0:
                continue
                
            all_metrics.append(metrics)
            
            # Check each filter
            failure_reasons = self._check_filters(metrics, filters)
            
            if not failure_reasons:
                passed_strategies.append(strategy)
                analysis['passed_filters'] += 1
            else:
                failed_strategies.append({
                    'strategy': strategy,
                    'failures': failure_reasons
                })
                
                # Count failure reasons
                for reason in failure_reasons:
                    if reason not in analysis['failure_breakdown']:
                        analysis['failure_breakdown'][reason] = 0
                    analysis['failure_breakdown'][reason] += 1
        
        # Calculate metric distributions
        if all_metrics:
            analysis['metric_distributions'] = self._calculate_distributions(all_metrics)
            analysis['filter_impact'] = self._calculate_filter_impact(all_metrics, filters)
            analysis['recommendations'] = self._generate_recommendations(
                all_metrics, filters, analysis['failure_breakdown']
            )
        
        # Calculate weekly trading frequency
        analysis['weekly_frequency'] = self._calculate_weekly_frequency(all_metrics)
        
        return analysis
    
    def _check_filters(self, metrics: Dict, filters: Dict) -> List[str]:
        """Check which filters a strategy fails"""
        failures = []
        
        min_trades = filters.get('min_trades', 1)
        min_win_rate = filters.get('min_win_rate', 0.0)
        min_profit_factor = filters.get('min_profit_factor', 0.0)
        max_drawdown = filters.get('max_drawdown', 1.0)
        
        if metrics.get('total_trades', 0) < min_trades:
            failures.append(f'min_trades ({metrics.get("total_trades", 0)} < {min_trades})')
        
        if metrics.get('win_rate', 0) < min_win_rate * 100:
            failures.append(f'min_win_rate ({metrics.get("win_rate", 0):.1f}% < {min_win_rate*100:.1f}%)')
        
        if metrics.get('profit_factor', 0) < min_profit_factor:
            failures.append(f'min_profit_factor ({metrics.get("profit_factor", 0):.2f} < {min_profit_factor:.2f})')
        
        if abs(metrics.get('max_drawdown', 0)) > max_drawdown * 100:
            failures.append(f'max_drawdown ({abs(metrics.get("max_drawdown", 0)):.1f}% > {max_drawdown*100:.1f}%)')
        
        return failures
    
    def _calculate_distributions(self, metrics_list: List[Dict]) -> Dict:
        """Calculate distributions of key metrics"""
        distributions = {}
        
        key_metrics = [
            'total_trades', 'win_rate', 'profit_factor', 'max_drawdown',
            'total_return', 'sharpe_ratio', 'avg_holding_period'
        ]
        
        for metric in key_metrics:
            values = [m.get(metric, 0) for m in metrics_list if m.get(metric) is not None]
            if values:
                distributions[metric] = {
                    'min': min(values),
                    'max': max(values),
                    'mean': np.mean(values),
                    'median': np.median(values),
                    'std': np.std(values),
                    'percentiles': {
                        '10th': np.percentile(values, 10),
                        '25th': np.percentile(values, 25),
                        '75th': np.percentile(values, 75),
                        '90th': np.percentile(values, 90)
                    }
                }
        
        return distributions
    
    def _calculate_filter_impact(self, metrics_list: List[Dict], filters: Dict) -> Dict:
        """Calculate how many strategies each filter would eliminate"""
        impact = {}
        
        total_strategies = len(metrics_list)
        
        # Test each filter individually
        filter_tests = {
            'min_trades': lambda m: m.get('total_trades', 0) >= filters.get('min_trades', 1),
            'min_win_rate': lambda m: m.get('win_rate', 0) >= filters.get('min_win_rate', 0) * 100,
            'min_profit_factor': lambda m: m.get('profit_factor', 0) >= filters.get('min_profit_factor', 0),
            'max_drawdown': lambda m: abs(m.get('max_drawdown', 0)) <= filters.get('max_drawdown', 1) * 100
        }
        
        for filter_name, test_func in filter_tests.items():
            passed = sum(1 for m in metrics_list if test_func(m))
            impact[filter_name] = {
                'passed': passed,
                'failed': total_strategies - passed,
                'pass_rate': passed / total_strategies * 100 if total_strategies > 0 else 0
            }
        
        return impact
    
    def _calculate_weekly_frequency(self, metrics_list: List[Dict]) -> Dict:
        """Calculate expected weekly trading frequency"""
        if not metrics_list:
            return {'avg_trades_per_week': 0, 'strategies_with_weekly_trades': 0}
        
        # Assume 252 trading days per year, ~50 weeks
        trading_days_per_week = 5
        
        weekly_frequencies = []
        strategies_with_weekly = 0
        
        for metrics in metrics_list:
            total_trades = metrics.get('total_trades', 0)
            holding_period = metrics.get('avg_holding_period', 0)
            
            if total_trades > 0 and holding_period > 0:
                # Estimate trades per week based on holding period
                trades_per_week = trading_days_per_week / max(holding_period, 1) * total_trades / 252
                weekly_frequencies.append(trades_per_week)
                
                if trades_per_week >= 1:
                    strategies_with_weekly += 1
        
        return {
            'avg_trades_per_week': np.mean(weekly_frequencies) if weekly_frequencies else 0,
            'strategies_with_weekly_trades': strategies_with_weekly,
            'percentage_weekly_capable': strategies_with_weekly / len(metrics_list) * 100 if metrics_list else 0
        }
    
    def _generate_recommendations(self, metrics_list: List[Dict], current_filters: Dict, 
                                failure_breakdown: Dict) -> List[str]:
        """Generate recommendations for filter optimization"""
        recommendations = []
        distributions = self._calculate_distributions(metrics_list)
        
        # Analyze each filter
        if 'min_trades' in failure_breakdown:
            trades_dist = distributions.get('total_trades', {})
            median_trades = trades_dist.get('median', 0)
            current_min = current_filters.get('min_trades', 1)
            
            if median_trades < current_min:
                new_min = max(1, int(trades_dist.get('percentiles', {}).get('25th', 1)))
                recommendations.append(
                    f"Reduce min_trades from {current_min} to {new_min} "
                    f"(median: {median_trades:.1f}, 25th percentile: {new_min})"
                )
        
        if 'min_win_rate' in failure_breakdown:
            wr_dist = distributions.get('win_rate', {})
            median_wr = wr_dist.get('median', 0)
            current_min = current_filters.get('min_win_rate', 0) * 100
            
            if median_wr < current_min:
                new_min = max(20, int(wr_dist.get('percentiles', {}).get('25th', 20)))
                recommendations.append(
                    f"Reduce min_win_rate from {current_min:.0f}% to {new_min}% "
                    f"(median: {median_wr:.1f}%, 25th percentile: {new_min}%)"
                )
        
        if 'min_profit_factor' in failure_breakdown:
            pf_dist = distributions.get('profit_factor', {})
            median_pf = pf_dist.get('median', 0)
            current_min = current_filters.get('min_profit_factor', 0)
            
            if median_pf < current_min:
                new_min = max(0.8, pf_dist.get('percentiles', {}).get('25th', 0.8))
                recommendations.append(
                    f"Reduce min_profit_factor from {current_min:.2f} to {new_min:.2f} "
                    f"(median: {median_pf:.2f}, 25th percentile: {new_min:.2f})"
                )
        
        if 'max_drawdown' in failure_breakdown:
            dd_dist = distributions.get('max_drawdown', {})
            median_dd = abs(dd_dist.get('median', 0))
            current_max = current_filters.get('max_drawdown', 1) * 100
            
            if median_dd > current_max:
                new_max = min(50, abs(dd_dist.get('percentiles', {}).get('75th', 50)))
                recommendations.append(
                    f"Increase max_drawdown from {current_max:.0f}% to {new_max:.0f}% "
                    f"(median: {median_dd:.1f}%, 75th percentile: {new_max:.0f}%)"
                )
        
        # Weekly trading frequency recommendations
        weekly_freq = self._calculate_weekly_frequency(metrics_list)
        if weekly_freq['avg_trades_per_week'] < 1:
            recommendations.append(
                f"Current strategies average {weekly_freq['avg_trades_per_week']:.2f} trades/week. "
                "Consider generating strategies with shorter holding periods or more frequent signals."
            )
        
        return recommendations
    
    def create_analysis_report(self, analysis: Dict, output_path: str = "strategy_failure_analysis.html"):
        """Create comprehensive HTML analysis report"""
        
        # Create visualizations
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=[
                'Filter Failure Breakdown', 'Metric Distributions',
                'Filter Impact Analysis', 'Weekly Trading Frequency',
                'Win Rate vs Profit Factor', 'Trades vs Holding Period'
            ],
            specs=[
                [{"type": "bar"}, {"type": "box"}],
                [{"type": "bar"}, {"type": "bar"}],
                [{"type": "scatter"}, {"type": "scatter"}]
            ]
        )
        
        # 1. Failure breakdown
        if analysis['failure_breakdown']:
            failures = list(analysis['failure_breakdown'].keys())
            counts = list(analysis['failure_breakdown'].values())
            
            fig.add_trace(
                go.Bar(x=failures, y=counts, name='Failures', marker_color='red'),
                row=1, col=1
            )
        
        # 2. Metric distributions (example with win_rate)
        if 'win_rate' in analysis.get('metric_distributions', {}):
            dist = analysis['metric_distributions']['win_rate']
            fig.add_trace(
                go.Box(
                    y=[dist['min'], dist['percentiles']['25th'], dist['median'], 
                       dist['percentiles']['75th'], dist['max']],
                    name='Win Rate %',
                    marker_color='blue'
                ),
                row=1, col=2
            )
        
        # 3. Filter impact
        if analysis.get('filter_impact'):
            filters = list(analysis['filter_impact'].keys())
            pass_rates = [analysis['filter_impact'][f]['pass_rate'] for f in filters]
            
            fig.add_trace(
                go.Bar(x=filters, y=pass_rates, name='Pass Rate %', marker_color='green'),
                row=2, col=1
            )
        
        # 4. Weekly frequency
        weekly_data = analysis.get('weekly_frequency', {})
        fig.add_trace(
            go.Bar(
                x=['Avg Trades/Week', 'Strategies w/ Weekly Trades'],
                y=[weekly_data.get('avg_trades_per_week', 0), 
                   weekly_data.get('strategies_with_weekly_trades', 0)],
                name='Weekly Stats',
                marker_color='orange'
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            height=1200,
            title_text="Strategy Performance Analysis",
            showlegend=False
        )
        
        # Create HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Strategy Failure Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .metric {{ background: #f0f0f0; padding: 10px; margin: 10px 0; border-radius: 5px; }}
                .recommendation {{ background: #e8f5e8; padding: 10px; margin: 10px 0; border-radius: 5px; }}
                .failure {{ background: #ffe8e8; padding: 10px; margin: 10px 0; border-radius: 5px; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>Strategy Performance Analysis Report</h1>
            <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            
            <h2>Summary</h2>
            <div class="metric">
                <strong>Total Strategies Analyzed:</strong> {analysis['total_strategies']}<br>
                <strong>Strategies Passed Filters:</strong> {analysis['passed_filters']}<br>
                <strong>Success Rate:</strong> {analysis['passed_filters']/analysis['total_strategies']*100:.1f}%
            </div>
            
            <h2>Weekly Trading Frequency</h2>
            <div class="metric">
                <strong>Average Trades per Week:</strong> {analysis.get('weekly_frequency', {}).get('avg_trades_per_week', 0):.2f}<br>
                <strong>Strategies with ≥1 Trade/Week:</strong> {analysis.get('weekly_frequency', {}).get('strategies_with_weekly_trades', 0)}<br>
                <strong>Percentage Weekly Capable:</strong> {analysis.get('weekly_frequency', {}).get('percentage_weekly_capable', 0):.1f}%
            </div>
            
            <h2>Filter Failure Analysis</h2>
        """
        
        # Add failure breakdown
        for reason, count in analysis.get('failure_breakdown', {}).items():
            percentage = count / analysis['total_strategies'] * 100
            html_content += f'<div class="failure"><strong>{reason}:</strong> {count} strategies ({percentage:.1f}%)</div>'
        
        # Add recommendations
        html_content += "<h2>Optimization Recommendations</h2>"
        for rec in analysis.get('recommendations', []):
            html_content += f'<div class="recommendation">{rec}</div>'
        
        # Add metric distributions table
        if analysis.get('metric_distributions'):
            html_content += "<h2>Metric Distributions</h2><table><tr><th>Metric</th><th>Min</th><th>25th</th><th>Median</th><th>75th</th><th>Max</th><th>Mean</th></tr>"
            
            for metric, dist in analysis['metric_distributions'].items():
                html_content += f"""
                <tr>
                    <td>{metric}</td>
                    <td>{dist['min']:.2f}</td>
                    <td>{dist['percentiles']['25th']:.2f}</td>
                    <td>{dist['median']:.2f}</td>
                    <td>{dist['percentiles']['75th']:.2f}</td>
                    <td>{dist['max']:.2f}</td>
                    <td>{dist['mean']:.2f}</td>
                </tr>
                """
            html_content += "</table>"
        
        html_content += """
            <div id="plotly-div"></div>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <script>
                var plotlyData = """ + fig.to_json() + """;
                Plotly.newPlot('plotly-div', plotlyData.data, plotlyData.layout);
            </script>
        </body>
        </html>
        """
        
        # Save report
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        logger.info(f"Analysis report saved to {output_path}")
        return output_path

def analyze_strategy_file(results_file: str, config_file: str = None) -> str:
    """Analyze strategy results from a file"""
    
    analyzer = StrategyFailureAnalyzer()
    
    # Load results
    if results_file.endswith('.json'):
        with open(results_file, 'r') as f:
            data = json.load(f)
    else:
        logger.error("Only JSON results files are supported")
        return None
    
    # Load config for filters
    filters = {}
    if config_file:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
            filters = config.get('backtesting', {}).get('performance_filters', {})
    else:
        # Default filters
        filters = {
            'min_trades': 5,
            'min_win_rate': 0.30,
            'min_profit_factor': 1.0,
            'max_drawdown': 0.30
        }
    
    # Analyze
    strategies = data.get('results', []) if isinstance(data, dict) else data
    analysis = analyzer.analyze_strategy_results(strategies, filters)
    
    # Create report
    report_path = f"failure_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    analyzer.create_analysis_report(analysis, report_path)
    
    return report_path

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python analyze_strategy_failures.py <results_file.json> [config_file.yaml]")
        sys.exit(1)
    
    results_file = sys.argv[1]
    config_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    report_path = analyze_strategy_file(results_file, config_file)
    if report_path:
        print(f"Analysis complete. Report saved to: {report_path}")
