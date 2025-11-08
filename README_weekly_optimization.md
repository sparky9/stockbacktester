
# Weekly Trading Optimization System

This enhanced system is designed to generate realistic trading strategies that provide **at least 1 trading opportunity per week** from high SCTR TSX stocks.

## 🎯 Key Improvements

### 1. **Realistic Performance Filters**
- **Min Trades**: Reduced from 5-10 to 2 (just need some activity)
- **Min Win Rate**: Reduced from 30% to 20% (acceptable if profit factor is good)
- **Min Profit Factor**: Reduced from 1.0-1.2 to 0.8 (allow some losing strategies with potential)
- **Max Drawdown**: Increased from 30% to 50% (higher tolerance for more opportunities)
- **New Filter**: Min trades per week (0.5 = at least 1 trade every 2 weeks)
- **New Filter**: Max holding period (10 days for weekly frequency)

### 2. **Enhanced Strategy Generation**
- **Template Strategies**: Pre-built fast-signal strategies
- **Short Timeframe Focus**: Indicators with shorter periods (5-15 vs 20-50)
- **Mean Reversion**: Quick turnaround strategies (Bollinger bounces, RSI reversals)
- **Momentum Strategies**: Fast MACD, EMA crossovers
- **Breakout Strategies**: Volume-confirmed breakouts

### 3. **TSX Market Optimizations**
- **Trading Hours**: Canadian market hours (9:30 AM - 4:00 PM ET)
- **Volatility Adjustments**: Higher ATR multipliers for TSX volatility
- **Volume Thresholds**: Adjusted for TSX liquidity characteristics
- **Currency Factor**: CAD considerations

### 4. **Failure Analysis Tools**
- **Detailed Reporting**: Shows exactly why strategies fail filters
- **Metric Distributions**: Understand the range of strategy performance
- **Filter Impact Analysis**: See which filters eliminate the most strategies
- **Optimization Recommendations**: Automatic suggestions for filter adjustments

## 📁 Files Overview

### Core Files
- `config_weekly_optimized.yaml` - Optimized configuration for weekly trading
- `enhanced_strategy_generator.py` - Enhanced generator with weekly focus
- `analyze_strategy_failures.py` - Failure analysis and reporting tool
- `run_weekly_optimization_tests.sh` - Comprehensive test suite

### Configuration Files
- `config_weekly_optimized.yaml` - Main weekly trading config
- `config_aggressive.yaml` - Existing aggressive config (reference)
- `config_comprehensive.yaml` - Existing comprehensive config (reference)

## 🚀 Quick Start

### 1. Run Single Stock Analysis
```bash
python3 enhanced_stock_analyzer_cli.py \
    --ticker APM.TO \
    --config config_weekly_optimized.yaml \
    --start-date 2023-01-01 \
    --end-date 2024-12-31
```

### 2. Run Comprehensive Test Suite
```bash
chmod +x run_weekly_optimization_tests.sh
./run_weekly_optimization_tests.sh
```

### 3. Analyze Failures (if needed)
```bash
python3 analyze_strategy_failures.py results.json config_weekly_optimized.yaml
```

## 📊 Expected Results

With the optimized system, you should see:

- **Higher Success Rates**: 15-30% of strategies should pass filters (vs 0% before)
- **Weekly Frequency**: Multiple strategies with ≥1 trade per week
- **Realistic Performance**: Strategies with 20-40% win rates but good profit factors
- **Diverse Approaches**: Mix of trend-following, mean-reversion, and breakout strategies

## 🔧 Customization

### Adjust Performance Filters
Edit `config_weekly_optimized.yaml`:
```yaml
performance_filters:
  min_trades: 2                    # Minimum number of trades
  min_win_rate: 0.20              # 20% win rate minimum
  min_profit_factor: 0.8          # Allow some losing strategies
  max_drawdown: 0.50              # 50% max drawdown
  min_trades_per_week: 0.5        # At least 1 trade every 2 weeks
  max_avg_holding_period: 10      # Max 10 days holding
```

### Add New Strategy Templates
Add to `strategy_generation.template_strategies` in config:
```yaml
- name: "Custom Strategy"
  entry_rules: ["rsi_oversold", "volume_spike"]
  exit_rules: ["rsi_overbought"]
  parameters:
    rsi_window: 7
    oversold_level: 25
    overbought_level: 75
    volume_multiplier: 2.0
```

### TSX-Specific Adjustments
Modify `tsx_optimizations` section:
```yaml
tsx_optimizations:
  indicator_adjustments:
    atr_multiplier_adjustment: 1.2    # Higher for TSX volatility
    volume_threshold_adjustment: 0.8   # Lower for TSX volume
    gap_threshold_adjustment: 1.1      # Adjust for TSX gaps
```

## 📈 Performance Monitoring

### Key Metrics to Watch
1. **Weekly Frequency Score**: Strategies generating ≥1 trade/week
2. **Success Rate**: Percentage of strategies passing filters
3. **Profit Factor Distribution**: Range of profit factors achieved
4. **Holding Period**: Average days in position

### Red Flags
- **0% Success Rate**: Filters too restrictive
- **No Weekly Capable Strategies**: Need shorter timeframes
- **All Strategies Similar**: Need more diversity in generation

## 🛠️ Troubleshooting

### Problem: Still 0 strategies passing filters
**Solution**: Run failure analysis and adjust filters based on recommendations
```bash
python3 analyze_strategy_failures.py results.json config_weekly_optimized.yaml
```

### Problem: Strategies too infrequent
**Solution**: 
1. Reduce indicator periods (5-10 instead of 20-50)
2. Add more mean-reversion strategies
3. Lower signal thresholds (RSI 25/75 instead of 30/70)

### Problem: Poor quality strategies
**Solution**:
1. Increase minimum profit factor
2. Add volume confirmation rules
3. Implement better risk management

## 📋 Test Results Interpretation

### Good Results
- 15-30% strategy success rate
- 5-10 weekly-capable strategies per stock
- Profit factors 0.8-2.0+
- Win rates 20-50%

### Needs Optimization
- <5% success rate → Relax filters
- 0 weekly-capable → Shorter timeframes
- All profit factors <0.8 → Better exit rules

## 🔄 Iterative Improvement

1. **Run Tests**: Use the test suite on multiple TSX stocks
2. **Analyze Results**: Review failure analysis reports
3. **Adjust Filters**: Based on metric distributions
4. **Refine Generation**: Add successful strategy patterns
5. **Validate**: Test on out-of-sample data

## 📞 Support

For issues or questions:
1. Check the failure analysis HTML reports
2. Review the summary report from test suite
3. Examine individual stock log files
4. Adjust configuration based on recommendations

The system is designed to be self-tuning through the failure analysis feedback loop.
