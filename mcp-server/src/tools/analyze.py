"""Analysis tools for strategy evaluation and indicator explanation."""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from types.schemas import (
    StrategyAnalysis,
    StrategyInfo,
    StrategyMetrics,
    StrategyType,
    InterpretedResults,
    PerformanceGrade,
    PerformanceDimensions,
    IndicatorExplanation,
    StrategyResult,
)


async def analyze_strategy_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyzes a trading strategy and explains how it works in plain English.

    Args:
        arguments: Dict with either 'strategy_name' or 'strategy_config'

    Returns:
        Dict containing strategy analysis with explanations
    """
    strategy_name = arguments.get("strategy_name")
    strategy_config = arguments.get("strategy_config")

    if strategy_name:
        # Analyze by name - common strategy patterns
        analysis = _analyze_strategy_by_name(strategy_name)
    elif strategy_config:
        # Analyze by configuration
        analysis = _analyze_strategy_by_config(strategy_config)
    else:
        raise ValueError("Must provide either strategy_name or strategy_config")

    return analysis.model_dump()


def _analyze_strategy_by_name(strategy_name: str) -> StrategyAnalysis:
    """Analyze strategy by name using common patterns."""
    name_lower = strategy_name.lower()

    # RSI Mean Reversion
    if "rsi" in name_lower and "mean" in name_lower:
        return StrategyAnalysis(
            strategy=StrategyInfo(
                name=strategy_name,
                type=StrategyType.MEAN_REVERSION,
                indicators=["RSI"],
                entry_rules=["RSI crosses below 30 (oversold)"],
                exit_rules=["RSI crosses above 70 (overbought)", "Stop loss at -5%"],
                parameters={"rsi_period": 14, "oversold": 30, "overbought": 70},
                timeframe="daily"
            ),
            how_it_works=(
                "This strategy buys when the stock is oversold (RSI < 30) and sells when it becomes "
                "overbought (RSI > 70). The RSI (Relative Strength Index) measures how quickly the "
                "price is moving. When RSI drops below 30, it suggests the stock has fallen too far too "
                "fast and may bounce back. The strategy then rides the 'mean reversion' back to normal levels."
            ),
            why_it_works=(
                "Markets tend to overreact in both directions. When panic selling pushes a stock down rapidly, "
                "the RSI signals 'oversold' conditions. Once the panic subsides, buyers step in at the lower "
                "prices, causing a bounce. This works because human emotions (fear and greed) create these "
                "temporary price distortions that eventually correct back toward the average."
            ),
            best_conditions=[
                "Range-bound markets - when the stock trades in a sideways channel",
                "Low to moderate volatility - extreme volatility can keep RSI pinned at extremes",
                "Established stocks with mean-reverting behavior - avoid stocks in strong trends",
                "Liquid markets with normal price discovery - illiquid stocks may have false signals"
            ],
            risk_factors=[
                "**Trend Risk**: In strong downtrends, 'oversold' conditions can persist (catching a falling knife)",
                "**Whipsaw Risk**: Choppy markets can trigger many false signals",
                "**Magnitude Risk**: RSI doesn't tell you HOW MUCH the price will revert, only that it's oversold",
                "**Time Risk**: No guarantee WHEN the reversion will happen - could wait weeks in a losing trade",
                "**Black Swan Risk**: During market crashes, everything becomes 'oversold' but keeps falling"
            ],
            typical_performance={
                "Win Rate": "60-70% (most oversold bounces work)",
                "Average Win": "3-7% (small wins from bounces)",
                "Average Loss": "4-8% (stop losses prevent large losses)",
                "Sharpe Ratio": "0.8-1.5 (decent risk-adjusted returns)",
                "Max Drawdown": "15-25% (can have rough patches in trending markets)",
                "Trade Frequency": "0.5-2 trades per week (only trades when oversold)"
            }
        )

    # MACD Trend Following
    elif "macd" in name_lower and ("trend" in name_lower or "follow" in name_lower):
        return StrategyAnalysis(
            strategy=StrategyInfo(
                name=strategy_name,
                type=StrategyType.TREND_FOLLOWING,
                indicators=["MACD", "MACD Signal"],
                entry_rules=["MACD line crosses above signal line"],
                exit_rules=["MACD line crosses below signal line", "Stop loss at -6%"],
                parameters={"fast_period": 12, "slow_period": 26, "signal_period": 9},
                timeframe="daily"
            ),
            how_it_works=(
                "This strategy uses the MACD (Moving Average Convergence Divergence) to identify trend changes. "
                "When the MACD line (fast moving average minus slow moving average) crosses above the signal line, "
                "it suggests upward momentum is building - time to buy. When it crosses below, momentum is fading - "
                "time to sell. The strategy aims to ride the middle of trends."
            ),
            why_it_works=(
                "Trends persist due to momentum effects: good news attracts more buyers, creating upward momentum. "
                "The MACD uses the difference between two moving averages to detect when momentum is shifting. "
                "By entering after the crossover, you catch the established momentum. Works because 'the trend is "
                "your friend' - prices in motion tend to stay in motion until something changes."
            ),
            best_conditions=[
                "Strong trending markets - either bull or bear, but needs directional movement",
                "Medium to high volatility - enough price movement to generate clear signals",
                "Longer timeframes - works better on daily/weekly than intraday",
                "Growth stocks or indices - assets that trend well rather than range-bound stocks"
            ],
            risk_factors=[
                "**Lag Risk**: MACD is a lagging indicator - you enter after trend starts, exit after it ends",
                "**Whipsaw Risk**: In sideways markets, generates many false crossover signals",
                "**Late Entry/Exit**: Often enters late and exits late, giving back profits",
                "**Gap Risk**: Trends can reverse suddenly with gaps, causing losses",
                "**Choppy Market Risk**: Performs poorly in range-bound, directionless markets"
            ],
            typical_performance={
                "Win Rate": "40-50% (trend following is low win rate, high win size)",
                "Average Win": "10-20% (catches big trend moves)",
                "Average Loss": "3-5% (stopped out quickly on false signals)",
                "Sharpe Ratio": "0.6-1.2 (depends heavily on market regime)",
                "Max Drawdown": "20-30% (whipsaw periods can be rough)",
                "Trade Frequency": "0.3-1 trades per week (only trades on crossovers)"
            }
        )

    # Bollinger Band Squeeze
    elif "bollinger" in name_lower or "bb" in name_lower:
        return StrategyAnalysis(
            strategy=StrategyInfo(
                name=strategy_name,
                type=StrategyType.VOLATILITY,
                indicators=["Bollinger Bands", "BB Width"],
                entry_rules=["Price touches lower band + BB width shrinking", "Buy on band bounce"],
                exit_rules=["Price touches upper band", "Stop loss at lower band - 2%"],
                parameters={"period": 20, "std_dev": 2},
                timeframe="daily"
            ),
            how_it_works=(
                "Bollinger Bands create an envelope around the price using standard deviations. When bands squeeze "
                "together (low volatility), it often precedes a breakout. The strategy buys when price touches the "
                "lower band during a squeeze, anticipating either a bounce back to the middle or a breakout move. "
                "Exits at the upper band to capture the full channel move."
            ),
            why_it_works=(
                "Volatility cycles between low and high periods. During low volatility (tight bands), the market is "
                "coiling like a spring. When price touches the lower band, it's at the edge of the 'normal' range. "
                "Often this marks either a reversal point or the start of a breakout. The strategy capitalizes on "
                "the fact that volatility tends to expand after compression periods."
            ),
            best_conditions=[
                "Range-bound markets with periodic breakouts",
                "Stocks with clear volatility cycles",
                "After periods of consolidation (tight bands)",
                "Markets with defined support/resistance levels"
            ],
            risk_factors=[
                "**Direction Risk**: Bands don't tell you which direction the breakout will go",
                "**False Breakout Risk**: Price can touch bands multiple times before real move",
                "**Trend Risk**: In strong trends, price can ride the upper/lower band for extended periods",
                "**Squeeze Duration Risk**: Bands can stay tight for long periods before expansion",
                "**Gap Risk**: Breakouts can gap through stop losses"
            ],
            typical_performance={
                "Win Rate": "55-65% (band bounces work more often than not)",
                "Average Win": "4-8% (captures channel width)",
                "Average Loss": "2-4% (tight stops at band edges)",
                "Sharpe Ratio": "0.9-1.4 (good risk-adjusted returns in right conditions)",
                "Max Drawdown": "12-20% (relatively contained)",
                "Trade Frequency": "1-3 trades per week (frequent touches in volatile markets)"
            }
        )

    # Moving Average Crossover
    elif "ma" in name_lower and "cross" in name_lower:
        return StrategyAnalysis(
            strategy=StrategyInfo(
                name=strategy_name,
                type=StrategyType.TREND_FOLLOWING,
                indicators=["SMA 50", "SMA 200"],
                entry_rules=["Fast MA crosses above slow MA (Golden Cross)"],
                exit_rules=["Fast MA crosses below slow MA (Death Cross)"],
                parameters={"fast_period": 50, "slow_period": 200},
                timeframe="daily"
            ),
            how_it_works=(
                "Uses two moving averages of different speeds. When the faster MA (e.g., 50-day) crosses above the "
                "slower MA (e.g., 200-day), it's called a 'Golden Cross' - signals a new uptrend forming. Buy here. "
                "When fast crosses below slow ('Death Cross'), the uptrend is ending - sell here. The strategy aims "
                "to stay on the right side of major trends."
            ),
            why_it_works=(
                "Moving averages smooth out price noise and show the underlying trend direction. When the short-term "
                "average rises above the long-term average, it means recent prices are higher than historical prices - "
                "a new uptrend. This works because trends persist due to momentum, and the crossover identifies when "
                "momentum has shifted from down to up (or vice versa)."
            ),
            best_conditions=[
                "Strong, persistent trends in either direction",
                "Longer timeframes (daily, weekly) - too laggy for intraday",
                "Market indices and large-cap stocks with smooth price action",
                "Markets with low noise and clear directional movement"
            ],
            risk_factors=[
                "**Extreme Lag**: Very slow to enter and exit - misses beginning and end of trends",
                "**Whipsaw Risk**: Sideways markets generate many false crossovers",
                "**Large Drawdowns**: Can give back significant profits before exit signal",
                "**Missed Opportunities**: Often still in cash when big moves start",
                "**Low Frequency**: Very few trades per year with long-period MAs"
            ],
            typical_performance={
                "Win Rate": "35-45% (low win rate but big wins)",
                "Average Win": "20-40% (captures major trends)",
                "Average Loss": "5-10% (whipsaws in choppy markets)",
                "Sharpe Ratio": "0.5-1.0 (highly regime-dependent)",
                "Max Drawdown": "25-40% (can be painful in choppy periods)",
                "Trade Frequency": "0.1-0.5 trades per week (very infrequent with 50/200 MAs)"
            }
        )

    # Momentum Strategy
    elif "momentum" in name_lower or "mom" in name_lower:
        return StrategyAnalysis(
            strategy=StrategyInfo(
                name=strategy_name,
                type=StrategyType.MOMENTUM,
                indicators=["Rate of Change", "RSI"],
                entry_rules=["ROC > 5% and RSI > 60 (strong momentum)"],
                exit_rules=["ROC < 0 or RSI < 40", "Trailing stop 8%"],
                parameters={"roc_period": 20, "roc_threshold": 5, "rsi_period": 14},
                timeframe="daily"
            ),
            how_it_works=(
                "Momentum strategies buy stocks that are already moving strongly upward (the opposite of mean reversion). "
                "Uses Rate of Change to identify fast movers and RSI to confirm strength. Enters when both show strong "
                "positive momentum, betting that 'winners keep winning'. Exits when momentum fades or reverses."
            ),
            why_it_works=(
                "Price momentum is one of the most persistent anomalies in markets. Stocks that have performed well "
                "recently tend to continue performing well for a period. This works due to: (1) herding behavior - "
                "investors chase winners, (2) under-reaction to news - good news takes time to be fully priced in, "
                "(3) positive feedback loops - rising prices attract more buyers. The strategy rides these momentum waves."
            ),
            best_conditions=[
                "Bull markets with strong sector rotations",
                "High-growth, high-momentum stocks (tech, small-caps)",
                "Markets with clear winners and losers",
                "Trending markets with sustained directional movement"
            ],
            risk_factors=[
                "**Reversal Risk**: Momentum can reverse violently and quickly",
                "**High Volatility**: Momentum stocks tend to be more volatile",
                "**Crowding Risk**: When everyone uses momentum, reversals are worse",
                "**Valuation Risk**: Often buys expensive stocks that eventually correct",
                "**Regime Risk**: Performs terribly in mean-reverting or bear markets"
            ],
            typical_performance={
                "Win Rate": "45-55% (roughly coin flip)",
                "Average Win": "12-18% (catches strong moves)",
                "Average Loss": "6-9% (stopped out when momentum breaks)",
                "Sharpe Ratio": "0.7-1.3 (good in bull markets, poor in bear markets)",
                "Max Drawdown": "25-35% (momentum crashes can be severe)",
                "Trade Frequency": "1-2 trades per week (active strategy)"
            }
        )

    # Default/Generic Analysis
    else:
        return _generic_strategy_analysis(strategy_name)


def _analyze_strategy_by_config(config: Dict[str, Any]) -> StrategyAnalysis:
    """Analyze strategy by configuration."""
    indicators = config.get("indicators", [])
    entry_rules = config.get("entry_rules", [])
    exit_rules = config.get("exit_rules", [])
    parameters = config.get("parameters", {})

    # Infer strategy type from indicators
    strategy_type = _infer_strategy_type(indicators, entry_rules)

    strategy_info = StrategyInfo(
        name=config.get("name", "Custom Strategy"),
        type=strategy_type,
        indicators=indicators,
        entry_rules=entry_rules,
        exit_rules=exit_rules,
        parameters=parameters,
        timeframe=config.get("timeframe", "daily")
    )

    # Generate analysis based on indicators and rules
    analysis = _generate_analysis_from_config(strategy_info)

    return analysis


def _infer_strategy_type(indicators: List[str], rules: List[str]) -> StrategyType:
    """Infer strategy type from indicators and rules."""
    indicators_str = " ".join(indicators).lower()
    rules_str = " ".join(rules).lower()
    combined = indicators_str + " " + rules_str

    if "rsi" in combined and ("oversold" in combined or "mean" in combined):
        return StrategyType.MEAN_REVERSION
    elif "macd" in combined or "moving average" in combined or "ma" in indicators_str:
        return StrategyType.TREND_FOLLOWING
    elif "momentum" in combined or "roc" in combined:
        return StrategyType.MOMENTUM
    elif "bollinger" in combined or "volatility" in combined:
        return StrategyType.VOLATILITY
    elif "breakout" in combined or "resistance" in combined:
        return StrategyType.BREAKOUT
    else:
        return StrategyType.HYBRID


def _generate_analysis_from_config(strategy: StrategyInfo) -> StrategyAnalysis:
    """Generate analysis from strategy configuration."""

    how_it_works_parts = []
    for indicator in strategy.indicators:
        how_it_works_parts.append(f"Uses {indicator} to measure market conditions.")
    how_it_works_parts.append(f"Enters when: {', '.join(strategy.entry_rules[:2])}")
    how_it_works_parts.append(f"Exits when: {', '.join(strategy.exit_rules[:2])}")

    how_it_works = " ".join(how_it_works_parts)

    # Type-specific explanations
    type_explanations = {
        StrategyType.TREND_FOLLOWING: (
            "Trend following strategies work because trends persist due to momentum effects. "
            "Once a trend establishes, it tends to continue as investors herd in the same direction."
        ),
        StrategyType.MEAN_REVERSION: (
            "Mean reversion works because markets overreact to news and emotions. When prices "
            "deviate too far from their average, they tend to snap back as rational pricing returns."
        ),
        StrategyType.MOMENTUM: (
            "Momentum strategies work because 'winners keep winning' for a period. Under-reaction "
            "to news and herding behavior cause strong moves to persist longer than expected."
        ),
        StrategyType.VOLATILITY: (
            "Volatility strategies work by exploiting the cyclical nature of volatility. Low volatility "
            "periods precede high volatility moves, and vice versa, creating trading opportunities."
        ),
        StrategyType.BREAKOUT: (
            "Breakout strategies work because consolidation periods build up pressure that releases "
            "in directional moves. Support/resistance breaks often lead to sustained trends."
        ),
    }

    why_it_works = type_explanations.get(strategy.type, "Strategy aims to exploit market inefficiencies and behavioral patterns.")

    # Best conditions by type
    conditions_by_type = {
        StrategyType.TREND_FOLLOWING: [
            "Strong trending markets",
            "Longer timeframes (daily/weekly)",
            "Low-noise, directional price action"
        ],
        StrategyType.MEAN_REVERSION: [
            "Range-bound, choppy markets",
            "Normal volatility environments",
            "Stocks with historical mean-reverting behavior"
        ],
        StrategyType.MOMENTUM: [
            "Bull markets with sector rotation",
            "High-volatility, high-growth stocks",
            "Markets with clear momentum effects"
        ],
        StrategyType.VOLATILITY: [
            "After low volatility periods",
            "Range-bound markets before breakouts",
            "Stocks with volatility cycles"
        ],
        StrategyType.BREAKOUT: [
            "After consolidation periods",
            "Strong support/resistance levels present",
            "High-volume confirmation of breaks"
        ],
    }

    best_conditions = conditions_by_type.get(strategy.type, ["Various market conditions"])

    # Common risk factors
    risk_factors = [
        f"**Market Regime Risk**: {strategy.type.value} strategies perform poorly in certain market regimes",
        "**Parameter Risk**: Performance highly sensitive to parameter choices",
        "**Overfitting Risk**: Historical performance may not predict future results",
        "**Slippage Risk**: Real-world execution costs can erode returns",
        "**Black Swan Risk**: Unexpected events can cause outsized losses"
    ]

    return StrategyAnalysis(
        strategy=strategy,
        how_it_works=how_it_works,
        why_it_works=why_it_works,
        best_conditions=best_conditions,
        risk_factors=risk_factors,
        typical_performance={
            "Performance": "Varies based on market conditions and parameters",
            "Note": "Run backtests to get specific performance metrics for this configuration"
        }
    )


def _generic_strategy_analysis(strategy_name: str) -> StrategyAnalysis:
    """Generic analysis for unknown strategies."""
    return StrategyAnalysis(
        strategy=StrategyInfo(
            name=strategy_name,
            type=StrategyType.HYBRID,
            indicators=["Unknown"],
            entry_rules=["Configuration not provided"],
            exit_rules=["Configuration not provided"],
            parameters={},
            timeframe="unknown"
        ),
        how_it_works=(
            f"Strategy '{strategy_name}' details not provided. To get a detailed analysis, please provide "
            "the strategy configuration including indicators, entry rules, exit rules, and parameters."
        ),
        why_it_works="Analysis requires strategy configuration details.",
        best_conditions=["Depends on strategy implementation"],
        risk_factors=["Cannot assess without strategy details"],
        typical_performance={
            "Note": "Provide strategy configuration for detailed performance expectations"
        }
    )


async def interpret_results_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Interprets strategy results and provides actionable insights with grading.

    Args:
        arguments: Dict with 'metrics' and optional 'strategy_type'

    Returns:
        Dict with grade, score, dimensions, strengths, weaknesses, recommendation
    """
    metrics_dict = arguments["metrics"]
    strategy_type = arguments.get("strategy_type")

    # Convert to StrategyMetrics
    metrics = StrategyMetrics(
        total_return=metrics_dict["total_return"],
        sharpe_ratio=metrics_dict.get("sharpe_ratio"),
        max_drawdown=metrics_dict["max_drawdown"],
        win_rate=metrics_dict["win_rate"],
        profit_factor=metrics_dict.get("profit_factor"),
        total_trades=metrics_dict["total_trades"],
        trades_per_week=metrics_dict.get("trades_per_week", 0),
        avg_win=metrics_dict.get("avg_win"),
        avg_loss=metrics_dict.get("avg_loss"),
        avg_hold_days=metrics_dict.get("avg_hold_days"),
        volatility=metrics_dict.get("volatility")
    )

    # Calculate performance score across dimensions
    dimensions = _calculate_performance_dimensions(metrics)
    total_score = sum([
        dimensions.returns,
        dimensions.risk_adjusted,
        dimensions.consistency,
        dimensions.trade_efficiency,
        dimensions.drawdown_control
    ])

    # Assign grade
    grade = _score_to_grade(total_score)

    # Identify strengths and weaknesses
    strengths = _identify_strengths(metrics, dimensions)
    weaknesses = _identify_weaknesses(metrics, dimensions)

    # Generate recommendation
    recommendation = _generate_recommendation(grade, total_score, metrics, strategy_type)

    # Generate action items
    action_items = _generate_action_items(weaknesses, metrics)

    interpretation = InterpretedResults(
        grade=grade,
        score=total_score,
        dimensions=dimensions,
        strengths=strengths,
        weaknesses=weaknesses,
        recommendation=recommendation,
        action_items=action_items
    )

    return interpretation.model_dump()


def _calculate_performance_dimensions(metrics: StrategyMetrics) -> PerformanceDimensions:
    """Calculate performance scores across 5 dimensions (0-20 each)."""

    # Returns dimension (0-20)
    returns_score = min(20, max(0, metrics.total_return / 5))  # 100% return = 20 points

    # Risk-adjusted dimension (0-20) - based on Sharpe
    if metrics.sharpe_ratio:
        risk_adjusted_score = min(20, max(0, metrics.sharpe_ratio * 10))  # Sharpe 2.0 = 20 points
    else:
        # Estimate from win rate and returns
        risk_adjusted_score = min(20, max(0, (metrics.win_rate / 5) + (metrics.total_return / 10)))

    # Consistency dimension (0-20) - based on win rate and profit factor
    consistency_base = metrics.win_rate / 5  # 100% win rate = 20 points
    if metrics.profit_factor:
        consistency_bonus = min(5, metrics.profit_factor)
        consistency_score = min(20, consistency_base + consistency_bonus)
    else:
        consistency_score = min(20, consistency_base)

    # Trade efficiency (0-20) - based on trade frequency and quality
    if metrics.trades_per_week < 0.2:
        # Too few trades
        efficiency_score = 5
    elif metrics.trades_per_week > 10:
        # Too many trades (overtrading)
        efficiency_score = 10
    else:
        # Good frequency
        frequency_score = 12
        # Bonus for good profit factor
        if metrics.profit_factor and metrics.profit_factor > 1.5:
            efficiency_score = min(20, frequency_score + 5)
        else:
            efficiency_score = frequency_score

    # Drawdown control (0-20) - lower drawdown is better
    drawdown_pct = abs(metrics.max_drawdown)
    if drawdown_pct < 10:
        drawdown_score = 20
    elif drawdown_pct < 20:
        drawdown_score = 15
    elif drawdown_pct < 30:
        drawdown_score = 10
    elif drawdown_pct < 40:
        drawdown_score = 5
    else:
        drawdown_score = 2

    return PerformanceDimensions(
        returns=round(returns_score, 1),
        risk_adjusted=round(risk_adjusted_score, 1),
        consistency=round(consistency_score, 1),
        trade_efficiency=round(efficiency_score, 1),
        drawdown_control=round(drawdown_score, 1)
    )


def _score_to_grade(score: float) -> PerformanceGrade:
    """Convert numeric score to letter grade."""
    if score >= 95:
        return PerformanceGrade.A_PLUS
    elif score >= 90:
        return PerformanceGrade.A
    elif score >= 85:
        return PerformanceGrade.A_MINUS
    elif score >= 80:
        return PerformanceGrade.B_PLUS
    elif score >= 75:
        return PerformanceGrade.B
    elif score >= 70:
        return PerformanceGrade.B_MINUS
    elif score >= 65:
        return PerformanceGrade.C_PLUS
    elif score >= 60:
        return PerformanceGrade.C
    elif score >= 55:
        return PerformanceGrade.C_MINUS
    elif score >= 50:
        return PerformanceGrade.D
    else:
        return PerformanceGrade.F


def _identify_strengths(metrics: StrategyMetrics, dimensions: PerformanceDimensions) -> List[str]:
    """Identify key strengths based on metrics."""
    strengths = []

    if metrics.total_return > 50:
        strengths.append(f"Excellent returns: {metrics.total_return:.1f}% total return")
    elif metrics.total_return > 20:
        strengths.append(f"Strong returns: {metrics.total_return:.1f}% total return")

    if metrics.win_rate > 70:
        strengths.append(f"High win rate: {metrics.win_rate:.1f}% of trades profitable")
    elif metrics.win_rate > 55:
        strengths.append(f"Good win rate: {metrics.win_rate:.1f}% success rate")

    if metrics.sharpe_ratio and metrics.sharpe_ratio > 1.5:
        strengths.append(f"Excellent risk-adjusted returns: Sharpe ratio of {metrics.sharpe_ratio:.2f}")
    elif metrics.sharpe_ratio and metrics.sharpe_ratio > 1.0:
        strengths.append(f"Good risk-adjusted returns: Sharpe ratio of {metrics.sharpe_ratio:.2f}")

    if abs(metrics.max_drawdown) < 15:
        strengths.append(f"Low drawdown: Maximum drawdown only {abs(metrics.max_drawdown):.1f}%")
    elif abs(metrics.max_drawdown) < 25:
        strengths.append(f"Controlled drawdown: {abs(metrics.max_drawdown):.1f}% maximum drawdown")

    if metrics.profit_factor and metrics.profit_factor > 2.0:
        strengths.append(f"Excellent profit factor: {metrics.profit_factor:.2f} (wins much larger than losses)")
    elif metrics.profit_factor and metrics.profit_factor > 1.5:
        strengths.append(f"Strong profit factor: {metrics.profit_factor:.2f}")

    if dimensions.trade_efficiency > 15:
        strengths.append(f"Efficient trading: Good balance of frequency and quality")

    if not strengths:
        strengths.append("Strategy shows some positive characteristics")

    return strengths


def _identify_weaknesses(metrics: StrategyMetrics, dimensions: PerformanceDimensions) -> List[str]:
    """Identify key weaknesses based on metrics."""
    weaknesses = []

    if metrics.total_return < 10:
        weaknesses.append(f"Low returns: Only {metrics.total_return:.1f}% total return")

    if metrics.win_rate < 40:
        weaknesses.append(f"Low win rate: {metrics.win_rate:.1f}% success rate (most trades lose)")

    if metrics.sharpe_ratio and metrics.sharpe_ratio < 0.5:
        weaknesses.append(f"Poor risk-adjusted returns: Sharpe ratio of {metrics.sharpe_ratio:.2f}")

    if abs(metrics.max_drawdown) > 35:
        weaknesses.append(f"High drawdown: {abs(metrics.max_drawdown):.1f}% maximum drawdown is concerning")
    elif abs(metrics.max_drawdown) > 25:
        weaknesses.append(f"Elevated drawdown: {abs(metrics.max_drawdown):.1f}% drawdown may be uncomfortable")

    if metrics.profit_factor and metrics.profit_factor < 1.2:
        weaknesses.append(f"Low profit factor: {metrics.profit_factor:.2f} means wins barely exceed losses")

    if metrics.trades_per_week < 0.2:
        weaknesses.append(f"Low trade frequency: Only {metrics.trades_per_week:.2f} trades per week")
    elif metrics.trades_per_week > 10:
        weaknesses.append(f"Overtrading: {metrics.trades_per_week:.1f} trades per week may incur high costs")

    if metrics.total_trades < 30:
        weaknesses.append(f"Small sample size: Only {metrics.total_trades} trades limits statistical confidence")

    if not weaknesses:
        weaknesses.append("No major weaknesses identified")

    return weaknesses


def _generate_recommendation(grade: PerformanceGrade, score: float,
                            metrics: StrategyMetrics, strategy_type: Optional[str]) -> str:
    """Generate investment recommendation based on performance."""

    if score >= 85:
        return (
            f"STRONG BUY - This strategy shows excellent performance with a {grade.value} grade ({score:.0f}/100). "
            f"With {metrics.total_return:.1f}% returns and {abs(metrics.max_drawdown):.1f}% max drawdown, "
            "it demonstrates strong risk-adjusted returns. Consider allocating a significant portion of "
            "your portfolio to this strategy, but always maintain proper diversification."
        )
    elif score >= 75:
        return (
            f"BUY - This strategy earns a {grade.value} grade ({score:.0f}/100) with solid performance. "
            f"Returns of {metrics.total_return:.1f}% and a win rate of {metrics.win_rate:.1f}% suggest "
            "it's a reliable strategy worth deploying. Consider moderate allocation with continued monitoring."
        )
    elif score >= 65:
        return (
            f"HOLD/MODERATE - Strategy receives a {grade.value} grade ({score:.0f}/100). "
            "Performance is acceptable but not outstanding. Consider using with reduced position sizing "
            "or as part of a diversified strategy portfolio. May benefit from optimization."
        )
    elif score >= 55:
        return (
            f"CAUTION - {grade.value} grade ({score:.0f}/100) indicates below-average performance. "
            "Strategy shows some potential but has significant weaknesses. Only use with very small "
            "position sizes while working to improve performance. Consider this experimental."
        )
    else:
        return (
            f"DO NOT TRADE - {grade.value} grade ({score:.0f}/100) indicates poor performance. "
            "This strategy needs significant work before live trading. Focus on identifying and fixing "
            "the root causes of underperformance. Do not risk real capital until performance improves substantially."
        )


def _generate_action_items(weaknesses: List[str], metrics: StrategyMetrics) -> List[str]:
    """Generate specific action items to address weaknesses."""
    actions = []

    if metrics.win_rate < 45:
        actions.append("Tighten entry rules to be more selective and improve win rate")
        actions.append("Analyze losing trades to identify patterns and filter them out")

    if abs(metrics.max_drawdown) > 30:
        actions.append("Implement stricter stop losses to limit drawdown")
        actions.append("Add position sizing rules that reduce exposure during volatile periods")

    if metrics.total_return < 15:
        actions.append("Optimize parameters to improve return potential")
        actions.append("Consider combining with other strategies for diversification")

    if metrics.trades_per_week < 0.3:
        actions.append("Relax entry conditions to increase trade frequency")
        actions.append("Consider shorter timeframes or additional symbols to trade")

    if metrics.trades_per_week > 8:
        actions.append("Add filters to reduce overtrading and transaction costs")
        actions.append("Increase minimum hold period to avoid churning")

    if metrics.profit_factor and metrics.profit_factor < 1.3:
        actions.append("Improve exit strategy to let winners run longer")
        actions.append("Cut losses faster with tighter stop losses")

    if metrics.sharpe_ratio and metrics.sharpe_ratio < 0.7:
        actions.append("Reduce position size to lower volatility")
        actions.append("Focus on improving consistency rather than chasing returns")

    if metrics.total_trades < 40:
        actions.append("Run longer backtest period to increase sample size")
        actions.append("Add more symbols or reduce holding periods for more trades")

    if not actions:
        actions.append("Continue monitoring performance and market conditions")
        actions.append("Consider minor parameter optimization to fine-tune results")

    return actions[:6]  # Return top 6 actions


async def select_best_strategies_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ranks and selects best performing strategies from results.

    Args:
        arguments: Dict with 'results', optional 'filters', and 'top_n'

    Returns:
        Dict with ranked list of top strategies
    """
    results = arguments["results"]
    filters = arguments.get("filters", {})
    top_n = arguments.get("top_n", 10)

    # Convert results to StrategyResult objects and score them
    scored_strategies = []
    for result_dict in results:
        try:
            metrics = StrategyMetrics(**result_dict["metrics"])
            dimensions = _calculate_performance_dimensions(metrics)
            score = sum([
                dimensions.returns,
                dimensions.risk_adjusted,
                dimensions.consistency,
                dimensions.trade_efficiency,
                dimensions.drawdown_control
            ])
            grade = _score_to_grade(score)

            # Apply filters
            if not _passes_filters(metrics, filters):
                continue

            scored_strategies.append({
                "strategy_name": result_dict.get("strategy_name", "Unknown"),
                "metrics": metrics.model_dump(),
                "score": score,
                "grade": grade.value,
                "rank": 0  # Will be set after sorting
            })
        except Exception as e:
            continue

    # Sort by score descending
    scored_strategies.sort(key=lambda x: x["score"], reverse=True)

    # Assign ranks and take top N
    for i, strategy in enumerate(scored_strategies[:top_n], 1):
        strategy["rank"] = i

    return {
        "top_strategies": scored_strategies[:top_n],
        "total_evaluated": len(results),
        "total_passed_filters": len(scored_strategies),
        "filters_applied": filters
    }


def _passes_filters(metrics: StrategyMetrics, filters: Dict[str, Any]) -> bool:
    """Check if metrics pass filter criteria."""
    if "min_sharpe" in filters and (not metrics.sharpe_ratio or metrics.sharpe_ratio < filters["min_sharpe"]):
        return False

    if "max_drawdown" in filters and abs(metrics.max_drawdown) > filters["max_drawdown"]:
        return False

    if "min_trades" in filters and metrics.total_trades < filters["min_trades"]:
        return False

    if "min_win_rate" in filters and metrics.win_rate < filters["min_win_rate"]:
        return False

    return True


async def explain_indicator_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Provides educational explanation of technical indicators.

    Args:
        arguments: Dict with 'indicator' name and optional 'detail_level'

    Returns:
        Dict with comprehensive indicator explanation
    """
    indicator = arguments["indicator"].upper()
    detail_level = arguments.get("detail_level", "intermediate")

    # Get explanation for the indicator
    explanation = _get_indicator_explanation(indicator, detail_level)

    return explanation.model_dump()


def _get_indicator_explanation(indicator: str, detail_level: str) -> IndicatorExplanation:
    """Get detailed explanation for a specific indicator."""

    # RSI (Relative Strength Index)
    if "RSI" in indicator:
        return IndicatorExplanation(
            indicator_name="RSI (Relative Strength Index)",
            category="Momentum",
            description=(
                "RSI measures the speed and magnitude of recent price changes to identify overbought "
                "or oversold conditions. It oscillates between 0 and 100, with readings above 70 "
                "considered overbought and below 30 considered oversold."
            ),
            calculation=(
                "RSI = 100 - (100 / (1 + RS)), where RS = Average Gain / Average Loss over N periods "
                "(typically 14 periods). The calculation uses exponential moving averages of up and down moves."
            ),
            interpretation={
                "Above 70": "Overbought - price may be overextended and due for a pullback",
                "Below 30": "Oversold - price may have fallen too far and could bounce",
                "50": "Neutral - no strong momentum in either direction",
                "Divergence": "When price makes new high/low but RSI doesn't - signals potential reversal",
                "Failure Swings": "RSI reversal patterns that can predict price reversals"
            },
            use_cases=[
                "Mean reversion: Buy at RSI < 30, sell at RSI > 70",
                "Trend confirmation: RSI > 50 confirms uptrend, < 50 confirms downtrend",
                "Divergence trading: Spot when RSI disagrees with price direction",
                "Overbought/oversold filters: Avoid buying at extreme levels",
                "Range-bound markets: Works best when price oscillates in a range"
            ],
            limitations=[
                "Can stay overbought/oversold for extended periods in strong trends",
                "Prone to false signals in choppy, whipsaw markets",
                "Lagging indicator - reacts to price moves after they happen",
                "Period selection (14 is common) is arbitrary and affects sensitivity",
                "Not effective in strongly trending markets (catching falling knives)"
            ],
            example_strategies=[
                "RSI Mean Reversion: Buy RSI < 30, sell RSI > 70",
                "RSI Divergence: Trade when RSI diverges from price",
                "RSI Trend Filter: Only buy when RSI > 50 in uptrends",
                "RSI Range Trading: Fade extremes in sideways markets"
            ]
        )

    # MACD (Moving Average Convergence Divergence)
    elif "MACD" in indicator:
        return IndicatorExplanation(
            indicator_name="MACD (Moving Average Convergence Divergence)",
            category="Trend / Momentum",
            description=(
                "MACD shows the relationship between two exponential moving averages (typically 12 and 26 periods). "
                "It consists of the MACD line (fast EMA - slow EMA), signal line (9-period EMA of MACD), and "
                "histogram (MACD - signal). Used to identify trend changes and momentum shifts."
            ),
            calculation=(
                "MACD Line = 12-period EMA - 26-period EMA\n"
                "Signal Line = 9-period EMA of MACD Line\n"
                "Histogram = MACD Line - Signal Line"
            ),
            interpretation={
                "MACD > Signal": "Bullish signal - upward momentum building",
                "MACD < Signal": "Bearish signal - downward momentum building",
                "Crossover Above": "Buy signal when MACD crosses above signal line",
                "Crossover Below": "Sell signal when MACD crosses below signal line",
                "Histogram Expanding": "Momentum strengthening in current direction",
                "Histogram Contracting": "Momentum weakening, potential reversal ahead",
                "Zero Line Cross": "MACD crossing zero indicates trend change"
            },
            use_cases=[
                "Trend following: Buy on MACD crossover above signal, sell on crossover below",
                "Momentum confirmation: Use histogram to confirm trend strength",
                "Divergence trading: When MACD diverges from price, signals reversal",
                "Zero-line crosses: Enter when MACD crosses zero line",
                "Histogram reversals: Trade when histogram changes direction"
            ],
            limitations=[
                "Lagging indicator - enters late and exits late",
                "Prone to whipsaws in sideways, choppy markets",
                "False signals are common in range-bound conditions",
                "Gives back significant profits due to late exit signals",
                "Works poorly in low-volatility environments"
            ],
            example_strategies=[
                "MACD Crossover: Buy when MACD crosses above signal",
                "MACD + Zero Line: Enter only when MACD crosses signal above zero",
                "MACD Divergence: Trade divergences between MACD and price",
                "MACD Histogram: Buy when histogram turns positive"
            ]
        )

    # Bollinger Bands
    elif "BOLLINGER" in indicator or "BB" in indicator:
        return IndicatorExplanation(
            indicator_name="Bollinger Bands",
            category="Volatility / Trend",
            description=(
                "Bollinger Bands create a dynamic envelope around price using standard deviations. "
                "Consists of a middle band (20-period SMA) and upper/lower bands (2 standard deviations away). "
                "The bands expand during high volatility and contract during low volatility."
            ),
            calculation=(
                "Middle Band = 20-period Simple Moving Average (SMA)\n"
                "Upper Band = Middle Band + (2 × 20-period Standard Deviation)\n"
                "Lower Band = Middle Band - (2 × 20-period Standard Deviation)\n"
                "BB Width = (Upper Band - Lower Band) / Middle Band × 100"
            ),
            interpretation={
                "Price at Upper Band": "Overbought condition, possible reversal or continuation",
                "Price at Lower Band": "Oversold condition, possible bounce or breakdown",
                "Band Squeeze": "Low volatility, often precedes breakout",
                "Band Expansion": "High volatility, strong move underway",
                "Walking the Bands": "In strong trends, price can ride upper/lower band",
                "Middle Band": "Acts as support/resistance and dynamic average"
            },
            use_cases=[
                "Mean reversion: Buy at lower band, sell at upper band in ranges",
                "Volatility breakouts: Trade when bands squeeze then expand",
                "Trend continuation: Ride upper band in uptrends, lower in downtrends",
                "Overbought/oversold: Fade extremes in range-bound markets",
                "Bollinger Squeeze: Trade the breakout after prolonged low volatility"
            ],
            limitations=[
                "Doesn't indicate direction of breakout, only that one is likely",
                "Can give false signals when price touches bands multiple times",
                "In strong trends, price can ride bands for long periods",
                "Band touches are not automatic reversal signals",
                "Requires additional indicators to confirm trade direction"
            ],
            example_strategies=[
                "Bollinger Bounce: Buy lower band, sell upper band in ranges",
                "Bollinger Squeeze Breakout: Trade breakout after squeeze",
                "Bollinger Trend: Ride upper band in uptrends",
                "Double Bollinger: Use multiple band sets for entries/exits"
            ]
        )

    # Moving Averages
    elif "MOVING AVERAGE" in indicator or "MA" in indicator or "SMA" in indicator or "EMA" in indicator:
        return IndicatorExplanation(
            indicator_name="Moving Averages (SMA/EMA)",
            category="Trend",
            description=(
                "Moving averages smooth out price data by creating an average price over a specific period. "
                "Simple Moving Average (SMA) weights all periods equally. Exponential Moving Average (EMA) "
                "gives more weight to recent prices. Used to identify trend direction and support/resistance."
            ),
            calculation=(
                "SMA = Sum of N closing prices / N\n"
                "EMA = (Close - Previous EMA) × Multiplier + Previous EMA, where Multiplier = 2/(N+1)\n"
                "Common periods: 10, 20, 50, 100, 200 days"
            ),
            interpretation={
                "Price Above MA": "Bullish - uptrend in progress",
                "Price Below MA": "Bearish - downtrend in progress",
                "MA Sloping Up": "Upward trend",
                "MA Sloping Down": "Downward trend",
                "MA Crossover": "When fast MA crosses slow MA, signals trend change",
                "Golden Cross": "50 MA crosses above 200 MA - bullish",
                "Death Cross": "50 MA crosses below 200 MA - bearish"
            },
            use_cases=[
                "Trend identification: Price above/below MA indicates trend direction",
                "Dynamic support/resistance: MAs act as support in uptrends, resistance in downtrends",
                "Crossover strategies: Trade when fast MA crosses slow MA",
                "Multiple MA ribbons: Use several MAs to gauge trend strength",
                "Pullback entries: Buy when price pulls back to MA in uptrend"
            ],
            limitations=[
                "Extremely lagging indicator, especially with longer periods",
                "Whipsaws common in sideways markets",
                "Late entries and exits - miss beginning and end of trends",
                "Period selection is arbitrary (why 50 vs 49?)",
                "Can give back large profits while waiting for exit signal"
            ],
            example_strategies=[
                "MA Crossover: Buy when 50 crosses above 200",
                "Price/MA Cross: Buy when price crosses above MA",
                "MA Pullback: Buy pullbacks to MA in uptrends",
                "Multiple MA: Use MA ribbon for trend strength"
            ]
        )

    # Default for unknown indicators
    else:
        return IndicatorExplanation(
            indicator_name=indicator,
            category="Unknown",
            description=f"Information about '{indicator}' not available in the knowledge base.",
            calculation="Calculation method not specified.",
            interpretation={"Note": "Please provide more details about this indicator."},
            use_cases=["Check indicator documentation for usage examples"],
            limitations=["Indicator details not available"],
            example_strategies=["Consult strategy literature for this indicator"]
        )
