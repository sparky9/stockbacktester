#!/usr/bin/env python3
"""
Debug script to isolate strategy generation issues
"""

import sys
import os
import yaml
import logging
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path
sys.path.append('/home/ubuntu')

# Configure detailed logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/ubuntu/debug.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def test_date_validation():
    """Test date validation function"""
    print("=== Testing Date Validation ===")
    
    from gui_app.default_configs import DefaultConfigurations
    
    # Test cases
    today = datetime.now().date()
    future_date1 = today + timedelta(days=30)
    future_date2 = today + timedelta(days=60)
    
    test_cases = [
        ("2024-01-01", "2024-06-01", True),  # Valid past dates
        (future_date1.strftime('%Y-%m-%d'), future_date2.strftime('%Y-%m-%d'), False),  # Future dates (should fail)
        ("2024-06-01", "2024-01-01", False),  # Start after end
        ("2024-01-01", "2024-01-15", False),  # Too short range
    ]
    
    for start, end, expected_valid in test_cases:
        is_valid, message = DefaultConfigurations.validate_date_range(start, end)
        status = "✓" if is_valid == expected_valid else "✗"
        print(f"{status} {start} to {end}: {message}")
        
        if is_valid != expected_valid:
            print(f"  ERROR: Expected {expected_valid}, got {is_valid}")

def test_config_loading():
    """Test configuration loading"""
    print("\n=== Testing Configuration Loading ===")
    
    config_file = Path('/home/ubuntu/config_default.yaml')
    if not config_file.exists():
        print("✗ Default config file not found!")
        return None
    
    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        print("✓ Configuration loaded successfully")
        
        # Check key sections
        sections = ['technical_indicators', 'rule_definitions', 'rule_generation', 'backtesting']
        for section in sections:
            if section in config:
                print(f"✓ Found section: {section}")
            else:
                print(f"✗ Missing section: {section}")
        
        # Check indicators
        indicators = config.get('technical_indicators', {})
        enabled_indicators = [name for name, settings in indicators.items() 
                            if settings.get('enabled', True)]
        print(f"✓ Enabled indicators: {len(enabled_indicators)} - {enabled_indicators}")
        
        # Check rule definitions
        rules = config.get('rule_definitions', {})
        print(f"✓ Rule definitions: {len(rules)} rules")
        
        return config
        
    except Exception as e:
        print(f"✗ Failed to load config: {e}")
        return None

def test_strategy_generation(config):
    """Test strategy generation with minimal config"""
    print("\n=== Testing Strategy Generation ===")
    
    if not config:
        print("✗ No config provided")
        return
    
    try:
        from enhanced_rule_generator import StrategyGenerator
        
        # Create a minimal test config
        test_config = {
            'technical_indicators': {
                'sma': {
                    'enabled': True,
                    'parameter_ranges': {'window': [10, 20, 50]}
                },
                'rsi': {
                    'enabled': True,
                    'parameter_ranges': {
                        'window': [14, 21],
                        'overbought': [70, 80],
                        'oversold': [20, 30]
                    }
                },
                'macd': {
                    'enabled': True,
                    'parameter_ranges': {
                        'fast_period': [12],
                        'slow_period': [26],
                        'signal_period': [9]
                    }
                }
            },
            'rule_definitions': config.get('rule_definitions', {}),
            'rule_generation': {
                'max_combinations': 50,
                'generation_method': 'comprehensive',
                'entry_rules': {'min_conditions': 1, 'max_conditions': 2},
                'exit_rules': {'min_conditions': 1, 'max_conditions': 1}
            }
        }
        
        print("✓ Created test configuration")
        
        # Test strategy generator initialization
        generator = StrategyGenerator(test_config)
        print("✓ Strategy generator initialized")
        
        # Test rule library
        rule_variations = generator.rule_library.get_all_rule_variations()
        print(f"✓ Rule variations generated: {len(rule_variations)} rule types")
        
        for rule_name, variations in rule_variations.items():
            print(f"  - {rule_name}: {len(variations)} variations")
        
        # Test strategy generation
        print("\nGenerating strategies...")
        strategies = generator.generate_strategies(method='comprehensive')
        
        print(f"✓ Generated {len(strategies)} strategies")
        
        if strategies:
            # Show first strategy details
            first_strategy = strategies[0]
            print(f"\nFirst strategy example:")
            print(f"  ID: {first_strategy.strategy_id}")
            print(f"  Name: {first_strategy.name}")
            print(f"  Entry conditions: {len(first_strategy.entry_conditions)}")
            print(f"  Exit conditions: {len(first_strategy.exit_conditions)}")
            print(f"  Required indicators: {first_strategy.required_indicators}")
        else:
            print("✗ No strategies generated!")
            
            # Debug why no strategies were generated
            print("\nDebugging strategy generation failure...")
            
            # Check if rule variations exist
            all_entry_rules = []
            all_exit_rules = []
            
            for rule_name, variations in rule_variations.items():
                if generator._is_entry_rule(rule_name):
                    all_entry_rules.extend(variations)
                if generator._is_exit_rule(rule_name):
                    all_exit_rules.extend(variations)
            
            print(f"  Entry rules available: {len(all_entry_rules)}")
            print(f"  Exit rules available: {len(all_exit_rules)}")
            
            if not all_entry_rules:
                print("  ✗ No entry rules found!")
            if not all_exit_rules:
                print("  ✗ No exit rules found!")
        
        return strategies
        
    except Exception as e:
        print(f"✗ Strategy generation failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_data_fetching():
    """Test data fetching functionality"""
    print("\n=== Testing Data Fetching ===")
    
    try:
        from advanced_stock_analyzer_enhanced import AdaptiveTimeframeManager
        
        # Test with a known good ticker and date range
        ticker = "AAPL"
        start_date = "2024-01-01"
        end_date = "2024-06-01"
        
        print(f"Fetching data for {ticker} from {start_date} to {end_date}")
        
        timeframe_manager = AdaptiveTimeframeManager(ticker)
        data, timeframe = timeframe_manager.fetch_adaptive_data(start_date, end_date)
        
        if data.empty:
            print("✗ No data fetched!")
        else:
            print(f"✓ Fetched {len(data)} {timeframe} candles")
            print(f"  Date range: {data.index[0]} to {data.index[-1]}")
            print(f"  Columns: {list(data.columns)}")
        
        return not data.empty
        
    except Exception as e:
        print(f"✗ Data fetching failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all debug tests"""
    print("Enhanced Stock Analyzer - Debug Script")
    print("=" * 50)
    
    # Test 1: Date validation
    test_date_validation()
    
    # Test 2: Configuration loading
    config = test_config_loading()
    
    # Test 3: Strategy generation
    strategies = test_strategy_generation(config)
    
    # Test 4: Data fetching
    data_ok = test_data_fetching()
    
    # Summary
    print("\n" + "=" * 50)
    print("DEBUG SUMMARY:")
    print(f"✓ Configuration: {'OK' if config else 'FAILED'}")
    print(f"✓ Strategy Generation: {'OK' if strategies else 'FAILED'}")
    print(f"✓ Data Fetching: {'OK' if data_ok else 'FAILED'}")
    
    if not strategies:
        print("\n🔍 MAIN ISSUE: Strategy generation is failing!")
        print("This is likely the root cause of the GUI problems.")
    
    print(f"\nDetailed logs written to: /home/ubuntu/debug.log")

if __name__ == "__main__":
    main()
