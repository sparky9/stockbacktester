"""Debug and diagnostic tools for strategy troubleshooting."""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from types.schemas import (
    StrategyDebugReport,
    DebugIssue,
    StrategyInfo,
    StrategyMetrics,
    StrategyType,
)


async def debug_strategy_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Diagnoses strategy performance issues and provides specific fixes.

    Args:
        arguments: Dict with 'strategy' config and 'metrics'

    Returns:
        Dict with debug report including issues, fixes, and priorities
    """
    strategy_dict = arguments["strategy"]
    metrics_dict = arguments["metrics"]

    # Convert to schema objects
    strategy = StrategyInfo(
        name=strategy_dict.get("name", "Unknown Strategy"),
        type=StrategyType(strategy_dict.get("type", "Hybrid")),
        indicators=strategy_dict.get("indicators", []),
        entry_rules=strategy_dict.get("entry_rules", []),
        exit_rules=strategy_dict.get("exit_rules", []),
        parameters=strategy_dict.get("parameters", {}),
        timeframe=strategy_dict.get("timeframe", "daily")
    )

    metrics = StrategyMetrics(**metrics_dict)

    # Run diagnostics
    issues = _diagnose_issues(strategy, metrics)

    # Benchmark comparison
    benchmark = _get_benchmark_comparison(strategy.type, metrics)

    # Priority actions
    priority_actions = _prioritize_fixes(issues)

    report = StrategyDebugReport(
        strategy=strategy,
        metrics=metrics,
        issues=issues,
        benchmark_comparison=benchmark,
        priority_actions=priority_actions
    )

    return report.model_dump()


def _diagnose_issues(strategy: StrategyInfo, metrics: StrategyMetrics) -> List[DebugIssue]:
    """Diagnose all issues with the strategy."""
    issues = []

    # Issue 1: Low Win Rate
    if metrics.win_rate < 45:
        issues.append(_diagnose_low_win_rate(strategy, metrics))

    # Issue 2: High Drawdown
    if abs(metrics.max_drawdown) > 25:
        issues.append(_diagnose_high_drawdown(strategy, metrics))

    # Issue 3: Low Trade Frequency
    if metrics.trades_per_week < 0.3:
        issues.append(_diagnose_low_trade_frequency(strategy, metrics))

    # Issue 4: High Trade Frequency (Overtrading)
    if metrics.trades_per_week > 8:
        issues.append(_diagnose_overtrading(strategy, metrics))

    # Issue 5: Poor Profit Factor
    if metrics.profit_factor and metrics.profit_factor < 1.3:
        issues.append(_diagnose_poor_profit_factor(strategy, metrics))

    # Issue 6: Poor Sharpe Ratio
    if metrics.sharpe_ratio and metrics.sharpe_ratio < 0.7:
        issues.append(_diagnose_poor_sharpe(strategy, metrics))

    # Issue 7: Low Total Return
    if metrics.total_return < 15:
        issues.append(_diagnose_low_returns(strategy, metrics))

    # Issue 8: Small Sample Size
    if metrics.total_trades < 30:
        issues.append(_diagnose_small_sample(strategy, metrics))

    # Issue 9: Inconsistent Performance
    if metrics.win_rate > 70 and metrics.total_return < 20:
        issues.append(_diagnose_inconsistent_performance(strategy, metrics))

    return issues


def _diagnose_low_win_rate(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix low win rate issues."""
    win_rate = metrics.win_rate

    # Root cause analysis
    if win_rate < 30:
        root_cause = (
            f"Critical: {win_rate:.1f}% win rate means 7 out of 10 trades lose. Strategy is entering "
            "too many low-quality trades or using signals that don't align with market behavior."
        )
        severity = "Critical"
    elif win_rate < 40:
        root_cause = (
            f"{win_rate:.1f}% win rate indicates entry criteria are not selective enough. "
            "Strategy is catching many false signals or entering at poor times."
        )
        severity = "High"
    else:
        root_cause = (
            f"{win_rate:.1f}% win rate is below average for {strategy.type.value} strategies. "
            "Minor improvements to entry conditions could boost performance significantly."
        )
        severity = "Medium"

    # Generate specific fixes
    fixes = []

    # Strategy-type specific fixes
    if strategy.type == StrategyType.MEAN_REVERSION:
        fixes.append(
            "Add trend filter: Only take mean reversion trades IN DIRECTION of larger trend. "
            "For example, only buy oversold conditions if price is above 50-day MA. "
            "This eliminates 'catching falling knives' in downtrends."
        )
        fixes.append(
            "Tighten oversold/overbought thresholds: If using RSI, change from 30/70 to 25/75 "
            "to wait for more extreme oversold conditions = stronger signals."
        )
        fixes.append(
            "Add volume confirmation: Only enter when volume is above average, indicating "
            "genuine reversal interest rather than dead-cat bounces."
        )

    elif strategy.type == StrategyType.TREND_FOLLOWING:
        fixes.append(
            "Add trend strength filter (ADX): Only trade when ADX > 25, indicating strong trend. "
            "This avoids whipsaws in choppy, trendless markets which kill win rate."
        )
        fixes.append(
            "Wait for pullbacks: Instead of entering on every MACD crossover, wait for price to "
            "pull back to moving average in established trends. This improves entry quality."
        )
        fixes.append(
            "Increase MACD/MA periods: Longer periods (e.g., 50/200 instead of 12/26) filter out "
            "noise and generate fewer but higher-quality signals."
        )

    elif strategy.type == StrategyType.MOMENTUM:
        fixes.append(
            "Increase momentum threshold: Raise minimum ROC/momentum requirement to catch only "
            "strongest moves. For example, require ROC > 8% instead of > 5%."
        )
        fixes.append(
            "Add multiple timeframe confirmation: Check that momentum is positive on both daily "
            "and weekly timeframes before entering = more reliable signals."
        )
        fixes.append(
            "Filter out choppy periods: Skip trades when volatility (ATR) is too high or ADX is "
            "too low, as momentum strategies fail in these conditions."
        )

    else:  # Generic fixes
        fixes.append(
            "Add additional confirmation: Require 2-3 indicators to agree before entering, rather "
            "than acting on single indicator signals. This filters out false positives."
        )
        fixes.append(
            "Tighten entry rules: Make criteria more selective (e.g., require stronger signals, "
            "additional filters, or multiple confirmations) to reduce low-probability trades."
        )
        fixes.append(
            "Analyze losing trades: Review the 10 largest losing trades to identify patterns. "
            "Add rules to filter out those specific patterns (e.g., avoid trading on gap days)."
        )

    # Add universal fixes
    fixes.append(
        "Optimize entry timing: Test entering 1-2 bars after signal rather than immediately "
        "to avoid false breakouts and whipsaws. Let the signal 'prove itself'."
    )
    fixes.append(
        "Add market regime filter: Only trade when market regime matches strategy type. "
        "For example, skip mean reversion in strong trends, skip trend following in ranges."
    )

    # Expected improvement
    if win_rate < 35:
        expected = (
            f"Implementing these fixes could improve win rate from {win_rate:.1f}% to 45-55%, "
            "transforming the strategy from losing to profitable. Focus on top 2 fixes first."
        )
    else:
        expected = (
            f"These improvements could boost win rate from {win_rate:.1f}% to 50-60%, "
            "significantly improving overall profitability and consistency."
        )

    return DebugIssue(
        category="Low Win Rate",
        severity=severity,
        description=f"Win rate of {win_rate:.1f}% is too low - most trades are losing",
        root_cause=root_cause,
        fixes=fixes[:5],  # Top 5 fixes
        expected_improvement=expected
    )


def _diagnose_high_drawdown(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix high drawdown issues."""
    drawdown = abs(metrics.max_drawdown)

    # Severity assessment
    if drawdown > 40:
        severity = "Critical"
        root_cause = (
            f"{drawdown:.1f}% drawdown is catastrophic - would cause most traders to abandon strategy. "
            "Likely caused by: no stop losses, oversized positions, or holding through severe downturns."
        )
    elif drawdown > 30:
        severity = "High"
        root_cause = (
            f"{drawdown:.1f}% drawdown is very high - psychologically difficult to trade through. "
            "Indicates inadequate risk management or failure to cut losses quickly."
        )
    else:
        severity = "Medium"
        root_cause = (
            f"{drawdown:.1f}% drawdown is elevated for {strategy.type.value} strategies. "
            "Risk controls need tightening to make strategy more tradeable."
        )

    fixes = []

    # Check if stop loss exists
    stop_loss = strategy.parameters.get("stop_loss_pct")
    if not stop_loss:
        fixes.append(
            "CRITICAL: Add stop loss immediately! Recommend 7% per-trade stop loss to limit "
            "individual trade damage. This single change could cut drawdown in half."
        )
    elif stop_loss > 12:
        fixes.append(
            f"Tighten stop loss from {stop_loss}% to 6-8%. Current stop is too wide, allowing "
            "losses to grow too large before cutting. Tighter stop = smaller drawdowns."
        )

    # Position sizing fixes
    position_size = strategy.parameters.get("position_size_pct", 20)
    if position_size > 25:
        fixes.append(
            f"Reduce position size from {position_size}% to 15-20%. Large positions amplify drawdowns. "
            f"Smaller sizing = more trades to recover from losses, less volatility."
        )

    # Portfolio-level stop
    fixes.append(
        "Add portfolio stop loss: Exit ALL positions if portfolio drops 20% from peak. "
        "This prevents catastrophic drawdowns during market crashes or strategy failures. "
        "Sit in cash until conditions improve."
    )

    # Drawdown-specific fixes by strategy type
    if strategy.type in [StrategyType.TREND_FOLLOWING, StrategyType.MOMENTUM]:
        fixes.append(
            "Use trailing stops to lock in profits: When trade is up 10%, trail stop at -5% from peak. "
            "This prevents giving back large gains when trends reverse, reducing drawdown."
        )
        fixes.append(
            "Add regime filter to avoid bear markets: Skip trading when S&P 500 is below 200-day MA. "
            "Trend strategies suffer worst drawdowns in bear markets - sit those out."
        )

    elif strategy.type == StrategyType.MEAN_REVERSION:
        fixes.append(
            "Limit losses in strong trends: If price continues against you beyond stop loss, "
            "do NOT average down or add to position. Cut the loss and wait for trend to end."
        )
        fixes.append(
            "Reduce position size during high volatility: When VIX > 25 or ATR spikes, halve "
            "position size. Mean reversion strategies can have severe drawdowns in volatile markets."
        )

    # Recovery suggestions
    fixes.append(
        "Implement correlation-based position sizing: Don't take multiple similar trades at once. "
        "If already long a momentum tech stock, don't add more tech momentum trades = reduces "
        "correlated losses during drawdowns."
    )

    fixes.append(
        "Exit faster on losing trades: If trade is down 3-4% and hasn't bounced in 5 days, "
        "exit even if stop loss not hit. Dead trades often get worse."
    )

    # Expected improvement
    if drawdown > 35:
        expected = (
            f"Implementing these fixes (especially stop losses and position sizing) could reduce "
            f"drawdown from {drawdown:.1f}% to 15-25%, making strategy psychologically tradeable."
        )
    else:
        expected = (
            f"These improvements could lower drawdown from {drawdown:.1f}% to 15-20%, "
            "significantly improving risk-adjusted returns and trader confidence."
        )

    return DebugIssue(
        category="High Drawdown",
        severity=severity,
        description=f"Maximum drawdown of {drawdown:.1f}% is too high",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_low_trade_frequency(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix low trade frequency issues."""
    trades_per_week = metrics.trades_per_week
    total_trades = metrics.total_trades

    # Severity assessment
    if trades_per_week < 0.1:
        severity = "High"
        root_cause = (
            f"Only {trades_per_week:.2f} trades per week ({total_trades} total) means strategy "
            "is inactive most of the time. Entry conditions are too restrictive or specific."
        )
    else:
        severity = "Medium"
        root_cause = (
            f"{trades_per_week:.2f} trades per week is low - strategy sits idle frequently. "
            "More opportunities needed for consistent results and faster iteration."
        )

    fixes = []

    # Entry condition fixes
    fixes.append(
        "Relax entry conditions: Loosen thresholds on indicators. For example:\n"
        "  - RSI: Change oversold from < 25 to < 35 (triggers more often)\n"
        "  - MACD: Remove requirement for histogram to be positive\n"
        "  - Volume: Lower volume threshold from 2x average to 1.5x average"
    )

    # Timeframe fixes
    if strategy.timeframe == "daily":
        fixes.append(
            "Switch to shorter timeframe: Use 4-hour or 1-hour charts instead of daily. "
            "Shorter timeframes generate more signals. Or run strategy on daily AND 4-hour "
            "simultaneously for more opportunities."
        )

    # Multiple symbols
    fixes.append(
        "Trade multiple symbols: Run strategy on 5-10 correlated stocks instead of just one. "
        f"This multiplies opportunities by 5-10x. Current {trades_per_week:.2f} trades/week × 10 stocks "
        f"= {trades_per_week*10:.1f} trades/week total."
    )

    # Additional indicators
    fixes.append(
        "Add alternative entry signals: Include additional indicator patterns that can trigger entries. "
        "For example, if using only RSI oversold, also add 'Bollinger Band lower touch' as entry signal. "
        "This doubles potential entry opportunities."
    )

    # Holding period
    if "min_hold_days" in strategy.parameters:
        min_hold = strategy.parameters["min_hold_days"]
        if min_hold > 10:
            fixes.append(
                f"Reduce minimum holding period from {min_hold} days to 5-7 days. "
                "Shorter holds = faster turnover = more trades. Test if this improves or hurts returns."
            )

    # Exit conditions
    fixes.append(
        "Tighten exit conditions to cycle capital faster: Use trailing stops or take profits "
        "sooner (e.g., 8% instead of 15%). This closes trades faster, freeing capital for new trades, "
        "increasing trade frequency."
    )

    # Strategy-specific fixes
    if strategy.type == StrategyType.MEAN_REVERSION:
        fixes.append(
            "Mean reversion specific: Widen the 'reversion zone'. Instead of only trading when RSI < 30, "
            "trade when RSI < 40. Or add Bollinger Band touches as additional entry signal. "
            "This increases opportunities while maintaining mean reversion logic."
        )
    elif strategy.type == StrategyType.TREND_FOLLOWING:
        fixes.append(
            "Trend following specific: Add pullback entries to trend. Don't wait only for new breakouts. "
            "Enter when price pulls back to 10-day MA in uptrend = more frequent entries while "
            "maintaining trend direction."
        )

    # Expected improvement
    expected = (
        f"These changes could increase frequency from {trades_per_week:.2f} to 1-3 trades per week "
        f"({total_trades} to 50-150+ total trades), providing more data and faster feedback on strategy performance."
    )

    return DebugIssue(
        category="Low Trade Frequency",
        severity=severity,
        description=f"Only {trades_per_week:.2f} trades per week - strategy too inactive",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_overtrading(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix overtrading issues."""
    trades_per_week = metrics.trades_per_week

    # Severity assessment
    if trades_per_week > 15:
        severity = "High"
        root_cause = (
            f"{trades_per_week:.1f} trades per week is excessive - transaction costs will erode returns. "
            "Strategy is too reactive, entering/exiting too frequently based on noise rather than signals."
        )
    else:
        severity = "Medium"
        root_cause = (
            f"{trades_per_week:.1f} trades per week is high - may be overtrading on noise. "
            "Excessive trading increases costs and reduces net profitability."
        )

    fixes = []

    # Tighten entry criteria
    fixes.append(
        "Tighten entry criteria: Make signals more selective:\n"
        "  - RSI: Only trade at extremes (< 25 instead of < 35 for oversold)\n"
        "  - MACD: Require histogram confirmation, not just line crossover\n"
        "  - Add volume filter: Require 1.5x average volume to confirm real signal vs noise\n"
        "This filters out marginal trades."
    )

    # Minimum holding period
    fixes.append(
        "Enforce minimum holding period: Don't allow exits within first 3-5 bars/days after entry. "
        "This prevents churning on intrabar noise and gives trades time to work. Reduces transaction costs."
    )

    # Add filters to prevent overtrading
    fixes.append(
        "Add 'cooldown period': After closing a trade, wait 2-3 bars before entering again in same symbol. "
        "This prevents immediately re-entering on whipsaws and gives signal time to reset."
    )

    # Combine multiple indicators
    fixes.append(
        "Require multiple indicator agreement: Don't enter unless 2+ indicators confirm. "
        "For example, require both RSI oversold AND Bollinger Band lower touch. "
        "This dramatically reduces false signals and trade frequency."
    )

    # Widen stops/targets
    if strategy.parameters.get("stop_loss_pct", 5) < 5:
        fixes.append(
            f"Widen stop loss from {strategy.parameters.get('stop_loss_pct')}% to 6-8%. "
            "Tight stops cause frequent stop-outs and immediate re-entries (churning). "
            "Wider stops reduce trade frequency while maintaining risk control."
        )

    # Profit targets
    if strategy.parameters.get("take_profit_pct"):
        tp = strategy.parameters["take_profit_pct"]
        if tp < 8:
            fixes.append(
                f"Increase take profit target from {tp}% to 10-12%. "
                "Taking profits too quickly forces constant re-entry. Let winners run longer "
                "to reduce trade frequency and improve profit factor."
            )

    # Timeframe adjustment
    if strategy.timeframe == "intraday":
        fixes.append(
            "Switch to longer timeframe: If using 5-minute bars, switch to 15-minute or hourly. "
            "Longer timeframes filter out noise and reduce signal frequency naturally, "
            "while maintaining strategy logic."
        )

    # Market hours restriction
    fixes.append(
        "Restrict trading hours: Only trade first/last hour or avoid lunch hour (11am-2pm) "
        "when markets are choppy. This cuts low-quality signals during directionless periods."
    )

    # Expected improvement
    expected = (
        f"These changes could reduce frequency from {trades_per_week:.1f} to 2-4 trades per week, "
        "significantly lowering transaction costs and improving net returns. May also improve win rate "
        "by focusing on higher-quality signals."
    )

    return DebugIssue(
        category="Overtrading",
        severity=severity,
        description=f"{trades_per_week:.1f} trades per week is too high - likely overtrading",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_poor_profit_factor(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix poor profit factor issues."""
    pf = metrics.profit_factor
    avg_win = metrics.avg_win or 5
    avg_loss = metrics.avg_loss or 5

    severity = "High" if pf < 1.2 else "Medium"

    root_cause = (
        f"Profit factor of {pf:.2f} means wins barely exceed losses. "
        f"Average win (${avg_win:.2f}) vs average loss (${avg_loss:.2f}) shows poor risk/reward. "
        "Strategy needs to either increase win size or decrease loss size."
    )

    fixes = []

    # Let winners run
    if avg_win < avg_loss * 1.5:
        fixes.append(
            f"Let winners run longer: Average win (${avg_win:.2f}) is too small relative to "
            f"average loss (${avg_loss:.2f}). Use trailing stops instead of fixed take profits. "
            "For example: trail stop at 50% of peak profit. This allows big wins while protecting gains."
        )

    # Cut losses faster
    if avg_loss > 6:
        fixes.append(
            f"Cut losses faster: Average loss of ${avg_loss:.2f} is too large. "
            "Tighten stop losses to 4-6% to reduce loss size. Smaller losses + same win size = "
            "better profit factor."
        )

    # Widen take profits
    tp = strategy.parameters.get("take_profit_pct", 10)
    if tp < 10:
        fixes.append(
            f"Increase take profit target from {tp}% to 12-15%. Currently taking profits too early, "
            "limiting win size. Wider targets capture more of each move, improving profit factor."
        )

    # Improve win rate
    if metrics.win_rate < 50:
        fixes.append(
            f"Improve entry quality to boost win rate from {metrics.win_rate:.1f}%. "
            "Add filters (see 'Low Win Rate' diagnosis). Higher win rate + same avg win/loss = "
            "better profit factor."
        )

    # Add profit target scaling
    fixes.append(
        "Use scaled exits: Exit 50% at 8% profit, let remaining 50% run with trailing stop. "
        "This locks in consistent profits while allowing some runners to capture big moves, "
        "increasing average win size."
    )

    # Move stops to breakeven
    fixes.append(
        "Move stops to breakeven at +5%: Once trade is up 5%, move stop to entry price. "
        "This converts potential losses to breakevens, reducing average loss size and improving profit factor."
    )

    # Time-based exits
    fixes.append(
        "Add time-based exits: If trade hasn't reached profit target in 10 days and is still positive, "
        "exit with whatever gain exists. This prevents giving back profits from slow winners and "
        "improves average win."
    )

    # Expected improvement
    expected = (
        f"These improvements could boost profit factor from {pf:.2f} to 1.5-2.0+, "
        f"meaning wins are 1.5-2x larger than losses. This is the difference between marginal "
        "and solidly profitable strategies."
    )

    return DebugIssue(
        category="Poor Profit Factor",
        severity=severity,
        description=f"Profit factor of {pf:.2f} indicates wins barely exceed losses",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_poor_sharpe(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix poor Sharpe ratio issues."""
    sharpe = metrics.sharpe_ratio

    if sharpe < 0.5:
        severity = "High"
        root_cause = (
            f"Sharpe ratio of {sharpe:.2f} indicates returns are barely above risk-free rate relative to volatility. "
            "Strategy has either low returns, high volatility, or both. Poor risk-adjusted performance."
        )
    else:
        severity = "Medium"
        root_cause = (
            f"Sharpe ratio of {sharpe:.2f} is below 1.0 - suboptimal risk-adjusted returns. "
            "Returns don't adequately compensate for volatility risk."
        )

    fixes = []

    # Reduce position size to lower volatility
    position_size = strategy.parameters.get("position_size_pct", 20)
    if position_size > 20:
        fixes.append(
            f"Reduce position size from {position_size}% to 15%: This lowers portfolio volatility, "
            "which directly improves Sharpe ratio. Same returns with less volatility = better risk-adjusted performance."
        )

    # Improve consistency
    fixes.append(
        "Focus on consistency over home runs: Sharpe rewards steady returns, not occasional big wins. "
        "Take profits more frequently (tighter take profit targets), trade more often, avoid boom/bust patterns. "
        "Many small wins > few large wins for Sharpe optimization."
    )

    # Use stop losses
    if not strategy.parameters.get("stop_loss_pct"):
        fixes.append(
            "Add stop losses to reduce volatility: Capping downside reduces return volatility, "
            "which improves Sharpe. Even if it slightly reduces returns, lower volatility can improve Sharpe ratio."
        )

    # Diversify
    fixes.append(
        "Diversify across uncorrelated assets: Trade 5-10 stocks from different sectors instead of one. "
        "Diversification smooths equity curve (reduces volatility) without reducing returns much, "
        "improving risk-adjusted returns."
    )

    # Filter out volatile periods
    fixes.append(
        "Avoid high volatility periods: Don't trade when VIX > 30 or ATR spikes. "
        "High volatility periods hurt Sharpe even if returns are good. Sitting out volatile periods "
        "improves risk-adjusted returns."
    )

    # Trade only in favorable regimes
    fixes.append(
        f"Add regime filter for {strategy.type.value}: Only trade when conditions favor your strategy type. "
        "For example, skip trend following in range-bound markets, skip mean reversion in strong trends. "
        "This improves consistency and reduces volatility."
    )

    # Use mean reversion
    if strategy.type in [StrategyType.TREND_FOLLOWING, StrategyType.MOMENTUM]:
        fixes.append(
            "Add mean reversion component: Trend/momentum strategies have boom/bust cycles (high volatility). "
            "Adding mean reversion strategies provides more steady returns, smoothing equity curve and improving Sharpe."
        )

    # Expected improvement
    expected = (
        f"These changes could improve Sharpe from {sharpe:.2f} to 0.8-1.2+. "
        "Focus on reducing volatility through position sizing and consistency rather than chasing bigger returns."
    )

    return DebugIssue(
        category="Poor Risk-Adjusted Returns",
        severity=severity,
        description=f"Sharpe ratio of {sharpe:.2f} indicates poor risk-adjusted performance",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_low_returns(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose and fix low total returns."""
    returns = metrics.total_return

    if returns < 5:
        severity = "Critical"
        root_cause = (
            f"Total return of {returns:.1f}% is very low - barely beating cash. "
            "Strategy is fundamentally unprofitable or parameters are severely suboptimal."
        )
    elif returns < 10:
        severity = "High"
        root_cause = (
            f"Total return of {returns:.1f}% is low - not worth the effort and risk. "
            "Strategy needs significant improvements to be worthwhile."
        )
    else:
        severity = "Medium"
        root_cause = (
            f"Total return of {returns:.1f}% is modest - adequate but room for improvement. "
            "Strategy works but could be optimized for better performance."
        )

    fixes = []

    # Increase position sizing if drawdown allows
    if abs(metrics.max_drawdown) < 20:
        fixes.append(
            f"Increase position size: Drawdown is controlled at {abs(metrics.max_drawdown):.1f}%, "
            "so you can afford larger positions. Increase from current sizing to 25-30% positions "
            "to amplify returns without excessive risk."
        )

    # Let winners run
    fixes.append(
        "Let winners run: Use trailing stops instead of fixed take profits. "
        "Current strategy might be cutting winners too early. Trail stops at 20-30% of peak "
        "to capture big moves while protecting gains."
    )

    # Increase trade frequency
    if metrics.trades_per_week < 1:
        fixes.append(
            f"Increase trade frequency from {metrics.trades_per_week:.2f} to 1-2 trades/week: "
            "More trades = more opportunities to compound gains. See 'Low Trade Frequency' fixes."
        )

    # Optimize parameters for returns
    fixes.append(
        "Optimize parameters for return: Run parameter optimization with total return as objective. "
        "Test wider ranges for indicator periods, stop losses, take profits. "
        "Current parameters may be suboptimal."
    )

    # Add leverage (cautiously)
    if metrics.sharpe_ratio and metrics.sharpe_ratio > 1.0:
        fixes.append(
            f"Consider modest leverage: With Sharpe of {metrics.sharpe_ratio:.2f}, you could use "
            "1.5-2x leverage to boost returns while maintaining good risk-adjusted performance. "
            "CAUTION: Only if drawdown is < 15% and you understand leverage risks."
        )

    # Pyramiding
    fixes.append(
        "Add to winners (pyramid): When trade is up 10%, add 50% more to position. "
        "This compounds gains on successful trades. Use wider trailing stop on pyramided portion."
    )

    # Combine with other strategies
    fixes.append(
        "Run multiple uncorrelated strategies: Combine this with other strategy types "
        "(e.g., trend + mean reversion). Diversified strategy portfolio compounds returns more effectively."
    )

    # Trade more volatile assets
    if returns > 10:
        fixes.append(
            "Trade more volatile assets for higher returns: If strategy is fundamentally sound, "
            "apply it to higher-beta stocks or growth stocks for amplified returns. "
            "Or trade leveraged ETFs (with caution)."
        )

    # Expected improvement
    expected = (
        f"These improvements could boost returns from {returns:.1f}% to 25-40%+, "
        "making strategy worth trading. Focus on position sizing and letting winners run first."
    )

    return DebugIssue(
        category="Low Returns",
        severity=severity,
        description=f"Total return of {returns:.1f}% is too low",
        root_cause=root_cause,
        fixes=fixes[:6],
        expected_improvement=expected
    )


def _diagnose_small_sample(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose small sample size issues."""
    total_trades = metrics.total_trades

    severity = "Medium"
    root_cause = (
        f"Only {total_trades} trades - sample size too small for statistical confidence. "
        "Can't reliably conclude if performance is due to strategy edge or luck. "
        "Need 50-100+ trades for confidence."
    )

    fixes = []

    # Longer backtest period
    fixes.append(
        "Extend backtest period: Run backtest over 3-5 years instead of 1 year. "
        f"This increases sample size proportionally - {total_trades} trades/year × 5 years = "
        f"{total_trades * 5} trades total."
    )

    # Multiple symbols
    fixes.append(
        "Trade multiple symbols: Run strategy on 10 stocks simultaneously instead of one. "
        f"This multiplies sample size: {total_trades} trades × 10 stocks = {total_trades * 10} total trades."
    )

    # Increase trade frequency
    fixes.append(
        "Relax entry criteria to increase frequency: See 'Low Trade Frequency' fixes. "
        f"Doubling trade frequency from {metrics.trades_per_week:.2f} to {metrics.trades_per_week*2:.2f} trades/week "
        "increases sample size proportionally."
    )

    # Use shorter timeframe
    if strategy.timeframe in ["daily", "weekly"]:
        fixes.append(
            f"Test on shorter timeframe: If using {strategy.timeframe}, try 4-hour or 1-hour bars. "
            "Shorter timeframes generate more signals, increasing sample size for faster validation."
        )

    # Monte Carlo simulation
    fixes.append(
        "Run Monte Carlo simulation: With small sample, use Monte Carlo to simulate 1000s of "
        "possible trade sequences. This helps understand if results are statistically significant "
        "or just lucky/unlucky sequencing."
    )

    expected = (
        f"Increasing sample from {total_trades} to 100+ trades provides statistical confidence. "
        "Until then, treat results as preliminary and avoid over-interpreting performance."
    )

    return DebugIssue(
        category="Small Sample Size",
        severity=severity,
        description=f"Only {total_trades} trades - insufficient for statistical confidence",
        root_cause=root_cause,
        fixes=fixes[:5],
        expected_improvement=expected
    )


def _diagnose_inconsistent_performance(strategy: StrategyInfo, metrics: StrategyMetrics) -> DebugIssue:
    """Diagnose inconsistent performance (high win rate but low returns)."""
    severity = "Medium"

    root_cause = (
        f"High win rate ({metrics.win_rate:.1f}%) but low returns ({metrics.total_return:.1f}%) indicates: "
        "wins are too small and/or losses are too large. Strategy is 'right often but wrong big' - "
        "classic sign of cutting winners early and letting losers run."
    )

    fixes = []

    # Let winners run
    fixes.append(
        "Let winners run much longer: Currently taking profits too early. "
        "Use trailing stops at 30-50% of peak profit instead of fixed take profits. "
        "Goal: increase average win from current level to 2-3x average loss."
    )

    # Tighten stops
    avg_loss = metrics.avg_loss or 5
    if avg_loss > 5:
        fixes.append(
            f"Cut losses faster: Average loss of ${avg_loss:.2f} is eating up small wins. "
            "Tighten stops to 4-5% to reduce loss size. High win rate can support tighter stops."
        )

    # Remove take profits
    if "take_profit_pct" in strategy.parameters:
        tp = strategy.parameters["take_profit_pct"]
        fixes.append(
            f"Remove {tp}% take profit target: It's capping your wins. "
            "Instead use only trailing stop, letting trades run until trend exhausts. "
            "This transforms many small wins into occasional large wins."
        )

    # Pyramid into winners
    fixes.append(
        "Add to winning positions: When trade is up 8%, add 50% more to position. "
        "When up 15%, add another 25%. This compounds gains on successful trades, "
        "dramatically increasing average win size."
    )

    # Time-based profit taking
    fixes.append(
        "Use time-based profit targets: Instead of fixed %, exit when trade is positive after 10 days. "
        "This captures varied move sizes rather than capping all wins at same %."
    )

    expected = (
        f"Fixing profit-taking could increase returns from {metrics.total_return:.1f}% to 30-50%+ "
        "while maintaining high win rate. The wins you're getting just need to be bigger."
    )

    return DebugIssue(
        category="Inconsistent Performance",
        severity=severity,
        description=f"High win rate ({metrics.win_rate:.1f}%) but low returns ({metrics.total_return:.1f}%)",
        root_cause=root_cause,
        fixes=fixes[:5],
        expected_improvement=expected
    )


def _get_benchmark_comparison(strategy_type: StrategyType, metrics: StrategyMetrics) -> Dict[str, str]:
    """Compare metrics to typical benchmarks for strategy type."""

    # Benchmark ranges for each strategy type
    benchmarks = {
        StrategyType.TREND_FOLLOWING: {
            "Win Rate": "40-50%",
            "Sharpe": "0.8-1.5",
            "Max Drawdown": "20-35%",
            "Profit Factor": "1.5-2.5",
            "Return": "20-50% annually"
        },
        StrategyType.MEAN_REVERSION: {
            "Win Rate": "60-75%",
            "Sharpe": "1.0-1.8",
            "Max Drawdown": "15-25%",
            "Profit Factor": "1.3-2.0",
            "Return": "15-35% annually"
        },
        StrategyType.MOMENTUM: {
            "Win Rate": "45-55%",
            "Sharpe": "0.7-1.4",
            "Max Drawdown": "25-40%",
            "Profit Factor": "1.4-2.2",
            "Return": "25-60% annually"
        },
        StrategyType.VOLATILITY: {
            "Win Rate": "55-70%",
            "Sharpe": "0.9-1.6",
            "Max Drawdown": "18-30%",
            "Profit Factor": "1.4-2.0",
            "Return": "18-40% annually"
        },
        StrategyType.BREAKOUT: {
            "Win Rate": "35-45%",
            "Sharpe": "0.6-1.3",
            "Max Drawdown": "25-40%",
            "Profit Factor": "1.6-2.8",
            "Return": "20-55% annually"
        },
    }

    benchmark = benchmarks.get(strategy_type, benchmarks[StrategyType.TREND_FOLLOWING])

    # Compare actual to benchmark
    comparison = {
        "Strategy Type": strategy_type.value,
        "Benchmark Win Rate": benchmark["Win Rate"],
        f"Your Win Rate": f"{metrics.win_rate:.1f}% {'✓' if metrics.win_rate >= 40 else '✗'}",
    }

    if metrics.sharpe_ratio:
        comparison["Benchmark Sharpe"] = benchmark["Sharpe"]
        comparison["Your Sharpe"] = f"{metrics.sharpe_ratio:.2f} {'✓' if metrics.sharpe_ratio >= 0.7 else '✗'}"

    comparison["Benchmark Drawdown"] = benchmark["Max Drawdown"]
    comparison["Your Drawdown"] = f"{abs(metrics.max_drawdown):.1f}% {'✓' if abs(metrics.max_drawdown) <= 30 else '✗'}"

    if metrics.profit_factor:
        comparison["Benchmark Profit Factor"] = benchmark["Profit Factor"]
        comparison["Your Profit Factor"] = f"{metrics.profit_factor:.2f} {'✓' if metrics.profit_factor >= 1.3 else '✗'}"

    comparison["Benchmark Return"] = benchmark["Return"]
    comparison["Your Return"] = f"{metrics.total_return:.1f}% {'✓' if metrics.total_return >= 15 else '✗'}"

    comparison["Overall"] = _overall_benchmark_assessment(metrics, strategy_type)

    return comparison


def _overall_benchmark_assessment(metrics: StrategyMetrics, strategy_type: StrategyType) -> str:
    """Overall assessment vs benchmark."""
    score = 0
    total = 0

    # Win rate
    if metrics.win_rate >= 50:
        score += 1
    total += 1

    # Sharpe
    if metrics.sharpe_ratio:
        if metrics.sharpe_ratio >= 1.0:
            score += 1
        total += 1

    # Drawdown
    if abs(metrics.max_drawdown) <= 25:
        score += 1
    total += 1

    # Profit factor
    if metrics.profit_factor and metrics.profit_factor >= 1.5:
        score += 1
    total += 1

    # Returns
    if metrics.total_return >= 20:
        score += 1
    total += 1

    pct = (score / total) * 100 if total > 0 else 0

    if pct >= 80:
        return f"EXCELLENT: Beating benchmarks on {score}/{total} metrics ({pct:.0f}%)"
    elif pct >= 60:
        return f"GOOD: Meeting benchmarks on {score}/{total} metrics ({pct:.0f}%)"
    elif pct >= 40:
        return f"FAIR: Meeting benchmarks on {score}/{total} metrics ({pct:.0f}%) - room for improvement"
    else:
        return f"POOR: Only meeting benchmarks on {score}/{total} metrics ({pct:.0f}%) - needs significant work"


def _prioritize_fixes(issues: List[DebugIssue]) -> List[str]:
    """Prioritize fixes across all issues."""
    priority_actions = []

    # Critical issues first
    critical = [i for i in issues if i.severity == "Critical"]
    for issue in critical:
        priority_actions.append(f"[CRITICAL] {issue.category}: {issue.fixes[0]}")

    # High severity next
    high = [i for i in issues if i.severity == "High"]
    for issue in high[:3]:  # Top 3 high priority
        priority_actions.append(f"[HIGH] {issue.category}: {issue.fixes[0]}")

    # Add a few medium priority
    medium = [i for i in issues if i.severity == "Medium"]
    for issue in medium[:2]:  # Top 2 medium priority
        priority_actions.append(f"[MEDIUM] {issue.category}: {issue.fixes[0]}")

    return priority_actions[:8]  # Top 8 total actions


async def diagnose_performance_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Comprehensive performance diagnostics with benchmark comparisons.

    Args:
        arguments: Dict with 'metrics', optional 'strategy_type' and 'benchmark'

    Returns:
        Dict with diagnostic report
    """
    metrics_dict = arguments["metrics"]
    strategy_type = arguments.get("strategy_type", "Hybrid")
    benchmark_dict = arguments.get("benchmark", {})

    metrics = StrategyMetrics(**metrics_dict)

    # Detailed diagnostics
    diagnostics = {
        "overall_assessment": _assess_overall_performance(metrics),
        "returns_analysis": _analyze_returns(metrics),
        "risk_analysis": _analyze_risk(metrics),
        "consistency_analysis": _analyze_consistency(metrics),
        "trade_efficiency_analysis": _analyze_trade_efficiency(metrics),
        "recommendations": _generate_diagnostic_recommendations(metrics),
    }

    # Benchmark comparison if provided
    if benchmark_dict:
        diagnostics["benchmark_comparison"] = _compare_to_benchmark(metrics, benchmark_dict)

    return diagnostics


def _assess_overall_performance(metrics: StrategyMetrics) -> str:
    """Overall performance assessment."""
    score = 0
    max_score = 5

    if metrics.total_return > 25:
        score += 1
    if metrics.sharpe_ratio and metrics.sharpe_ratio > 1.0:
        score += 1
    if abs(metrics.max_drawdown) < 20:
        score += 1
    if metrics.win_rate > 55:
        score += 1
    if metrics.profit_factor and metrics.profit_factor > 1.5:
        score += 1

    pct = (score / max_score) * 100

    if pct >= 80:
        return f"Excellent ({score}/{max_score} criteria met) - Strategy shows strong performance across all dimensions"
    elif pct >= 60:
        return f"Good ({score}/{max_score} criteria met) - Solid strategy with minor areas for improvement"
    elif pct >= 40:
        return f"Fair ({score}/{max_score} criteria met) - Acceptable but needs optimization"
    else:
        return f"Poor ({score}/{max_score} criteria met) - Significant improvements needed before trading"


def _analyze_returns(metrics: StrategyMetrics) -> Dict[str, str]:
    """Analyze return characteristics."""
    return {
        "Total Return": f"{metrics.total_return:.1f}%",
        "Assessment": "Excellent" if metrics.total_return > 30 else "Good" if metrics.total_return > 20 else "Fair" if metrics.total_return > 10 else "Poor",
        "Annualized Estimate": f"~{metrics.total_return * 0.8:.1f}% per year (rough estimate)",
        "Return per Trade": f"{metrics.total_return / metrics.total_trades:.2f}% average" if metrics.total_trades > 0 else "N/A",
    }


def _analyze_risk(metrics: StrategyMetrics) -> Dict[str, str]:
    """Analyze risk characteristics."""
    analysis = {
        "Max Drawdown": f"{abs(metrics.max_drawdown):.1f}%",
        "Drawdown Assessment": "Low" if abs(metrics.max_drawdown) < 15 else "Moderate" if abs(metrics.max_drawdown) < 25 else "High" if abs(metrics.max_drawdown) < 35 else "Very High",
    }

    if metrics.sharpe_ratio:
        analysis["Sharpe Ratio"] = f"{metrics.sharpe_ratio:.2f}"
        analysis["Sharpe Assessment"] = "Excellent" if metrics.sharpe_ratio > 1.5 else "Good" if metrics.sharpe_ratio > 1.0 else "Fair" if metrics.sharpe_ratio > 0.7 else "Poor"

    return analysis


def _analyze_consistency(metrics: StrategyMetrics) -> Dict[str, str]:
    """Analyze consistency."""
    return {
        "Win Rate": f"{metrics.win_rate:.1f}%",
        "Win Rate Assessment": "High" if metrics.win_rate > 60 else "Good" if metrics.win_rate > 50 else "Average" if metrics.win_rate > 40 else "Low",
        "Profit Factor": f"{metrics.profit_factor:.2f}" if metrics.profit_factor else "N/A",
        "Profit Factor Assessment": "Excellent" if (metrics.profit_factor and metrics.profit_factor > 2.0) else "Good" if (metrics.profit_factor and metrics.profit_factor > 1.5) else "Fair" if (metrics.profit_factor and metrics.profit_factor > 1.2) else "Poor" if metrics.profit_factor else "N/A",
    }


def _analyze_trade_efficiency(metrics: StrategyMetrics) -> Dict[str, str]:
    """Analyze trade efficiency."""
    return {
        "Total Trades": str(metrics.total_trades),
        "Trades Per Week": f"{metrics.trades_per_week:.2f}",
        "Frequency Assessment": "Very High" if metrics.trades_per_week > 5 else "High" if metrics.trades_per_week > 2 else "Moderate" if metrics.trades_per_week > 0.5 else "Low",
        "Sample Size": "Sufficient" if metrics.total_trades >= 50 else "Marginal" if metrics.total_trades >= 30 else "Insufficient",
    }


def _generate_diagnostic_recommendations(metrics: StrategyMetrics) -> List[str]:
    """Generate diagnostic recommendations."""
    recs = []

    if metrics.total_return < 20:
        recs.append("Focus on improving returns through position sizing or letting winners run")

    if abs(metrics.max_drawdown) > 25:
        recs.append("Reduce drawdown through tighter stops and better risk management")

    if metrics.win_rate < 50:
        recs.append("Improve win rate by adding filters and being more selective on entries")

    if metrics.profit_factor and metrics.profit_factor < 1.5:
        recs.append("Improve profit factor by letting winners run and cutting losses faster")

    if metrics.trades_per_week < 0.5:
        recs.append("Increase trade frequency to build sample size and compound gains faster")

    if not recs:
        recs.append("Strategy shows solid performance - focus on consistency and risk management")

    return recs


def _compare_to_benchmark(metrics: StrategyMetrics, benchmark: Dict[str, Any]) -> Dict[str, str]:
    """Compare metrics to benchmark."""
    comparison = {}

    if "total_return" in benchmark:
        diff = metrics.total_return - benchmark["total_return"]
        comparison["Return vs Benchmark"] = f"{diff:+.1f}% ({'Beat' if diff > 0 else 'Underperformed'} by {abs(diff):.1f}%)"

    if "max_drawdown" in benchmark:
        diff = abs(metrics.max_drawdown) - abs(benchmark["max_drawdown"])
        comparison["Drawdown vs Benchmark"] = f"{diff:+.1f}% ({'Higher' if diff > 0 else 'Lower'} drawdown)"

    if "sharpe_ratio" in benchmark and metrics.sharpe_ratio:
        diff = metrics.sharpe_ratio - benchmark["sharpe_ratio"]
        comparison["Sharpe vs Benchmark"] = f"{diff:+.2f} ({'Better' if diff > 0 else 'Worse'} risk-adjusted returns)"

    return comparison
