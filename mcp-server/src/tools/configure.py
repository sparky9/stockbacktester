"""Configuration tools for system setup and validation."""

import sys
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from types.schemas import (
    ConfigurationProfile,
    ConfigurationValidation,
    OptimizationSuggestion,
    RiskAssessment,
    RiskLevel,
    StrategyType,
)


async def configure_system_tool(arguments: Dict[str, Any], project_root: Path) -> Dict[str, Any]:
    """
    Interactive wizard that generates YAML configuration files.

    Args:
        arguments: Dict with risk_tolerance, timeframe, and optional preferences
        project_root: Path to project root directory

    Returns:
        Dict with generated configuration and file path
    """
    risk_tolerance = RiskLevel(arguments["risk_tolerance"])
    timeframe = arguments["timeframe"]
    target_return = arguments.get("target_return")
    max_drawdown = arguments.get("max_drawdown")
    strategy_types = arguments.get("strategy_types", [])

    # Generate configuration based on inputs
    config = _generate_configuration(
        risk_tolerance=risk_tolerance,
        timeframe=timeframe,
        target_return=target_return,
        max_drawdown=max_drawdown,
        strategy_types=strategy_types
    )

    # Convert to YAML format
    yaml_config = _config_to_yaml(config)

    # Optionally save to file
    config_name = f"config_{risk_tolerance.value.lower().replace(' ', '_')}_{timeframe}.yaml"
    config_path = project_root / config_name

    return {
        "configuration": config,
        "yaml": yaml_config,
        "recommended_filename": config_name,
        "message": (
            f"Generated configuration for {risk_tolerance.value} risk, {timeframe} timeframe. "
            f"Save this as '{config_name}' in your project root to use it."
        )
    }


def _generate_configuration(
    risk_tolerance: RiskLevel,
    timeframe: str,
    target_return: Optional[float],
    max_drawdown: Optional[float],
    strategy_types: List[str]
) -> Dict[str, Any]:
    """Generate configuration based on user preferences."""

    # Risk-based defaults
    risk_configs = {
        RiskLevel.VERY_LOW: {
            "max_positions": 1,
            "position_size_pct": 10,
            "stop_loss_pct": 3,
            "take_profit_pct": 6,
            "max_drawdown_pct": 10,
            "min_sharpe": 1.5,
            "min_win_rate": 60,
        },
        RiskLevel.LOW: {
            "max_positions": 2,
            "position_size_pct": 15,
            "stop_loss_pct": 5,
            "take_profit_pct": 10,
            "max_drawdown_pct": 15,
            "min_sharpe": 1.2,
            "min_win_rate": 55,
        },
        RiskLevel.MODERATE: {
            "max_positions": 3,
            "position_size_pct": 20,
            "stop_loss_pct": 7,
            "take_profit_pct": 14,
            "max_drawdown_pct": 20,
            "min_sharpe": 1.0,
            "min_win_rate": 50,
        },
        RiskLevel.HIGH: {
            "max_positions": 4,
            "position_size_pct": 25,
            "stop_loss_pct": 10,
            "take_profit_pct": 20,
            "max_drawdown_pct": 30,
            "min_sharpe": 0.8,
            "min_win_rate": 45,
        },
        RiskLevel.VERY_HIGH: {
            "max_positions": 5,
            "position_size_pct": 30,
            "stop_loss_pct": 15,
            "take_profit_pct": 30,
            "max_drawdown_pct": 40,
            "min_sharpe": 0.6,
            "min_win_rate": 40,
        },
    }

    base_config = risk_configs[risk_tolerance]

    # Override with user-specified values
    if max_drawdown:
        base_config["max_drawdown_pct"] = max_drawdown

    # Timeframe-based adjustments
    timeframe_configs = {
        "intraday": {
            "num_strategies": 500,
            "min_trades_per_week": 5,
            "indicators": ["RSI", "MACD", "Bollinger Bands", "EMA", "Volume"],
            "min_hold_minutes": 15,
            "max_hold_minutes": 240,
        },
        "daily": {
            "num_strategies": 1000,
            "min_trades_per_week": 0.5,
            "indicators": ["RSI", "MACD", "SMA", "EMA", "Bollinger Bands", "ATR", "Stochastic"],
            "min_hold_days": 1,
            "max_hold_days": 30,
        },
        "weekly": {
            "num_strategies": 250,
            "min_trades_per_week": 0.2,
            "indicators": ["SMA", "EMA", "MACD", "ADX", "Trend Strength"],
            "min_hold_days": 5,
            "max_hold_days": 90,
        },
    }

    timeframe_config = timeframe_configs.get(timeframe, timeframe_configs["daily"])
    base_config.update(timeframe_config)

    # Add strategy types
    if strategy_types:
        base_config["strategy_types"] = strategy_types
    else:
        # Default strategy types based on risk
        if risk_tolerance in [RiskLevel.VERY_LOW, RiskLevel.LOW]:
            base_config["strategy_types"] = ["Mean Reversion", "Trend Following"]
        elif risk_tolerance == RiskLevel.MODERATE:
            base_config["strategy_types"] = ["Mean Reversion", "Trend Following", "Momentum"]
        else:
            base_config["strategy_types"] = ["Trend Following", "Momentum", "Breakout", "Volatility"]

    # Add target return if specified
    if target_return:
        base_config["target_annual_return"] = target_return

    # Build complete configuration
    config = {
        "profile": {
            "name": f"{risk_tolerance.value} Risk - {timeframe.capitalize()}",
            "risk_tolerance": risk_tolerance.value,
            "timeframe": timeframe,
        },
        "risk_management": {
            "max_positions": base_config["max_positions"],
            "position_size_pct": base_config["position_size_pct"],
            "stop_loss_pct": base_config["stop_loss_pct"],
            "take_profit_pct": base_config.get("take_profit_pct"),
            "max_drawdown_pct": base_config["max_drawdown_pct"],
        },
        "strategy_generation": {
            "num_strategies": base_config["num_strategies"],
            "indicators_enabled": base_config["indicators"],
            "strategy_types": base_config["strategy_types"],
            "min_trades_per_week": base_config["min_trades_per_week"],
        },
        "filters": {
            "min_sharpe_ratio": base_config["min_sharpe"],
            "max_drawdown_pct": base_config["max_drawdown_pct"],
            "min_win_rate": base_config["min_win_rate"],
            "min_total_trades": 30,
        },
        "backtesting": {
            "initial_capital": 100000,
            "commission_pct": 0.1,
            "slippage_pct": 0.05,
        },
    }

    # Add timeframe-specific settings
    if timeframe == "intraday":
        config["intraday_settings"] = {
            "min_hold_minutes": base_config["min_hold_minutes"],
            "max_hold_minutes": base_config["max_hold_minutes"],
            "trading_hours": "09:30-16:00",
        }
    else:
        config["holding_period"] = {
            "min_hold_days": base_config.get("min_hold_days", 1),
            "max_hold_days": base_config.get("max_hold_days", 30),
        }

    return config


def _config_to_yaml(config: Dict[str, Any]) -> str:
    """Convert configuration dict to YAML string."""
    yaml_str = yaml.dump(config, default_flow_style=False, sort_keys=False, indent=2)

    # Add header comments
    header = (
        "# Stock Backtester Configuration\n"
        f"# Generated configuration for {config['profile']['name']}\n"
        f"# Risk Tolerance: {config['profile']['risk_tolerance']}\n"
        f"# Timeframe: {config['profile']['timeframe']}\n"
        "#\n"
        "# Modify parameters as needed and run:\n"
        "#   python enhanced_stock_analyzer_cli.py SYMBOL START END --config this_file.yaml\n"
        "\n"
    )

    return header + yaml_str


async def validate_config_tool(arguments: Dict[str, Any], project_root: Path) -> Dict[str, Any]:
    """
    Validates configuration files for errors and provides warnings.

    Args:
        arguments: Dict with either 'config' object or 'config_file' path
        project_root: Path to project root directory

    Returns:
        Dict with validation results
    """
    if "config" in arguments:
        config = arguments["config"]
    elif "config_file" in arguments:
        config_path = project_root / arguments["config_file"]
        if not config_path.exists():
            return {
                "is_valid": False,
                "errors": [f"Configuration file not found: {config_path}"],
                "warnings": [],
                "suggestions": []
            }
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
    else:
        raise ValueError("Must provide either 'config' or 'config_file'")

    # Perform validation
    validation = _validate_configuration(config)

    return validation.model_dump()


def _validate_configuration(config: Dict[str, Any]) -> ConfigurationValidation:
    """Validate configuration and provide feedback."""
    errors = []
    warnings = []
    suggestions = []

    # Validate risk management section
    if "risk_management" in config:
        rm = config["risk_management"]

        # Position size validation
        if "position_size_pct" in rm:
            pos_size = rm["position_size_pct"]
            if pos_size <= 0 or pos_size > 100:
                errors.append(f"position_size_pct must be between 0 and 100, got {pos_size}")
            elif pos_size > 50:
                warnings.append(f"position_size_pct of {pos_size}% is very aggressive - consider reducing")
            elif pos_size < 5:
                warnings.append(f"position_size_pct of {pos_size}% may be too conservative for good returns")

        # Stop loss validation
        if "stop_loss_pct" in rm:
            stop = rm["stop_loss_pct"]
            if stop <= 0:
                errors.append(f"stop_loss_pct must be positive, got {stop}")
            elif stop > 20:
                warnings.append(f"stop_loss_pct of {stop}% is quite wide - may incur large losses")
            elif stop < 2:
                warnings.append(f"stop_loss_pct of {stop}% is very tight - may get stopped out frequently")

        # Take profit validation
        if "take_profit_pct" in rm and "stop_loss_pct" in rm:
            tp = rm["take_profit_pct"]
            stop = rm["stop_loss_pct"]
            ratio = tp / stop if stop > 0 else 0
            if ratio < 1.5:
                warnings.append(
                    f"Risk/reward ratio of {ratio:.2f} is low - take_profit should be at least 1.5x stop_loss"
                )
            if ratio > 5:
                suggestions.append(
                    f"Risk/reward ratio of {ratio:.2f} is very high - may reduce win rate significantly"
                )

        # Max drawdown validation
        if "max_drawdown_pct" in rm:
            dd = rm["max_drawdown_pct"]
            if dd <= 0 or dd > 100:
                errors.append(f"max_drawdown_pct must be between 0 and 100, got {dd}")
            elif dd < 10:
                warnings.append(f"max_drawdown_pct of {dd}% is very strict - may filter out good strategies")
            elif dd > 40:
                warnings.append(f"max_drawdown_pct of {dd}% is high - significant losses possible")

    # Validate strategy generation section
    if "strategy_generation" in config:
        sg = config["strategy_generation"]

        # Number of strategies
        if "num_strategies" in sg:
            num = sg["num_strategies"]
            if num < 50:
                warnings.append(f"num_strategies of {num} is low - may not find optimal strategies")
            elif num > 5000:
                warnings.append(f"num_strategies of {num} is very high - will take a long time to backtest")
            elif num > 1000:
                suggestions.append("Consider using parallel processing to speed up backtesting")

        # Indicators
        if "indicators_enabled" in sg:
            indicators = sg["indicators_enabled"]
            if len(indicators) < 3:
                warnings.append("Less than 3 indicators enabled - limits strategy diversity")
            elif len(indicators) > 15:
                suggestions.append("Many indicators enabled - may increase computation time")

        # Min trades per week
        if "min_trades_per_week" in sg:
            trades = sg["min_trades_per_week"]
            if trades < 0.1:
                warnings.append(f"min_trades_per_week of {trades} is very low - strategies will be inactive")
            elif trades > 10:
                warnings.append(f"min_trades_per_week of {trades} is high - may lead to overtrading")

    # Validate filters section
    if "filters" in config:
        filters = config["filters"]

        # Sharpe ratio
        if "min_sharpe_ratio" in filters:
            sharpe = filters["min_sharpe_ratio"]
            if sharpe > 2.0:
                warnings.append(f"min_sharpe_ratio of {sharpe} is very high - may filter out all strategies")
            elif sharpe < 0.5:
                suggestions.append(f"min_sharpe_ratio of {sharpe} is low - consider increasing to 0.8+")

        # Win rate
        if "min_win_rate" in filters:
            wr = filters["min_win_rate"]
            if wr > 70:
                warnings.append(f"min_win_rate of {wr}% is very high - few strategies achieve this")
            elif wr < 35:
                suggestions.append(f"min_win_rate of {wr}% is low - strategies will lose often")

        # Min total trades
        if "min_total_trades" in filters:
            trades = filters["min_total_trades"]
            if trades < 20:
                warnings.append(f"min_total_trades of {trades} is low - sample size too small for confidence")
            elif trades > 200:
                suggestions.append("High min_total_trades may filter out longer-term strategies")

    # Validate backtesting section
    if "backtesting" in config:
        bt = config["backtesting"]

        # Initial capital
        if "initial_capital" in bt:
            capital = bt["initial_capital"]
            if capital < 10000:
                warnings.append(f"initial_capital of ${capital} is low - may not reflect realistic position sizing")

        # Commission
        if "commission_pct" in bt:
            comm = bt["commission_pct"]
            if comm > 0.5:
                warnings.append(f"commission_pct of {comm}% is high - will significantly impact returns")
            elif comm == 0:
                suggestions.append("commission_pct is 0 - consider adding realistic transaction costs")

    # General suggestions
    if not errors and not warnings:
        suggestions.append("Configuration looks good - no errors or warnings found")
        suggestions.append("Consider running a small backtest first to validate performance")

    is_valid = len(errors) == 0

    return ConfigurationValidation(
        is_valid=is_valid,
        errors=errors,
        warnings=warnings,
        suggestions=suggestions
    )


async def optimize_parameters_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Suggests parameter tuning ranges and optimization strategies.

    Args:
        arguments: Dict with strategy_config, optional current_metrics, optimization_goal

    Returns:
        Dict with parameter optimization suggestions
    """
    strategy_config = arguments["strategy_config"]
    current_metrics = arguments.get("current_metrics", {})
    optimization_goal = arguments.get("optimization_goal", "sharpe")

    # Generate optimization suggestions
    suggestions = _generate_optimization_suggestions(
        strategy_config, current_metrics, optimization_goal
    )

    return {
        "optimization_goal": optimization_goal,
        "suggestions": [s.model_dump() for s in suggestions],
        "methodology": _get_optimization_methodology(optimization_goal),
        "warnings": [
            "Optimization on historical data can lead to overfitting",
            "Always validate optimized parameters on out-of-sample data",
            "Use walk-forward analysis for more robust results",
            "Consider parameter stability - small changes shouldn't drastically affect performance"
        ]
    }


def _generate_optimization_suggestions(
    config: Dict[str, Any],
    metrics: Dict[str, Any],
    goal: str
) -> List[OptimizationSuggestion]:
    """Generate parameter optimization suggestions."""
    suggestions = []

    indicators = config.get("indicators", [])
    parameters = config.get("parameters", {})

    # RSI parameter optimization
    if "RSI" in " ".join(indicators).upper():
        rsi_period = parameters.get("rsi_period", 14)
        suggestions.append(OptimizationSuggestion(
            parameter="rsi_period",
            current_value=rsi_period,
            suggested_range="10-20 (try: 10, 12, 14, 16, 18, 20)",
            reasoning=(
                "RSI period affects sensitivity. Lower values (10-12) are more sensitive and generate "
                "more signals. Higher values (18-20) are smoother with fewer false signals."
            ),
            expected_impact=(
                "Lower periods → More trades, potentially lower win rate\n"
                "Higher periods → Fewer trades, potentially higher win rate"
            )
        ))

        oversold = parameters.get("oversold", 30)
        overbought = parameters.get("overbought", 70)
        suggestions.append(OptimizationSuggestion(
            parameter="rsi_thresholds",
            current_value=f"oversold={oversold}, overbought={overbought}",
            suggested_range="oversold: 20-35, overbought: 65-80",
            reasoning=(
                "Tighter thresholds (25/75) are more selective, looser (35/65) trigger more often. "
                "Optimal values depend on asset volatility."
            ),
            expected_impact=(
                "Tighter thresholds → Fewer trades, stronger signals\n"
                "Looser thresholds → More trades, weaker signals"
            )
        ))

    # MACD parameter optimization
    if "MACD" in " ".join(indicators).upper():
        fast = parameters.get("macd_fast", 12)
        slow = parameters.get("macd_slow", 26)
        signal = parameters.get("macd_signal", 9)

        suggestions.append(OptimizationSuggestion(
            parameter="macd_periods",
            current_value=f"fast={fast}, slow={slow}, signal={signal}",
            suggested_range="fast: 8-16, slow: 20-30, signal: 7-12",
            reasoning=(
                "Faster settings (8,17,9) are more responsive but noisier. Slower settings (13,26,9) "
                "are smoother but lag more. The 12,26,9 default is a good starting point."
            ),
            expected_impact=(
                "Faster → More signals, earlier entries/exits, more whipsaws\n"
                "Slower → Fewer signals, later entries/exits, miss some moves"
            )
        ))

    # Moving Average parameters
    ma_indicators = [i for i in indicators if "MA" in i.upper() or "MOVING" in i.upper()]
    if ma_indicators:
        fast_ma = parameters.get("fast_period", 50)
        slow_ma = parameters.get("slow_period", 200)

        suggestions.append(OptimizationSuggestion(
            parameter="moving_average_periods",
            current_value=f"fast={fast_ma}, slow={slow_ma}",
            suggested_range="fast: 20-100, slow: 100-250",
            reasoning=(
                "MA periods determine trend timeframe. Shorter periods (20/50) catch trends faster but "
                "with more false signals. Longer periods (100/200) are more reliable but lag significantly."
            ),
            expected_impact=(
                "Shorter periods → Faster reaction, more trades, more whipsaws\n"
                "Longer periods → Slower reaction, fewer trades, miss short-term moves"
            )
        ))

    # Bollinger Bands parameters
    if "BOLLINGER" in " ".join(indicators).upper() or "BB" in " ".join(indicators).upper():
        bb_period = parameters.get("bb_period", 20)
        bb_std = parameters.get("bb_std_dev", 2.0)

        suggestions.append(OptimizationSuggestion(
            parameter="bollinger_settings",
            current_value=f"period={bb_period}, std_dev={bb_std}",
            suggested_range="period: 15-30, std_dev: 1.5-2.5",
            reasoning=(
                "Period affects smoothness, std_dev affects band width. Higher std_dev (2.5) creates "
                "wider bands with fewer touches. Lower std_dev (1.5) creates tighter bands with more touches."
            ),
            expected_impact=(
                "Wider bands (higher std) → Fewer trades, stronger signals\n"
                "Tighter bands (lower std) → More trades, more false signals"
            )
        ))

    # Stop loss / Take profit optimization
    if "stop_loss_pct" in parameters or "take_profit_pct" in parameters:
        stop = parameters.get("stop_loss_pct", 5)
        take_profit = parameters.get("take_profit_pct", 10)

        suggestions.append(OptimizationSuggestion(
            parameter="stop_loss_take_profit",
            current_value=f"stop={stop}%, take_profit={take_profit}%",
            suggested_range="stop: 3-15%, take_profit: 6-30%, maintain 2:1 ratio",
            reasoning=(
                "Risk/reward ratio affects win rate and profit factor. Wider stops allow more breathing room "
                "but larger losses. Tighter stops prevent big losses but increase win rate needed."
            ),
            expected_impact=(
                "Tighter stops → Lower win rate, smaller losses\n"
                "Wider stops → Higher win rate, larger losses\n"
                "Optimize for: profit_factor = (win_rate × avg_win) / (loss_rate × avg_loss)"
            )
        ))

    # Goal-specific suggestions
    if goal == "sharpe":
        suggestions.append(OptimizationSuggestion(
            parameter="general_strategy",
            current_value="Current configuration",
            suggested_range="N/A",
            reasoning=(
                "To optimize Sharpe ratio: (1) Reduce position size to lower volatility, "
                "(2) Tighten filters to be more selective, (3) Focus on consistency over big wins, "
                "(4) Use trailing stops to lock in profits"
            ),
            expected_impact="Higher Sharpe through better risk-adjusted returns"
        ))

    elif goal == "return":
        suggestions.append(OptimizationSuggestion(
            parameter="general_strategy",
            current_value="Current configuration",
            suggested_range="N/A",
            reasoning=(
                "To optimize returns: (1) Increase position size, (2) Let winners run longer (wider take profits), "
                "(3) Add trend-following components, (4) Trade more frequently, (5) Use leverage cautiously"
            ),
            expected_impact="Higher returns but likely higher volatility and drawdown"
        ))

    elif goal == "drawdown":
        suggestions.append(OptimizationSuggestion(
            parameter="general_strategy",
            current_value="Current configuration",
            suggested_range="N/A",
            reasoning=(
                "To reduce drawdown: (1) Tighten stop losses, (2) Reduce position sizes, "
                "(3) Add portfolio-level stop (e.g., exit all positions if down 15%), "
                "(4) Diversify across uncorrelated strategies, (5) Add market regime filters"
            ),
            expected_impact="Lower drawdowns but may reduce overall returns"
        ))

    elif goal == "consistency":
        suggestions.append(OptimizationSuggestion(
            parameter="general_strategy",
            current_value="Current configuration",
            suggested_range="N/A",
            reasoning=(
                "To improve consistency: (1) Increase win rate by being more selective, "
                "(2) Reduce position sizes for steadier equity curve, (3) Use mean reversion strategies, "
                "(4) Avoid momentum strategies that have boom/bust cycles, (5) Trade multiple uncorrelated assets"
            ),
            expected_impact="More consistent returns month-to-month"
        ))

    elif goal == "trade_frequency":
        suggestions.append(OptimizationSuggestion(
            parameter="general_strategy",
            current_value="Current configuration",
            suggested_range="N/A",
            reasoning=(
                "To adjust trade frequency: (1) Looser entry conditions → more trades, "
                "(2) Shorter holding periods → faster turnover, (3) Add more indicators → more opportunities, "
                "(4) Lower timeframes → more signals, (5) Trade more symbols"
            ),
            expected_impact="More frequent trading may increase costs and complexity"
        ))

    return suggestions


def _get_optimization_methodology(goal: str) -> str:
    """Get methodology description for optimization goal."""
    methodologies = {
        "sharpe": (
            "Sharpe Ratio Optimization: Use grid search over parameter ranges, calculating Sharpe "
            "for each combination. Select parameters with highest risk-adjusted returns. "
            "Validate on out-of-sample data to avoid overfitting."
        ),
        "return": (
            "Return Optimization: Maximize total return while monitoring drawdown and Sharpe ratio "
            "to ensure returns aren't achieved through excessive risk. Use walk-forward testing to "
            "validate parameters don't overfit to specific market regimes."
        ),
        "drawdown": (
            "Drawdown Minimization: Optimize for lowest maximum drawdown while maintaining acceptable "
            "returns. Focus on downside protection through stops, position sizing, and regime filtering. "
            "Test across multiple market cycles including bear markets."
        ),
        "consistency": (
            "Consistency Optimization: Maximize win rate and minimize return volatility. Focus on "
            "strategies with steady monthly returns rather than boom/bust patterns. Optimize for high "
            "profit factor and low standard deviation of returns."
        ),
        "trade_frequency": (
            "Trade Frequency Optimization: Balance between sufficient opportunities and overtrading. "
            "Optimize entry conditions to achieve target frequency while maintaining quality signals. "
            "Consider transaction costs which increase with frequency."
        ),
    }

    return methodologies.get(goal, "General optimization: Test parameter ranges systematically and validate on out-of-sample data.")


async def assess_risks_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Provides plain English risk assessment for strategies.

    Args:
        arguments: Dict with strategy_config, optional metrics and market_conditions

    Returns:
        Dict with risk assessment
    """
    strategy_config = arguments["strategy_config"]
    metrics = arguments.get("metrics", {})
    market_conditions = arguments.get("market_conditions", {})

    # Assess risks
    assessment = _assess_strategy_risks(strategy_config, metrics, market_conditions)

    return assessment.model_dump()


def _assess_strategy_risks(
    config: Dict[str, Any],
    metrics: Dict[str, Any],
    market_conditions: Dict[str, Any]
) -> RiskAssessment:
    """Assess risks for a strategy configuration."""

    risk_factors = []
    mitigation_strategies = []

    # Analyze strategy type risks
    strategy_type = config.get("type", "").lower()
    indicators = config.get("indicators", [])

    # Trend following risks
    if "trend" in strategy_type or any("macd" in i.lower() or "ma" in i.lower() for i in indicators):
        risk_factors.append(
            "Whipsaw Risk: Trend following strategies suffer in choppy, sideways markets with "
            "frequent false breakouts and reversals"
        )
        risk_factors.append(
            "Late Entry/Exit Risk: Trend indicators lag, so you enter after trend starts and "
            "exit after it ends, giving back profits"
        )
        mitigation_strategies.append("Add trend strength filters (ADX) to avoid trading in weak trends")
        mitigation_strategies.append("Use trailing stops to lock in profits during trend runs")

    # Mean reversion risks
    if "mean" in strategy_type or "reversion" in strategy_type or any("rsi" in i.lower() for i in indicators):
        risk_factors.append(
            "Trend Risk: Mean reversion strategies can repeatedly buy falling stocks in strong downtrends, "
            "leading to large losses ('catching a falling knife')"
        )
        risk_factors.append(
            "Magnitude Risk: RSI tells you something is oversold, but not HOW FAR it will bounce"
        )
        mitigation_strategies.append("Add trend filters - only take mean reversion trades in direction of larger trend")
        mitigation_strategies.append("Use strict stop losses to limit damage when reversion doesn't happen")

    # Momentum risks
    if "momentum" in strategy_type:
        risk_factors.append(
            "Reversal Risk: Momentum can reverse violently when 'everyone is on the same side of the boat'"
        )
        risk_factors.append(
            "Regime Risk: Momentum works great in bull markets but can be devastating in bear markets"
        )
        mitigation_strategies.append("Monitor market regime and reduce/eliminate momentum exposure in bear markets")
        mitigation_strategies.append("Use momentum with longer timeframes to avoid short-term reversals")

    # Parameter-based risks
    parameters = config.get("parameters", {})

    # Position sizing risk
    position_size = parameters.get("position_size_pct", 20)
    if position_size > 30:
        risk_factors.append(
            f"Concentration Risk: {position_size}% position size is large - a single bad trade "
            "can cause significant portfolio damage"
        )
        mitigation_strategies.append(f"Reduce position size to 15-20% for better risk management")

    # Stop loss risk
    stop_loss = parameters.get("stop_loss_pct")
    if stop_loss and stop_loss > 15:
        risk_factors.append(
            f"Large Loss Risk: {stop_loss}% stop loss is wide - allows large losses per trade"
        )
        mitigation_strategies.append("Tighten stop loss to 5-10% to limit per-trade risk")
    elif stop_loss and stop_loss < 3:
        risk_factors.append(
            f"Whipsaw Risk: {stop_loss}% stop loss is tight - may get stopped out frequently by noise"
        )
        mitigation_strategies.append("Widen stop loss to 4-6% to allow for normal volatility")

    # Metrics-based risks (if provided)
    if metrics:
        max_dd = metrics.get("max_drawdown", 0)
        if abs(max_dd) > 30:
            risk_factors.append(
                f"High Drawdown: Strategy has experienced {abs(max_dd):.1f}% drawdown - "
                "psychologically difficult to trade through such losses"
            )
            mitigation_strategies.append("Add portfolio-level stop loss to exit when drawdown reaches 20%")

        win_rate = metrics.get("win_rate", 50)
        if win_rate < 40:
            risk_factors.append(
                f"Low Win Rate: {win_rate:.1f}% win rate means more losing trades than winners - "
                "requires discipline to stick with strategy during losing streaks"
            )
            mitigation_strategies.append("Ensure profit factor > 1.5 to compensate for low win rate")

        total_trades = metrics.get("total_trades", 0)
        if total_trades < 30:
            risk_factors.append(
                f"Sample Size Risk: Only {total_trades} trades - may not be statistically significant"
            )
            mitigation_strategies.append("Run longer backtest or trade more symbols to increase sample size")

    # Market conditions risks
    if market_conditions:
        volatility = market_conditions.get("volatility_level", "").lower()
        if "high" in volatility or "extreme" in volatility:
            risk_factors.append(
                "High Volatility Environment: Current market volatility is elevated - strategies may behave "
                "differently than in normal conditions"
            )
            mitigation_strategies.append("Reduce position sizes by 30-50% during high volatility periods")

    # Calculate overall risk level
    overall_risk = _calculate_overall_risk(position_size, stop_loss, metrics)

    # Position sizing recommendation
    if overall_risk == RiskLevel.VERY_HIGH:
        position_sizing = "Use 5-10% position sizes with this high-risk strategy"
        max_allocation = 10.0
    elif overall_risk == RiskLevel.HIGH:
        position_sizing = "Use 10-15% position sizes and limit total allocation"
        max_allocation = 20.0
    elif overall_risk == RiskLevel.MODERATE:
        position_sizing = "Use 15-20% position sizes with standard risk management"
        max_allocation = 30.0
    elif overall_risk == RiskLevel.LOW:
        position_sizing = "Use 20-25% position sizes - strategy appears well-controlled"
        max_allocation = 40.0
    else:
        position_sizing = "Use 25-30% position sizes - strategy shows low risk profile"
        max_allocation = 50.0

    # Stop loss recommendation
    if not stop_loss:
        stop_loss_rec = 7.0
        mitigation_strategies.append("Add stop loss around 7% to limit downside risk")
    else:
        stop_loss_rec = stop_loss

    return RiskAssessment(
        overall_risk=overall_risk,
        risk_factors=risk_factors,
        mitigation_strategies=mitigation_strategies,
        position_sizing_recommendation=position_sizing,
        max_portfolio_allocation=max_allocation,
        stop_loss_recommendation=stop_loss_rec
    )


def _calculate_overall_risk(
    position_size: float,
    stop_loss: Optional[float],
    metrics: Dict[str, Any]
) -> RiskLevel:
    """Calculate overall risk level."""
    risk_score = 0

    # Position size contribution
    if position_size > 35:
        risk_score += 3
    elif position_size > 25:
        risk_score += 2
    elif position_size > 15:
        risk_score += 1

    # Stop loss contribution
    if stop_loss:
        if stop_loss > 15:
            risk_score += 3
        elif stop_loss > 10:
            risk_score += 2
        elif stop_loss > 5:
            risk_score += 1
        elif stop_loss < 3:
            risk_score += 2  # Too tight is also risky
    else:
        risk_score += 3  # No stop loss is high risk

    # Metrics contribution
    if metrics:
        max_dd = abs(metrics.get("max_drawdown", 0))
        if max_dd > 40:
            risk_score += 3
        elif max_dd > 30:
            risk_score += 2
        elif max_dd > 20:
            risk_score += 1

        sharpe = metrics.get("sharpe_ratio", 1.0)
        if sharpe and sharpe < 0.5:
            risk_score += 2
        elif sharpe and sharpe < 1.0:
            risk_score += 1

    # Map score to risk level
    if risk_score >= 8:
        return RiskLevel.VERY_HIGH
    elif risk_score >= 6:
        return RiskLevel.HIGH
    elif risk_score >= 4:
        return RiskLevel.MODERATE
    elif risk_score >= 2:
        return RiskLevel.LOW
    else:
        return RiskLevel.VERY_LOW
