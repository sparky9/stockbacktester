
#!/usr/bin/env python3
"""
Enhanced Strategy Generator with Weekly Trading Optimization
Generates strategies specifically optimized for weekly trading frequency

Features:
1. Frequency-aware strategy generation
2. TSX market optimizations
3. Realistic performance filtering
4. Weekly trading templates
5. Failure analysis integration
"""

import numpy as np
import pandas as pd
import yaml
import json
import itertools
import random
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import logging
from datetime import datetime, timedelta

from enhanced_rule_generator import StrategyGenerator, TradingStrategy, RuleCondition
from analyze_strategy_failures import StrategyFailureAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WeeklyOptimizedGenerator(StrategyGenerator):
    """Enhanced strategy generator optimized for weekly trading"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.weekly_config = config.get('tsx_optimizations', {})
        self.target_trades_per_week = config.get('strategy_generation', {}).get('optimization', {}).get('target_trades_per_week', 1.0)
        self.max_holding_period = config.get('strategy_generation', {}).get('optimization', {}).get('max_holding_period', 10)
        
    def generate_weekly_optimized_strategies(self, method: str = 'frequency_optimized') -> List[TradingStrategy]:
        """Generate strategies optimized for weekly trading frequency"""
        
        strategies = []
        
        # 1. Generate template-based strategies (fast signals)
        template_strategies = self._generate_template_strategies()
        strategies.extend(template_strategies)
        logger.info(f"Generated {len(template_strategies)} template strategies")
        
        # 2. Generate short-timeframe strategies
        short_tf_strategies = self._generate_short_timeframe_strategies()
        strategies.extend(short_tf_strategies)
        logger.info(f"Generated {len(short_tf_strategies)} short-timeframe strategies")
        
        # 3. Generate mean-reversion strategies (quick turnaround)
        mean_reversion_strategies = self._generate_mean_reversion_strategies()
        strategies.extend(mean_reversion_strategies)
        logger.info(f"Generated {len(mean_reversion_strategies)} mean-reversion strategies")
        
        # 4. Generate momentum strategies (trend following)
        momentum_strategies = self._generate_momentum_strategies()
        strategies.extend(momentum_strategies)
        logger.info(f"Generated {len(momentum_strategies)} momentum strategies")
        
        # 5. Generate breakout strategies
        breakout_strategies = self._generate_breakout_strategies()
        strategies.extend(breakout_strategies)
        logger.info(f"Generated {len(breakout_strategies)} breakout strategies")
        
        # Remove duplicates and limit total
        unique_strategies = self._remove_duplicate_strategies(strategies)
        max_strategies = self.config.get('rule_generation', {}).get('max_combinations', 2000)
        
        if len(unique_strategies) > max_strategies:
            # Prioritize by expected frequency
            unique_strategies = self._prioritize_by_frequency(unique_strategies)[:max_strategies]
        
        logger.info(f"Final strategy count: {len(unique_strategies)}")
        return unique_strategies
    
    def _generate_template_strategies(self) -> List[TradingStrategy]:
        """Generate strategies from predefined templates"""
        strategies = []
        templates = self.config.get('strategy_generation', {}).get('template_strategies', [])
        
        for i, template in enumerate(templates):
            try:
                strategy = TradingStrategy(
                    strategy_id=f"template_{i+1}",
                    name=template['name'],
                    description=f"Template strategy: {template['name']}",
                    entry_conditions=[
                        RuleCondition(
                            rule_name=rule,
                            rule_type='entry',
                            description=f"Entry rule: {rule}",
                            parameters=template.get('parameters', {}),
                            indicator_dependencies=self._get_indicator_dependencies(rule)
                        ) for rule in template['entry_rules']
                    ],
                    exit_conditions=[
                        RuleCondition(
                            rule_name=rule,
                            rule_type='exit',
                            description=f"Exit rule: {rule}",
                            parameters=template.get('parameters', {}),
                            indicator_dependencies=self._get_indicator_dependencies(rule)
                        ) for rule in template['exit_rules']
                    ],
                    entry_logic='AND',
                    exit_logic='OR',
                    parameters=template.get('parameters', {}),
                    required_indicators=self._get_required_indicators(template['entry_rules'] + template['exit_rules']),
                    complexity_score=len(template['entry_rules']) + len(template['exit_rules'])
                )
                strategies.append(strategy)
            except Exception as e:
                logger.warning(f"Failed to create template strategy {template.get('name', 'unknown')}: {e}")
        
        return strategies
    
    def _generate_short_timeframe_strategies(self) -> List[TradingStrategy]:
        """Generate strategies with short timeframe indicators for frequent signals"""
        strategies = []
        
        # Fast moving average strategies
        fast_ma_combinations = [
            (['price_above_sma'], ['price_below_sma'], {'sma_window': 5}),
            (['price_above_sma'], ['price_below_sma'], {'sma_window': 10}),
            (['ema_crossover_bullish'], ['ema_crossover_bearish'], {'fast_ema': 5, 'slow_ema': 15}),
            (['ema_crossover_bullish'], ['ema_crossover_bearish'], {'fast_ema': 8, 'slow_ema': 21}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(fast_ma_combinations):
            strategy = self._create_strategy_from_rules(
                f"fast_ma_{i+1}",
                f"Fast Moving Average Strategy {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        # Fast RSI strategies
        fast_rsi_combinations = [
            (['rsi_oversold'], ['rsi_overbought'], {'rsi_window': 7, 'oversold_level': 30, 'overbought_level': 70}),
            (['rsi_oversold'], ['rsi_momentum_up'], {'rsi_window': 9, 'oversold_level': 25}),
            (['rsi_midline_cross_up'], ['rsi_midline_cross_down'], {'rsi_window': 7}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(fast_rsi_combinations):
            strategy = self._create_strategy_from_rules(
                f"fast_rsi_{i+1}",
                f"Fast RSI Strategy {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        return strategies
    
    def _generate_mean_reversion_strategies(self) -> List[TradingStrategy]:
        """Generate mean-reversion strategies for quick turnaround"""
        strategies = []
        
        # Bollinger Band mean reversion
        bb_combinations = [
            (['bb_lower_touch'], ['bb_middle_cross_up'], {'bb_window': 15, 'bb_std': 2.0}),
            (['bb_lower_touch'], ['bb_upper_touch'], {'bb_window': 10, 'bb_std': 1.5}),
            (['bb_upper_touch'], ['bb_middle_cross_down'], {'bb_window': 20, 'bb_std': 2.0}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(bb_combinations):
            strategy = self._create_strategy_from_rules(
                f"bb_reversion_{i+1}",
                f"Bollinger Band Mean Reversion {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        # RSI mean reversion
        rsi_reversion_combinations = [
            (['rsi_oversold'], ['rsi_midline_cross_up'], {'rsi_window': 14, 'oversold_level': 30}),
            (['rsi_overbought'], ['rsi_midline_cross_down'], {'rsi_window': 14, 'overbought_level': 70}),
            (['rsi_oversold', 'bb_lower_touch'], ['rsi_momentum_up'], {'rsi_window': 9, 'oversold_level': 25, 'bb_window': 15, 'bb_std': 2.0}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(rsi_reversion_combinations):
            strategy = self._create_strategy_from_rules(
                f"rsi_reversion_{i+1}",
                f"RSI Mean Reversion {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        return strategies
    
    def _generate_momentum_strategies(self) -> List[TradingStrategy]:
        """Generate momentum strategies for trending markets"""
        strategies = []
        
        # MACD momentum
        macd_combinations = [
            (['macd_bullish_crossover'], ['macd_bearish_crossover'], {'macd_fast': 5, 'macd_slow': 16, 'macd_signal': 5}),
            (['macd_zero_cross_up'], ['macd_zero_cross_down'], {'macd_fast': 8, 'macd_slow': 21, 'macd_signal': 7}),
            (['macd_histogram_rising'], ['macd_bearish_crossover'], {'macd_fast': 12, 'macd_slow': 26, 'macd_signal': 9}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(macd_combinations):
            strategy = self._create_strategy_from_rules(
                f"macd_momentum_{i+1}",
                f"MACD Momentum Strategy {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        # Multi-indicator momentum
        multi_momentum_combinations = [
            (['rsi_momentum_up', 'macd_bullish_crossover'], ['rsi_overbought'], 
             {'rsi_window': 9, 'macd_fast': 5, 'macd_slow': 16, 'macd_signal': 5, 'overbought_level': 75}),
            (['ema_crossover_bullish', 'volume_spike'], ['ema_crossover_bearish'], 
             {'fast_ema': 8, 'slow_ema': 21, 'volume_multiplier': 1.5, 'volume_window': 10}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(multi_momentum_combinations):
            strategy = self._create_strategy_from_rules(
                f"multi_momentum_{i+1}",
                f"Multi-Indicator Momentum {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        return strategies
    
    def _generate_breakout_strategies(self) -> List[TradingStrategy]:
        """Generate breakout strategies for volatile moves"""
        strategies = []
        
        # Simple breakout strategies
        breakout_combinations = [
            (['breakout_high'], ['breakdown_low'], {'lookback_period': 5}),
            (['breakout_high', 'volume_spike'], ['rsi_overbought'], 
             {'lookback_period': 10, 'volume_multiplier': 2.0, 'volume_window': 10, 'rsi_window': 14, 'overbought_level': 80}),
            (['bb_upper_touch', 'volume_confirmation'], ['bb_middle_cross_down'], 
             {'bb_window': 15, 'bb_std': 2.0, 'volume_multiplier': 1.5, 'volume_window': 10}),
        ]
        
        for i, (entry_rules, exit_rules, params) in enumerate(breakout_combinations):
            strategy = self._create_strategy_from_rules(
                f"breakout_{i+1}",
                f"Breakout Strategy {i+1}",
                entry_rules,
                exit_rules,
                params
            )
            if strategy:
                strategies.append(strategy)
        
        return strategies
    
    def _create_strategy_from_rules(self, strategy_id: str, name: str, entry_rules: List[str], 
                                  exit_rules: List[str], parameters: Dict) -> Optional[TradingStrategy]:
        """Create a strategy from rule lists"""
        try:
            entry_conditions = []
            exit_conditions = []
            required_indicators = set()
            
            for rule in entry_rules:
                condition = RuleCondition(
                    rule_name=rule,
                    rule_type='entry',
                    description=f"Entry rule: {rule}",
                    parameters=parameters,
                    indicator_dependencies=self._get_indicator_dependencies(rule)
                )
                entry_conditions.append(condition)
                required_indicators.update(condition.indicator_dependencies)
            
            for rule in exit_rules:
                condition = RuleCondition(
                    rule_name=rule,
                    rule_type='exit',
                    description=f"Exit rule: {rule}",
                    parameters=parameters,
                    indicator_dependencies=self._get_indicator_dependencies(rule)
                )
                exit_conditions.append(condition)
                required_indicators.update(condition.indicator_dependencies)
            
            return TradingStrategy(
                strategy_id=strategy_id,
                name=name,
                description=f"Generated strategy: {name}",
                entry_conditions=entry_conditions,
                exit_conditions=exit_conditions,
                entry_logic='AND' if len(entry_conditions) > 1 else 'SINGLE',
                exit_logic='OR' if len(exit_conditions) > 1 else 'SINGLE',
                parameters=parameters,
                required_indicators=list(required_indicators),
                complexity_score=len(entry_conditions) + len(exit_conditions)
            )
        except Exception as e:
            logger.warning(f"Failed to create strategy {strategy_id}: {e}")
            return None
    
    def _get_indicator_dependencies(self, rule_name: str) -> List[str]:
        """Get indicator dependencies for a rule"""
        dependencies_map = {
            'price_above_sma': ['sma'],
            'price_below_sma': ['sma'],
            'sma_crossover_bullish': ['sma'],
            'sma_crossover_bearish': ['sma'],
            'ema_crossover_bullish': ['ema'],
            'ema_crossover_bearish': ['ema'],
            'rsi_oversold': ['rsi'],
            'rsi_overbought': ['rsi'],
            'rsi_momentum_up': ['rsi'],
            'rsi_momentum_down': ['rsi'],
            'rsi_midline_cross_up': ['rsi'],
            'rsi_midline_cross_down': ['rsi'],
            'stoch_oversold': ['stochastic'],
            'stoch_overbought': ['stochastic'],
            'stoch_k_d_crossover': ['stochastic'],
            'williams_r_oversold': ['williams_r'],
            'williams_r_overbought': ['williams_r'],
            'macd_bullish_crossover': ['macd'],
            'macd_bearish_crossover': ['macd'],
            'macd_zero_cross_up': ['macd'],
            'macd_zero_cross_down': ['macd'],
            'macd_histogram_rising': ['macd'],
            'bb_lower_touch': ['bollinger_bands'],
            'bb_upper_touch': ['bollinger_bands'],
            'bb_middle_cross_up': ['bollinger_bands'],
            'bb_middle_cross_down': ['bollinger_bands'],
            'bb_squeeze': ['bollinger_bands'],
            'breakout_high': [],
            'breakdown_low': [],
            'volume_spike': [],
            'volume_confirmation': [],
            'psar_bullish_flip': ['parabolic_sar'],
            'psar_bearish_flip': ['parabolic_sar'],
            'higher_high': [],
            'lower_low': [],
            'gap_up': [],
            'gap_down': []
        }
        
        return dependencies_map.get(rule_name, [])
    
    def _get_required_indicators(self, rules: List[str]) -> List[str]:
        """Get all required indicators for a list of rules"""
        indicators = set()
        for rule in rules:
            indicators.update(self._get_indicator_dependencies(rule))
        return list(indicators)
    
    def _remove_duplicate_strategies(self, strategies: List[TradingStrategy]) -> List[TradingStrategy]:
        """Remove duplicate strategies based on rules and parameters"""
        unique_strategies = []
        seen_signatures = set()
        
        for strategy in strategies:
            # Create signature based on rules and key parameters
            entry_rules = sorted([c.rule_name for c in strategy.entry_conditions])
            exit_rules = sorted([c.rule_name for c in strategy.exit_conditions])
            key_params = sorted([(k, v) for k, v in strategy.parameters.items() if k in ['rsi_window', 'sma_window', 'ema_window', 'bb_window']])
            
            signature = (tuple(entry_rules), tuple(exit_rules), tuple(key_params))
            
            if signature not in seen_signatures:
                seen_signatures.add(signature)
                unique_strategies.append(strategy)
        
        return unique_strategies
    
    def _prioritize_by_frequency(self, strategies: List[TradingStrategy]) -> List[TradingStrategy]:
        """Prioritize strategies by expected signal frequency"""
        # Score strategies based on expected frequency
        scored_strategies = []
        
        for strategy in strategies:
            frequency_score = self._estimate_frequency_score(strategy)
            scored_strategies.append((frequency_score, strategy))
        
        # Sort by frequency score (higher is better for weekly trading)
        scored_strategies.sort(key=lambda x: x[0], reverse=True)
        
        return [strategy for _, strategy in scored_strategies]
    
    def _estimate_frequency_score(self, strategy: TradingStrategy) -> float:
        """Estimate frequency score for a strategy"""
        score = 0.0
        
        # Score based on indicator types (faster indicators = higher score)
        for condition in strategy.entry_conditions + strategy.exit_conditions:
            if 'rsi' in condition.rule_name:
                rsi_window = condition.parameters.get('rsi_window', 14)
                score += max(0, (20 - rsi_window) / 20)  # Shorter RSI = higher score
            
            if 'sma' in condition.rule_name or 'ema' in condition.rule_name:
                window = condition.parameters.get('sma_window', condition.parameters.get('ema_window', 20))
                score += max(0, (30 - window) / 30)  # Shorter MA = higher score
            
            if 'macd' in condition.rule_name:
                fast_period = condition.parameters.get('macd_fast', 12)
                score += max(0, (15 - fast_period) / 15)  # Faster MACD = higher score
            
            if 'bb' in condition.rule_name:
                bb_window = condition.parameters.get('bb_window', 20)
                score += max(0, (25 - bb_window) / 25)  # Shorter BB = higher score
        
        # Bonus for simple strategies (fewer conditions = more frequent signals)
        total_conditions = len(strategy.entry_conditions) + len(strategy.exit_conditions)
        score += max(0, (6 - total_conditions) / 6)
        
        return score

def create_optimized_filters(analysis_results: Dict = None) -> Dict:
    """Create optimized performance filters based on analysis results"""
    
    # Default optimized filters for weekly trading
    optimized_filters = {
        'min_trades': 2,  # Very low minimum
        'min_win_rate': 0.20,  # 20% win rate acceptable
        'min_profit_factor': 0.8,  # Allow some losing strategies
        'max_drawdown': 0.50,  # Higher drawdown tolerance
        'min_trades_per_week': 0.5,  # At least 1 trade every 2 weeks
        'max_avg_holding_period': 10  # Max 10 days holding
    }
    
    # If we have analysis results, adjust filters based on data
    if analysis_results and 'metric_distributions' in analysis_results:
        distributions = analysis_results['metric_distributions']
        
        # Adjust min_trades based on 25th percentile
        if 'total_trades' in distributions:
            trades_25th = distributions['total_trades']['percentiles']['25th']
            optimized_filters['min_trades'] = max(1, int(trades_25th * 0.5))
        
        # Adjust win_rate based on 25th percentile
        if 'win_rate' in distributions:
            wr_25th = distributions['win_rate']['percentiles']['25th']
            optimized_filters['min_win_rate'] = max(0.15, wr_25th / 100 * 0.8)
        
        # Adjust profit_factor based on 25th percentile
        if 'profit_factor' in distributions:
            pf_25th = distributions['profit_factor']['percentiles']['25th']
            optimized_filters['min_profit_factor'] = max(0.5, pf_25th * 0.8)
        
        # Adjust drawdown based on 75th percentile
        if 'max_drawdown' in distributions:
            dd_75th = abs(distributions['max_drawdown']['percentiles']['75th'])
            optimized_filters['max_drawdown'] = min(0.60, dd_75th / 100 * 1.2)
    
    return optimized_filters

if __name__ == "__main__":
    # Test the enhanced generator
    config_path = Path("config_weekly_optimized.yaml")
    
    if config_path.exists():
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        generator = WeeklyOptimizedGenerator(config)
        strategies = generator.generate_weekly_optimized_strategies()
        
        print(f"Generated {len(strategies)} weekly-optimized strategies")
        
        # Save strategies for testing
        strategies_data = [strategy.to_dict() for strategy in strategies]
        with open('weekly_optimized_strategies.json', 'w') as f:
            json.dump(strategies_data, f, indent=2)
        
        print("Strategies saved to weekly_optimized_strategies.json")
    else:
        print(f"Config file {config_path} not found")
