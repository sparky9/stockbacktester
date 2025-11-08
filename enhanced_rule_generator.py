#!/usr/bin/env python3
"""
Enhanced Rule Generator System
Generates thousands of trading rule combinations automatically

This system can create 1000+ unique trading strategies by:
1. Combining different entry/exit rules
2. Varying technical indicator parameters
3. Creating logical combinations of conditions
4. Filtering valid and sensible combinations

Author: Enhanced Stock Analyzer
"""

import yaml
import json
import itertools
import random
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass, asdict
import pandas as pd
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class RuleCondition:
    """Represents a single trading rule condition"""
    rule_name: str
    rule_type: str  # 'entry' or 'exit'
    description: str
    parameters: Dict[str, Any]
    indicator_dependencies: List[str]
    
    def __hash__(self):
        return hash((self.rule_name, str(sorted(self.parameters.items()))))

@dataclass
class TradingStrategy:
    """Represents a complete trading strategy"""
    strategy_id: str
    name: str
    description: str
    entry_conditions: List[RuleCondition]
    exit_conditions: List[RuleCondition]
    entry_logic: str  # 'AND', 'OR', etc.
    exit_logic: str
    parameters: Dict[str, Any]
    required_indicators: List[str]
    complexity_score: float
    
    def to_dict(self):
        return asdict(self)

class ParameterExpander:
    """Expands parameter ranges into specific values"""
    
    @staticmethod
    def expand_parameter_ranges(config: Dict[str, Any]) -> Dict[str, List[Any]]:
        """Convert parameter ranges to lists of specific values"""
        expanded = {}
        
        for indicator, settings in config.get('technical_indicators', {}).items():
            if not settings.get('enabled', True):
                continue
                
            expanded[indicator] = {}
            param_ranges = settings.get('parameter_ranges', {})
            
            for param, values in param_ranges.items():
                if isinstance(values, list):
                    expanded[indicator][param] = values
                elif isinstance(values, dict):
                    # Handle range definitions like {min: 10, max: 50, step: 10}
                    if 'min' in values and 'max' in values:
                        step = values.get('step', 1)
                        expanded[indicator][param] = list(range(
                            values['min'], values['max'] + 1, step
                        ))
                    else:
                        expanded[indicator][param] = [values]
                else:
                    expanded[indicator][param] = [values]
        
        return expanded

class RuleLibrary:
    """Library of all available trading rules"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.rule_definitions = config.get('rule_definitions', {})
        self.parameter_ranges = ParameterExpander.expand_parameter_ranges(config)
        
    def get_all_rule_variations(self) -> Dict[str, List[RuleCondition]]:
        """Generate all possible variations of each rule with different parameters"""
        rule_variations = {}
        
        for rule_name, rule_def in self.rule_definitions.items():
            variations = []
            rule_params = rule_def.get('parameters', [])
            
            if not rule_params:
                # Rule has no parameters
                condition = RuleCondition(
                    rule_name=rule_name,
                    rule_type='both',  # Can be used for entry or exit
                    description=rule_def.get('description', ''),
                    parameters={},
                    indicator_dependencies=self._get_indicator_dependencies(rule_name)
                )
                variations.append(condition)
            else:
                # Generate all parameter combinations
                param_combinations = self._generate_parameter_combinations(rule_params)
                
                for param_combo in param_combinations:
                    condition = RuleCondition(
                        rule_name=rule_name,
                        rule_type='both',
                        description=rule_def.get('description', ''),
                        parameters=param_combo,
                        indicator_dependencies=self._get_indicator_dependencies(rule_name)
                    )
                    variations.append(condition)
            
            rule_variations[rule_name] = variations
        
        return rule_variations
    
    def _generate_parameter_combinations(self, rule_params: List[str]) -> List[Dict[str, Any]]:
        """Generate all combinations of parameters for a rule"""
        param_combinations = []
        param_values = []
        param_names = []
        
        for param in rule_params:
            values = self._get_parameter_values(param)
            if values:
                param_values.append(values)
                param_names.append(param)
        
        if not param_values:
            return [{}]
        
        # Generate cartesian product of all parameter combinations
        for combination in itertools.product(*param_values):
            param_dict = dict(zip(param_names, combination))
            param_combinations.append(param_dict)
        
        return param_combinations
    
    def _get_parameter_values(self, param_name: str) -> List[Any]:
        """Get possible values for a parameter"""
        # Map parameter names to indicator configurations
        param_mapping = {
            'sma_window': 'sma.window',
            'ema_window': 'ema.window', 
            'fast_ema': 'ema.window',
            'slow_ema': 'ema.window',
            'rsi_window': 'rsi.window',
            'rsi_overbought': 'rsi.overbought',
            'rsi_oversold': 'rsi.oversold',
            'overbought_level': 'rsi.overbought',
            'oversold_level': 'rsi.oversold',
            'stoch_k': 'stochastic.k_window',
            'stoch_d': 'stochastic.d_window',
            'macd_fast': 'macd.fast_period',
            'macd_slow': 'macd.slow_period',
            'macd_signal': 'macd.signal_period',
            'bb_window': 'bollinger_bands.window',
            'bb_std': 'bollinger_bands.std_dev',
            'atr_window': 'atr.window',
            'atr_multiple': 'atr.multiplier',
            'cmf_window': 'cmf.window',
            'volume_window': '20',  # Default volume window
            'volume_multiplier': '[1.2, 1.5, 2.0, 2.5]',
            'lookback_period': '[10, 15, 20, 25, 30]'
        }
        
        if param_name in param_mapping:
            mapping = param_mapping[param_name]
            
            # Handle direct value lists
            if mapping.startswith('['):
                return eval(mapping)
            
            # Handle indicator parameter references
            if '.' in mapping:
                indicator, param = mapping.split('.')
                return self.parameter_ranges.get(indicator, {}).get(param, [])
        
        # Default values for unmapped parameters
        default_values = {
            'lookback_period': [10, 15, 20, 25, 30],
            'volume_multiplier': [1.2, 1.5, 2.0, 2.5],
            'threshold': [0.01, 0.02, 0.05],
            'period': [10, 14, 20]
        }
        
        return default_values.get(param_name, [1])
    
    def _get_indicator_dependencies(self, rule_name: str) -> List[str]:
        """Determine which indicators a rule depends on"""
        dependencies = {
            'price_above_sma': ['sma'],
            'price_below_sma': ['sma'],
            'ema_crossover_bullish': ['ema'],
            'ema_crossover_bearish': ['ema'],
            'rsi_oversold': ['rsi'],
            'rsi_overbought': ['rsi'],
            'rsi_rising': ['rsi'],
            'rsi_falling': ['rsi'],
            'stoch_oversold': ['stochastic'],
            'stoch_overbought': ['stochastic'],
            'macd_bullish_crossover': ['macd'],
            'macd_bearish_crossover': ['macd'],
            'macd_positive': ['macd'],
            'price_touches_bb_lower': ['bollinger_bands'],
            'price_touches_bb_upper': ['bollinger_bands'],
            'bb_squeeze': ['bollinger_bands'],
            'volume_surge': ['volume'],
            'cmf_positive': ['cmf'],
            'cmf_negative': ['cmf'],
            'breakout_high': ['price'],
            'breakdown_low': ['price'],
            'inside_bar': ['price'],
            'outside_bar': ['price']
        }
        
        return dependencies.get(rule_name, ['price'])

class StrategyGenerator:
    """Generates thousands of unique trading strategies"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.rule_library = RuleLibrary(config)
        self.generation_config = config.get('rule_generation', {})
        self.max_combinations = self.generation_config.get('max_combinations', 1000)
        
    def generate_strategies(self, method: str = 'comprehensive') -> List[TradingStrategy]:
        """Generate trading strategies using specified method"""
        
        logger.info(f"Generating strategies using {method} method...")
        
        if method == 'comprehensive':
            return self._generate_comprehensive_strategies()
        elif method == 'random':
            return self._generate_random_strategies()
        elif method == 'template_based':
            return self._generate_template_strategies()
        elif method == 'mixed':
            # Mixed method: combine comprehensive and random
            strategies = []
            strategies.extend(self._generate_comprehensive_strategies()[:self.max_combinations//2])
            strategies.extend(self._generate_random_strategies()[:self.max_combinations//2])
            return strategies[:self.max_combinations]
        else:
            raise ValueError(f"Unknown generation method: {method}")
    
    def _generate_comprehensive_strategies(self) -> List[TradingStrategy]:
        """Generate comprehensive set of strategies covering all rule combinations"""
        strategies = []
        all_rule_variations = self.rule_library.get_all_rule_variations()
        
        # Get all unique rule conditions
        all_entry_rules = []
        all_exit_rules = []
        
        for rule_name, variations in all_rule_variations.items():
            # Categorize rules as primarily entry or exit
            if self._is_entry_rule(rule_name):
                all_entry_rules.extend(variations)
                logger.debug(f"Added {len(variations)} {rule_name} variations to entry rules")
            if self._is_exit_rule(rule_name):
                all_exit_rules.extend(variations)
                logger.debug(f"Added {len(variations)} {rule_name} variations to exit rules")
        
        logger.info(f"Generated {len(all_entry_rules)} entry rule variations")
        logger.info(f"Generated {len(all_exit_rules)} exit rule variations")
        
        if not all_entry_rules:
            logger.error("No entry rules found! Check rule categorization.")
            return []
        
        if not all_exit_rules:
            logger.error("No exit rules found! Check rule categorization.")
            return []
        
        # Generate strategy combinations
        strategy_count = 0
        entry_config = self.generation_config.get('entry_rules', {})
        exit_config = self.generation_config.get('exit_rules', {})
        
        min_entry = entry_config.get('min_conditions', 1)
        max_entry = entry_config.get('max_conditions', 3)
        min_exit = exit_config.get('min_conditions', 1)
        max_exit = exit_config.get('max_conditions', 2)
        
        # Generate combinations of different sizes
        for entry_size in range(min_entry, max_entry + 1):
            for exit_size in range(min_exit, max_exit + 1):
                
                logger.info(f"Generating strategies with {entry_size} entry conditions and {exit_size} exit conditions")
                
                # Calculate total possible combinations
                from math import comb
                try:
                    total_entry_combos = comb(len(all_entry_rules), entry_size)
                    total_exit_combos = comb(len(all_exit_rules), exit_size)
                    logger.info(f"Possible combinations: {total_entry_combos} entry × {total_exit_combos} exit = {total_entry_combos * total_exit_combos}")
                except (ValueError, OverflowError):
                    logger.warning(f"Cannot calculate combinations for entry_size={entry_size}, exit_size={exit_size}")
                    continue
                
                # Sample combinations to avoid explosion
                max_entry_combos = min(500, total_entry_combos)  # Increased from 1000
                max_exit_combos = min(500, total_exit_combos)    # Increased from 1000
                
                entry_combinations = list(itertools.islice(
                    itertools.combinations(all_entry_rules, entry_size), 
                    max_entry_combos
                ))
                exit_combinations = list(itertools.islice(
                    itertools.combinations(all_exit_rules, exit_size),
                    max_exit_combos
                ))
                
                logger.info(f"Sampled {len(entry_combinations)} entry combinations and {len(exit_combinations)} exit combinations")
                
                # Check if we have valid combinations
                if not entry_combinations or not exit_combinations:
                    logger.warning(f"No valid combinations for entry_size={entry_size}, exit_size={exit_size}")
                    continue
                
                # Calculate how many strategies to generate for this size combination
                remaining_strategies = self.max_combinations - strategy_count
                max_strategies_per_size = max(10, remaining_strategies // ((max_entry - min_entry + 1) * (max_exit - min_exit + 1)))
                
                # Sample strategy combinations more aggressively
                strategies_generated_this_size = 0
                max_attempts = min(max_strategies_per_size, len(entry_combinations) * len(exit_combinations))
                
                # Use random sampling to get diverse combinations
                for _ in range(max_attempts):
                    if strategy_count >= self.max_combinations:
                        break
                    
                    # Randomly select combinations
                    entry_combo = random.choice(entry_combinations)
                    exit_combo = random.choice(exit_combinations)
                    
                    # Create strategy
                    strategy = self._create_strategy(
                        entry_conditions=list(entry_combo),
                        exit_conditions=list(exit_combo),
                        strategy_id=f"strategy_{strategy_count:04d}"
                    )
                    
                    if self._is_valid_strategy(strategy):
                        strategies.append(strategy)
                        strategy_count += 1
                        strategies_generated_this_size += 1
                
                logger.info(f"Generated {strategies_generated_this_size} strategies for size combination ({entry_size}, {exit_size})")
                
                if strategy_count >= self.max_combinations:
                    break
            
            if strategy_count >= self.max_combinations:
                break
        
        logger.info(f"Generated {len(strategies)} comprehensive strategies")
        return strategies
    
    def _generate_random_strategies(self) -> List[TradingStrategy]:
        """Generate random combinations of rules"""
        strategies = []
        all_rule_variations = self.rule_library.get_all_rule_variations()
        
        # Flatten all rules
        all_entry_rules = []
        all_exit_rules = []
        
        for rule_name, variations in all_rule_variations.items():
            if self._is_entry_rule(rule_name):
                all_entry_rules.extend(variations)
            if self._is_exit_rule(rule_name):
                all_exit_rules.extend(variations)
        
        random.seed(self.generation_config.get('random_seed', 42))
        
        for i in range(self.max_combinations):
            # Random number of conditions
            num_entry = random.randint(1, 3)
            num_exit = random.randint(1, 2)
            
            # Random rule selection
            entry_conditions = random.sample(all_entry_rules, min(num_entry, len(all_entry_rules)))
            exit_conditions = random.sample(all_exit_rules, min(num_exit, len(all_exit_rules)))
            
            strategy = self._create_strategy(
                entry_conditions=entry_conditions,
                exit_conditions=exit_conditions,
                strategy_id=f"random_{i:04d}"
            )
            
            if self._is_valid_strategy(strategy):
                strategies.append(strategy)
        
        logger.info(f"Generated {len(strategies)} random strategies")
        return strategies
    
    def _generate_template_strategies(self) -> List[TradingStrategy]:
        """Generate strategies based on predefined templates"""
        strategies = []
        presets = self.config.get('strategy_presets', {})
        
        for preset_name, preset_config in presets.items():
            # Generate variations of each template
            template_strategies = self._expand_template(preset_name, preset_config)
            strategies.extend(template_strategies)
        
        logger.info(f"Generated {len(strategies)} template-based strategies")
        return strategies
    
    def _create_strategy(self, entry_conditions: List[RuleCondition], 
                        exit_conditions: List[RuleCondition], strategy_id: str) -> TradingStrategy:
        """Create a TradingStrategy object"""
        
        # Determine required indicators
        required_indicators = set()
        for condition in entry_conditions + exit_conditions:
            required_indicators.update(condition.indicator_dependencies)
        
        # Generate strategy name and description
        name = f"Strategy {strategy_id}"
        description_parts = []
        
        if len(entry_conditions) == 1:
            description_parts.append(f"Entry: {entry_conditions[0].description}")
        else:
            description_parts.append(f"Entry: {len(entry_conditions)} conditions")
        
        if len(exit_conditions) == 1:
            description_parts.append(f"Exit: {exit_conditions[0].description}")
        else:
            description_parts.append(f"Exit: {len(exit_conditions)} conditions")
        
        description = " | ".join(description_parts)
        
        # Calculate complexity score
        complexity = len(entry_conditions) + len(exit_conditions)
        complexity += len(required_indicators) * 0.1
        
        # Determine logic operators
        entry_logic = 'AND' if len(entry_conditions) > 1 else 'SINGLE'
        exit_logic = 'OR' if len(exit_conditions) > 1 else 'SINGLE'
        
        # Collect all parameters
        parameters = {}
        for condition in entry_conditions + exit_conditions:
            parameters.update(condition.parameters)
        
        return TradingStrategy(
            strategy_id=strategy_id,
            name=name,
            description=description,
            entry_conditions=entry_conditions,
            exit_conditions=exit_conditions,
            entry_logic=entry_logic,
            exit_logic=exit_logic,
            parameters=parameters,
            required_indicators=list(required_indicators),
            complexity_score=complexity
        )
    
    def _is_entry_rule(self, rule_name: str) -> bool:
        """Determine if a rule can be used for entry"""
        # Most rules can be used for entry - be more inclusive
        entry_rules = {
            'price_above_sma', 'price_below_sma', 'ema_crossover_bullish',
            'rsi_oversold', 'rsi_overbought', 'rsi_rising', 'rsi_falling',
            'stoch_oversold', 'stoch_overbought', 'williams_r_oversold', 'williams_r_overbought',
            'macd_bullish_crossover', 'macd_bearish_crossover', 'macd_positive', 'macd_negative',
            'price_touches_bb_lower', 'price_touches_bb_upper', 'bb_squeeze', 'bb_expansion',
            'volume_surge', 'volume_dry_up', 'cmf_positive', 'cmf_negative',
            'obv_rising', 'obv_falling', 'breakout_high', 'breakdown_low', 
            'inside_bar', 'outside_bar', 'higher_high', 'lower_low',
            'atr_expansion', 'atr_contraction'
        }
        return rule_name in entry_rules
    
    def _is_exit_rule(self, rule_name: str) -> bool:
        """Determine if a rule can be used for exit"""
        # Most rules can be used for exit - be more inclusive
        exit_rules = {
            'price_above_sma', 'price_below_sma', 'ema_crossover_bullish', 'ema_crossover_bearish',
            'rsi_oversold', 'rsi_overbought', 'rsi_rising', 'rsi_falling',
            'stoch_oversold', 'stoch_overbought', 'williams_r_oversold', 'williams_r_overbought',
            'macd_bullish_crossover', 'macd_bearish_crossover', 'macd_positive', 'macd_negative',
            'price_touches_bb_lower', 'price_touches_bb_upper', 'bb_squeeze', 'bb_expansion',
            'volume_surge', 'volume_dry_up', 'cmf_positive', 'cmf_negative',
            'obv_rising', 'obv_falling', 'breakout_high', 'breakdown_low',
            'inside_bar', 'outside_bar', 'higher_high', 'lower_low',
            'atr_expansion', 'atr_contraction'
        }
        return rule_name in exit_rules
    
    def _is_valid_strategy(self, strategy: TradingStrategy) -> bool:
        """Validate if a strategy makes logical sense"""
        
        # Check for contradictory conditions
        entry_rules = [c.rule_name for c in strategy.entry_conditions]
        exit_rules = [c.rule_name for c in strategy.exit_conditions]
        
        # Avoid contradictory entry conditions
        contradictory_pairs = [
            ('price_above_sma', 'price_below_sma'),
            ('rsi_overbought', 'rsi_oversold'),
            ('stoch_overbought', 'stoch_oversold'),
            ('ema_crossover_bullish', 'ema_crossover_bearish'),
            ('cmf_positive', 'cmf_negative')
        ]
        
        for rule1, rule2 in contradictory_pairs:
            if rule1 in entry_rules and rule2 in entry_rules:
                return False
            if rule1 in exit_rules and rule2 in exit_rules:
                return False
        
        # Ensure at least one meaningful entry and exit condition
        if len(strategy.entry_conditions) == 0 or len(strategy.exit_conditions) == 0:
            return False
        
        # Check parameter consistency (e.g., fast EMA < slow EMA)
        params = strategy.parameters
        if 'fast_ema' in params and 'slow_ema' in params:
            if params['fast_ema'] >= params['slow_ema']:
                return False
        
        return True
    
    def _expand_template(self, template_name: str, template_config: Dict) -> List[TradingStrategy]:
        """Expand a template into multiple strategy variations"""
        strategies = []
        
        # For now, just create the base template
        # In future, could create parameter variations
        
        entry_rule_names = template_config.get('entry_rules', [])
        exit_rule_names = template_config.get('exit_rules', [])
        base_params = template_config.get('parameters', {})
        
        # Create rule conditions from names
        entry_conditions = []
        exit_conditions = []
        
        all_variations = self.rule_library.get_all_rule_variations()
        
        for rule_name in entry_rule_names:
            if rule_name in all_variations:
                # Use first variation that matches base parameters
                for variation in all_variations[rule_name]:
                    if self._params_match(variation.parameters, base_params):
                        entry_conditions.append(variation)
                        break
                else:
                    # Use first variation if no exact match
                    entry_conditions.append(all_variations[rule_name][0])
        
        for rule_name in exit_rule_names:
            if rule_name in all_variations:
                for variation in all_variations[rule_name]:
                    if self._params_match(variation.parameters, base_params):
                        exit_conditions.append(variation)
                        break
                else:
                    exit_conditions.append(all_variations[rule_name][0])
        
        if entry_conditions and exit_conditions:
            strategy = self._create_strategy(
                entry_conditions=entry_conditions,
                exit_conditions=exit_conditions,
                strategy_id=f"template_{template_name}"
            )
            strategies.append(strategy)
        
        return strategies
    
    def _params_match(self, params1: Dict, params2: Dict) -> bool:
        """Check if parameter sets are compatible"""
        for key, value in params2.items():
            if key in params1 and params1[key] != value:
                return False
        return True

class StrategyExporter:
    """Export generated strategies in various formats"""
    
    @staticmethod
    def export_strategies(strategies: List[TradingStrategy], output_dir: str = "./strategies"):
        """Export strategies to files"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Export as JSON
        strategies_dict = [strategy.to_dict() for strategy in strategies]
        
        with open(output_path / "generated_strategies.json", 'w') as f:
            json.dump(strategies_dict, f, indent=2, default=str)
        
        # Export summary CSV
        summary_data = []
        for strategy in strategies:
            summary_data.append({
                'strategy_id': strategy.strategy_id,
                'name': strategy.name,
                'description': strategy.description,
                'num_entry_conditions': len(strategy.entry_conditions),
                'num_exit_conditions': len(strategy.exit_conditions),
                'complexity_score': strategy.complexity_score,
                'required_indicators': ', '.join(strategy.required_indicators)
            })
        
        pd.DataFrame(summary_data).to_csv(output_path / "strategy_summary.csv", index=False)
        
        # Export detailed rule breakdown
        rule_breakdown = []
        for strategy in strategies:
            for condition in strategy.entry_conditions:
                rule_breakdown.append({
                    'strategy_id': strategy.strategy_id,
                    'rule_type': 'entry',
                    'rule_name': condition.rule_name,
                    'description': condition.description,
                    'parameters': json.dumps(condition.parameters)
                })
            
            for condition in strategy.exit_conditions:
                rule_breakdown.append({
                    'strategy_id': strategy.strategy_id,
                    'rule_type': 'exit',
                    'rule_name': condition.rule_name,
                    'description': condition.description,
                    'parameters': json.dumps(condition.parameters)
                })
        
        pd.DataFrame(rule_breakdown).to_csv(output_path / "rule_breakdown.csv", index=False)
        
        logger.info(f"Exported {len(strategies)} strategies to {output_path}")
        
        return {
            'strategies_file': str(output_path / "generated_strategies.json"),
            'summary_file': str(output_path / "strategy_summary.csv"),
            'breakdown_file': str(output_path / "rule_breakdown.csv")
        }

def main():
    """Example usage of the rule generator"""
    
    # Load configuration
    with open('/home/ubuntu/config_system_design.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Create strategy generator
    generator = StrategyGenerator(config)
    
    # Generate strategies using different methods
    print("Generating comprehensive strategies...")
    comprehensive_strategies = generator.generate_strategies(method='comprehensive')
    
    print("Generating random strategies...")
    random_strategies = generator.generate_strategies(method='random')
    
    print("Generating template strategies...")
    template_strategies = generator.generate_strategies(method='template_based')
    
    # Combine all strategies
    all_strategies = comprehensive_strategies + random_strategies + template_strategies
    
    # Remove duplicates based on strategy content
    unique_strategies = []
    seen_combinations = set()
    
    for strategy in all_strategies:
        # Create a signature for the strategy
        entry_sig = frozenset((c.rule_name, frozenset(c.parameters.items())) for c in strategy.entry_conditions)
        exit_sig = frozenset((c.rule_name, frozenset(c.parameters.items())) for c in strategy.exit_conditions)
        signature = (entry_sig, exit_sig)
        
        if signature not in seen_combinations:
            seen_combinations.add(signature)
            unique_strategies.append(strategy)
    
    print(f"\nGenerated {len(unique_strategies)} unique strategies:")
    print(f"- Comprehensive: {len(comprehensive_strategies)}")
    print(f"- Random: {len(random_strategies)}")
    print(f"- Template-based: {len(template_strategies)}")
    
    # Export strategies
    export_info = StrategyExporter.export_strategies(unique_strategies)
    print(f"\nExported strategies to:")
    for file_type, file_path in export_info.items():
        print(f"- {file_type}: {file_path}")
    
    # Display sample strategies
    print(f"\nSample strategies:")
    for i, strategy in enumerate(unique_strategies[:5]):
        print(f"\n{i+1}. {strategy.name}")
        print(f"   Description: {strategy.description}")
        print(f"   Complexity: {strategy.complexity_score:.1f}")
        print(f"   Indicators: {', '.join(strategy.required_indicators)}")
        print(f"   Entry conditions: {len(strategy.entry_conditions)}")
        print(f"   Exit conditions: {len(strategy.exit_conditions)}")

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
                'entry_rules': ['price_above_ichimoku_cloud', 'tenkan_above_kijun', 'volume_above_average'],
                'exit_rules': ['price_below_ichimoku_cloud', 'tenkan_below_kijun'],
                'params': {}
            }
        ]
    
    def generate_signals(self, data: pd.DataFrame, rule_combo: Dict) -> pd.DataFrame:
        """Generate buy/sell signals based on rule combination"""
        
        # Initialize signals
        data = data.copy()
        data['signal'] = 0  # 0 = no signal, 1 = buy, -1 = sell
        
        # Simple rule-based signal generation
        # This is a simplified version - in practice, you'd implement each rule properly
        
        try:
            # Calculate basic indicators if not present
            if 'rsi' not in data.columns and 'Close' in data.columns:
                data['rsi'] = self._calculate_rsi(data['Close'])
            
            if 'sma_20' not in data.columns and 'Close' in data.columns:
                data['sma_20'] = data['Close'].rolling(window=20).mean()
            
            if 'sma_50' not in data.columns and 'Close' in data.columns:
                data['sma_50'] = data['Close'].rolling(window=50).mean()
            
            # Generate entry signals
            entry_signal = pd.Series(False, index=data.index)
            
            entry_rules = rule_combo.get('entry_rules', [])
            for rule in entry_rules:
                if rule == 'rsi_oversold' and 'rsi' in data.columns:
                    oversold_level = rule_combo.get('params', {}).get('rsi_oversold', 30)
                    entry_signal |= (data['rsi'] < oversold_level)
                
                elif rule == 'price_above_sma_20' and 'sma_20' in data.columns:
                    entry_signal |= (data['Close'] > data['sma_20'])
                
                elif rule == 'sma_20_above_sma_50' and 'sma_20' in data.columns and 'sma_50' in data.columns:
                    entry_signal |= (data['sma_20'] > data['sma_50'])
            
            # Generate exit signals
            exit_signal = pd.Series(False, index=data.index)
            
            exit_rules = rule_combo.get('exit_rules', [])
            for rule in exit_rules:
                if rule == 'rsi_overbought' and 'rsi' in data.columns:
                    overbought_level = rule_combo.get('params', {}).get('rsi_overbought', 70)
                    exit_signal |= (data['rsi'] > overbought_level)
                
                elif rule == 'price_below_sma_20' and 'sma_20' in data.columns:
                    exit_signal |= (data['Close'] < data['sma_20'])
                
                elif rule == 'sma_20_below_sma_50' and 'sma_20' in data.columns and 'sma_50' in data.columns:
                    exit_signal |= (data['sma_20'] < data['sma_50'])
            
            # Set signals in the expected format
            data.loc[entry_signal, 'signal'] = 1   # Buy signal
            data.loc[exit_signal, 'signal'] = -1   # Sell signal
            
        except Exception as e:
            logger.warning(f"Error generating signals for {rule_combo.get('name', 'unknown')}: {e}")
            # Return data with no signals if there's an error
            data['signal'] = 0
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def get_rule_combinations(self) -> List[Dict]:
        """Get all available rule combinations"""
        return self.rule_combinations

if __name__ == "__main__":
    main()
