# Stock Backtester MCP Server

Transform your Stock Backtester into an AI-powered trading assistant! This Model Context Protocol (MCP) server enables Claude to interact with your backtesting system through natural conversation.

## 🎯 What is This?

The Stock Backtester MCP Server provides **10 powerful AI tools** that allow Claude to:

- 🔍 **Analyze strategies** in plain English ("Why does this RSI strategy work?")
- 📊 **Interpret results** with grades (A+ to F) and actionable insights
- 🐛 **Debug problems** with specific fixes ("My win rate is low, help!")
- 📈 **Analyze markets** and recommend trading approaches
- ⚙️ **Configure systems** through interactive wizards
- 📋 **Generate reports** for stakeholders, analysts, or researchers

Instead of manually analyzing CSV files and metrics, just **ask Claude** and get expert analysis instantly.

## 🚀 Quick Start

### Installation

```bash
cd mcp-server
pip install -r requirements.txt
```

### Running the Server

```bash
python src/server.py
```

### Configuration

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "stock-backtester": {
      "command": "python",
      "args": ["/path/to/stockbacktester/mcp-server/src/server.py"]
    }
  }
}
```

## 🛠️ Available Tools

### 1. Analysis Tools

#### `analyze_strategy`
Explains how a trading strategy works in plain English.

**Example:**
```
You: "Analyze my RSI mean reversion strategy"

Claude: [Uses analyze_strategy tool]
→ This strategy buys when RSI drops below 30 (oversold) and sells when RSI rises
  above 70 (overbought). It works because markets overreact - when panic selling
  pushes prices too low, buyers step in causing a bounce...

  Best conditions: Range-bound markets, moderate volatility
  Risk factors: Trend risk (catching falling knives), whipsaw risk...
```

#### `interpret_results`
Converts metrics into actionable insights with grades.

**Example:**
```
You: "My strategy has 42% win rate, 18% total return, 28% max drawdown"

Claude: [Uses interpret_results tool]
→ Grade: C+ (62/100)

  Strengths:
  • Decent returns: 18% total return
  • Controlled drawdown: 28% is manageable

  Weaknesses:
  • Low win rate: 42% means more losses than wins
  • Need higher profit factor to compensate

  Recommendation: HOLD/MODERATE - Acceptable but needs optimization

  Action Items:
  1. Tighten entry rules to improve win rate
  2. Add trend filters to avoid choppy markets
  3. Let winners run longer with trailing stops
```

#### `select_best_strategies`
Ranks strategies by performance score.

**Example:**
```
You: "Which of my 100 strategies should I trade?"

Claude: [Uses select_best_strategies tool with filters]
→ Top 10 strategies (filtered for Sharpe > 1.0, drawdown < 25%):

  1. MACD Trend + RSI Filter: Score 87/100, Grade A, 42% return
  2. Bollinger Band Mean Reversion: Score 82/100, Grade B+, 31% return
  3. Momentum Breakout: Score 79/100, Grade B, 38% return
  ...
```

#### `explain_indicator`
Educational explanations of technical indicators.

**Example:**
```
You: "Explain RSI at an intermediate level"

Claude: [Uses explain_indicator tool]
→ RSI (Relative Strength Index)

  Category: Momentum

  What it measures: Speed and magnitude of price changes, indicating overbought/oversold conditions

  Calculation: RSI = 100 - (100 / (1 + RS)), where RS = Avg Gain / Avg Loss over 14 periods

  Interpretation:
  • Above 70: Overbought - may be due for pullback
  • Below 30: Oversold - may bounce
  • Divergence: When RSI disagrees with price - signals reversal

  Use cases:
  • Mean reversion: Buy RSI < 30, sell RSI > 70
  • Trend confirmation: RSI > 50 in uptrends
  • Divergence trading...
```

### 2. Configuration Tools

#### `configure_system`
Interactive configuration wizard.

**Example:**
```
You: "Create a conservative daily trading config"

Claude: [Uses configure_system tool with risk_tolerance="Low", timeframe="daily"]
→ Generated Configuration:

  Profile: Low Risk - Daily

  Risk Management:
  • Max positions: 2
  • Position size: 15%
  • Stop loss: 5%
  • Max drawdown: 15%

  Strategy Generation:
  • 1000 strategies to test
  • Indicators: RSI, MACD, SMA, EMA, Bollinger Bands
  • Types: Mean Reversion, Trend Following

  Filters:
  • Min Sharpe: 1.2
  • Max drawdown: 15%
  • Min win rate: 55%

  Save as: config_low_daily.yaml
```

#### `validate_config`
Validates configurations with warnings.

**Example:**
```
You: "Validate my config file"

Claude: [Uses validate_config tool]
→ Validation Results:

  ✓ Valid: No errors found

  ⚠️ Warnings:
  • position_size_pct of 35% is very aggressive - consider reducing
  • min_sharpe_ratio of 2.0 is very high - may filter out all strategies

  💡 Suggestions:
  • Commission of 0% is unrealistic - add transaction costs
  • Consider using parallel processing for 5000+ strategies
```

#### `optimize_parameters`
Suggests parameter tuning.

**Example:**
```
You: "How can I optimize my RSI strategy for better Sharpe ratio?"

Claude: [Uses optimize_parameters tool with optimization_goal="sharpe"]
→ Parameter Optimization Suggestions:

  1. rsi_period: Current=14, Try: 10-20
     Reasoning: Lower values (10-12) more sensitive, higher (18-20) smoother
     Impact: Lower → more trades, Higher → fewer false signals

  2. rsi_thresholds: Current=30/70, Try: 25/75 or 20/80
     Reasoning: Tighter thresholds wait for more extreme conditions
     Impact: Fewer but stronger signals → higher win rate

  3. stop_loss: Current=5%, Try: 3-7%
     Reasoning: Optimize risk/reward for your win rate...
```

#### `assess_risks`
Plain English risk assessment.

**Example:**
```
You: "What are the risks of my momentum strategy?"

Claude: [Uses assess_risks tool]
→ Risk Assessment:

  Overall Risk: HIGH

  Risk Factors:
  • Reversal Risk: Momentum can reverse violently when everyone is on same side
  • High Volatility: Momentum stocks tend to be more volatile
  • Regime Risk: Performs terribly in mean-reverting markets
  • Concentration Risk: 30% position size is large

  Mitigation Strategies:
  • Monitor market regime - reduce exposure in bear markets
  • Use momentum with longer timeframes
  • Reduce position size to 15-20%
  • Add portfolio stop loss at 20% drawdown

  Recommended Position Sizing: 10-15% per trade
  Max Portfolio Allocation: 20%
  Stop Loss Recommendation: 7%
```

### 3. Debug Tools

#### `debug_strategy`
Diagnoses performance issues with specific fixes.

**Example:**
```
You: "My strategy only gets 0.2 trades per week, help!"

Claude: [Uses debug_strategy tool]
→ Debug Report:

  Issue: Low Trade Frequency [MEDIUM SEVERITY]

  Root Cause: Only 0.2 trades/week (10 total) means strategy is inactive most of
  the time. Entry conditions are too restrictive.

  Specific Fixes:
  1. Relax entry conditions: Change RSI oversold from < 25 to < 35
  2. Add alternative entry signals: Include Bollinger Band lower touches
  3. Trade multiple symbols: Run on 5-10 stocks = 5-10x more trades
  4. Switch to shorter timeframe: Use 4-hour instead of daily
  5. Reduce minimum holding period from 10 days to 5-7 days

  Expected Improvement: Could increase from 0.2 to 1-3 trades per week
```

#### `diagnose_performance`
Comprehensive diagnostics vs benchmarks.

**Example:**
```
You: "Why is my Sharpe ratio only 0.4?"

Claude: [Uses diagnose_performance tool]
→ Performance Diagnostics:

  Overall: Poor (2/5 criteria met) - Significant improvements needed

  Issue: Poor Risk-Adjusted Returns
  • Your Sharpe: 0.4 ✗
  • Benchmark: 0.8-1.5
  • Problem: Returns don't compensate for volatility

  Recommendations:
  1. Reduce position size from 25% to 15% → lowers volatility
  2. Focus on consistency over home runs → steady wins improve Sharpe
  3. Add stop losses → caps downside, reduces volatility
  4. Diversify across 5-10 uncorrelated assets → smooths returns
```

### 4. Market Analysis Tools

#### `analyze_market`
Full market analysis with regime classification.

**Example:**
```
You: "What's the current market regime for SPY?"

Claude: [Uses analyze_market tool for SPY]
→ Market Analysis for SPY:

  Regime: STRONG UPTREND
  Trend Strength: 42/100 (Strong)
  Volatility: Normal

  Why: Price 8% above 200-day MA, ADX at 32 (>30 = strong trend),
       20-day ROC +12% shows strong momentum

  Indicators:
  • RSI: 64.2 (bullish momentum)
  • MACD: 2.45 (above signal line - bullish)
  • ADX: 32.1 (strong trend)

  Strategy Recommendations:
  ⭐ TREND FOLLOWING: Perfect conditions. Use MACD or MA crossovers
  ✓ MOMENTUM: Strong upward momentum favors momentum strategies
  ✓ PULLBACK BUYING: Enter on dips to 20-day MA
  ✗ AVOID MEAN REVERSION: Don't fight the trend

  Support Levels: $445.20, $438.50, $430.00
  Resistance Levels: $458.00, $465.00, $470.00

  Position Sizing: Aggressive sizing supported - 24% positions (favorable conditions)
```

#### `assess_market_regime`
Quick regime check.

**Example:**
```
You: "Is AAPL in an uptrend or downtrend?"

Claude: [Uses assess_market_regime tool]
→ AAPL - Daily: UPTREND

  Explanation: Price above 50-day and 200-day MAs, ADX at 24 shows healthy trend

  Trading Recommendation: Long bias - look for pullback entries in uptrend
```

### 5. Report Generation Tools

#### `generate_report`
Creates formatted reports (Markdown, HTML, JSON).

**Example:**
```
You: "Generate an executive report of my top 10 strategies"

Claude: [Uses generate_report tool with report_type="executive", format="markdown"]
→
# Executive Strategy Performance Report

Generated: 2025-01-10 14:30:00

## Executive Summary

Analysis of 10 trading strategies reveals strong performance potential with
average returns of 28.4% and risk-adjusted returns (Sharpe ratio) of 1.23...

## Key Findings

• Returns: 9/10 strategies profitable, averaging 28.4% (best: 45.2%)
• Win Rate: Average 58.3% across all strategies
• Risk: Average maximum drawdown of 19.2%
• Diversity: 4 strategy types represented

...
```

#### `create_executive_summary`
Concise summary for stakeholders.

**Example:**
```
You: "Create an executive summary for my portfolio manager"

Claude: [Uses create_executive_summary tool]
→
Strategy Performance Summary - January 2025

Overall Grade: B+ (78/100)

Key Findings:
• Strong return potential: 24.3% average returns across strategies
• Superior risk-adjusted returns: 1.18 Sharpe ratio indicates good risk management
• Well-controlled risk: 18.7% average drawdown within acceptable limits
• Strategy portfolio includes 3 different approaches for diversification

Top Strategies:
1. MACD Trend + Volume Filter
2. RSI Mean Reversion with Trend Filter
3. Bollinger Breakout System

Recommendation: RECOMMENDED FOR DEPLOYMENT - Strategy performance meets
investment criteria. Proceed with live paper trading for 2-3 months to validate...

Next Steps:
1. Begin paper trading with top 3 strategies
2. Monitor performance vs backtest for 2-3 months
3. Set up automated performance monitoring
4. Review and adjust quarterly

Risk Summary: CONTROLLED RISK - 18.7% average drawdown within acceptable ranges
```

## 💬 Example Conversations

### Scenario 1: New User Learning

```
User: "I'm new to trading strategies. Can you explain what MACD is?"

Claude: [Uses explain_indicator tool]
The MACD (Moving Average Convergence Divergence) shows the relationship between
two moving averages. When the MACD line crosses above the signal line, it suggests
upward momentum is building - time to buy. [continues with full explanation]...

User: "How would I use that in a strategy?"

Claude: [Uses analyze_strategy tool for MACD strategy]
A MACD trend following strategy enters when MACD crosses above the signal line...
```

### Scenario 2: Debugging Poor Performance

```
User: "My strategy's win rate is only 35% and I'm losing money. What's wrong?"

Claude: [Uses debug_strategy tool]
I found several issues:

CRITICAL - Low Win Rate: 35% means 2 out of 3 trades lose. Your entry criteria
are not selective enough.

Specific Fixes:
1. Add trend filter - only trade in direction of 50-day MA
2. Tighten RSI threshold from 35 to 25
3. Add volume confirmation...

[Provides 5 more specific fixes with expected improvements]
```

### Scenario 3: Building a Strategy Portfolio

```
User: "I have 100 backtested strategies. Which should I actually trade?"

Claude: [Uses select_best_strategies with filters]
Filtering for Sharpe > 1.0 and drawdown < 25%, here are your top 10...

User: "Create an executive summary I can show my manager"

Claude: [Uses create_executive_summary]
[Generates comprehensive summary with grades, recommendations, risk assessment]

User: "What if the market enters a downtrend?"

Claude: [Uses analyze_market for current regime, then provides recommendations]
```

## 🏗️ Architecture

```
mcp-server/
├── src/
│   ├── server.py              # Main MCP server (570 lines)
│   ├── types/
│   │   └── schemas.py         # Type definitions (280 lines)
│   └── tools/
│       ├── analyze.py         # Analysis tools (900+ lines)
│       ├── configure.py       # Configuration tools (1000+ lines)
│       ├── debug.py           # Debug tools (1450+ lines)
│       ├── market.py          # Market analysis (1100+ lines)
│       └── report.py          # Report generation (1600+ lines)
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

**Total:** 6,900+ lines of code across 9 files

## 📊 Tool Categories

| Category | Tools | Lines of Code | Use Cases |
|----------|-------|---------------|-----------|
| **Analysis** | 4 tools | 900+ | Strategy explanation, result interpretation, ranking, education |
| **Configuration** | 4 tools | 1000+ | System setup, validation, optimization, risk assessment |
| **Debug** | 2 tools | 1450+ | Performance diagnosis, issue identification, fixes |
| **Market** | 2 tools | 1100+ | Regime classification, market analysis, trading recommendations |
| **Reporting** | 2 tools | 1600+ | Report generation, executive summaries |

## 🎓 Use Cases

### For Traders
- **Quick Analysis**: "Analyze my RSI strategy" → Get instant expert analysis
- **Debugging**: "Why is my win rate low?" → Get specific fixes
- **Market Checks**: "Is SPY trending or ranging?" → Get regime + recommendations

### For Analysts
- **Result Interpretation**: Convert raw metrics into insights
- **Comparative Analysis**: Rank and compare 100s of strategies
- **Detailed Reports**: Generate analyst-level reports

### For Portfolio Managers
- **Executive Summaries**: Get grades (A+ to F) and recommendations
- **Risk Assessment**: Understand risk exposures and mitigations
- **Deployment Decisions**: "Should we trade this?" → Clear recommendation

### For Researchers
- **Technical Reports**: Methodology, statistical analysis, limitations
- **Parameter Studies**: Optimization suggestions with reasoning
- **Educational Tool**: Learn about indicators and strategies

## 🔧 Integration with Backtester

The MCP server integrates seamlessly with the Stock Backtester:

1. **Strategy Analysis**: Pass strategy configs from backtester directly to analysis tools
2. **Result Interpretation**: Feed backtest results into interpretation for grading
3. **Configuration Generation**: Create configs through Claude, save as YAML
4. **Market-Aware Trading**: Check market regime before running backtests
5. **Automated Reporting**: Generate reports from backtest result CSVs

## 🚦 Getting Started Workflow

1. **Install and Configure** (5 minutes)
   ```bash
   pip install -r requirements.txt
   # Add to Claude Desktop config
   ```

2. **Learn the Basics** (15 minutes)
   ```
   "Explain RSI indicator"
   "Analyze an RSI mean reversion strategy"
   "What's the current market regime for SPY?"
   ```

3. **Analyze Your Backtests** (30 minutes)
   ```
   "I have a strategy with [metrics]. How is it?"
   "Why is my win rate only 40%?"
   "Which of my 50 strategies should I trade?"
   ```

4. **Generate Reports** (15 minutes)
   ```
   "Create an executive summary of my results"
   "Generate a detailed analyst report"
   ```

## 📈 Performance

- **Response Time**: < 1 second for most tools
- **Throughput**: Can analyze 100s of strategies in seconds
- **Memory**: Lightweight - runs on any modern machine
- **Scalability**: Handles portfolios of 1000+ strategies

## 🤝 Contributing

This MCP server is part of the Stock Backtester project. Contributions welcome!

1. **Add New Tools**: Implement in `src/tools/` following existing patterns
2. **Enhance Existing Tools**: Improve analysis, add features
3. **Improve Documentation**: Add examples, clarify usage
4. **Report Issues**: Found a bug? Let us know!

## 📚 Resources

- **MCP Documentation**: https://modelcontextprotocol.io
- **Stock Backtester**: See main project README
- **Type Schemas**: See `src/types/schemas.py` for data structures

## 🎯 Key Benefits

1. **Natural Language Interface**: Ask questions in plain English
2. **Expert Analysis**: Get professional-grade insights instantly
3. **Actionable Recommendations**: Not just metrics - specific next steps
4. **Educational**: Learn while analyzing strategies
5. **Comprehensive**: 10 tools covering entire trading workflow
6. **Time-Saving**: Minutes instead of hours for analysis
7. **Accessible**: No coding required for analysis

## ⚡ Quick Reference

**Want to...** | **Use this tool**
---------------|------------------
Understand a strategy | `analyze_strategy`
Grade your results | `interpret_results`
Find best strategies | `select_best_strategies`
Learn about indicators | `explain_indicator`
Create a config | `configure_system`
Check config is valid | `validate_config`
Optimize parameters | `optimize_parameters`
Assess risks | `assess_risks`
Fix performance issues | `debug_strategy`
Diagnose problems | `diagnose_performance`
Check market regime | `analyze_market` or `assess_market_regime`
Create a report | `generate_report`
Make executive summary | `create_executive_summary`

## 🎉 Start Using It!

Once installed and configured, just open Claude Desktop and start asking:

```
"Analyze my RSI mean reversion strategy"
"My strategy has 42% win rate, 18% return, 28% drawdown - how is it?"
"What's the market regime for SPY right now?"
"Debug my strategy - it only gets 0.2 trades per week"
"Create a conservative configuration for daily trading"
"Generate an executive summary I can show my manager"
```

The MCP server handles the rest!

---

**Built with ❤️ for the Stock Backtester community**
