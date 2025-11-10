"""Market analysis tools for regime classification and recommendations."""

import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from types.schemas import (
    MarketAnalysis,
    MarketConditions,
    MarketRegime,
    StrategyType,
)


async def analyze_market_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyzes market conditions and classifies regime.

    Args:
        arguments: Dict with 'symbol', optional 'timeframe' and 'lookback_days'

    Returns:
        Dict with comprehensive market analysis
    """
    symbol = arguments["symbol"]
    timeframe = arguments.get("timeframe", "daily")
    lookback_days = arguments.get("lookback_days", 252)

    # Fetch market data (simulated for now - would integrate with yfinance)
    market_data = _fetch_market_data(symbol, lookback_days)

    # Calculate technical indicators
    indicators = _calculate_market_indicators(market_data)

    # Classify market regime
    conditions = _classify_market_regime(indicators)

    # Generate analysis
    analysis = _generate_market_analysis(
        symbol=symbol,
        timeframe=timeframe,
        conditions=conditions,
        indicators=indicators
    )

    return analysis.model_dump()


async def assess_market_regime_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Quick market regime assessment.

    Args:
        arguments: Dict with 'symbol' and optional 'timeframe'

    Returns:
        Dict with regime classification and brief explanation
    """
    symbol = arguments["symbol"]
    timeframe = arguments.get("timeframe", "daily")

    # Fetch recent data
    market_data = _fetch_market_data(symbol, lookback_days=100)

    # Calculate key indicators
    indicators = _calculate_market_indicators(market_data)

    # Classify regime
    conditions = _classify_market_regime(indicators)

    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "regime": conditions.regime.value,
        "trend_strength": conditions.trend_strength,
        "volatility": conditions.volatility_level,
        "explanation": _explain_regime(conditions, indicators),
        "trading_recommendation": _get_regime_trading_recommendation(conditions.regime)
    }


def _fetch_market_data(symbol: str, lookback_days: int) -> Dict[str, List[float]]:
    """
    Fetch market data (simulated - would integrate with yfinance in production).

    In production, this would use:
    import yfinance as yf
    data = yf.download(symbol, period=f"{lookback_days}d")
    """
    # Simulated data structure
    # In production, replace with actual yfinance fetching
    return {
        "close": [100.0] * lookback_days,  # Placeholder
        "high": [102.0] * lookback_days,
        "low": [98.0] * lookback_days,
        "volume": [1000000.0] * lookback_days,
        "dates": [datetime.now() - timedelta(days=i) for i in range(lookback_days)]
    }


def _calculate_market_indicators(data: Dict[str, List[float]]) -> Dict[str, Any]:
    """Calculate technical indicators for market analysis."""
    close = data["close"]
    high = data["high"]
    low = data["low"]
    volume = data["volume"]

    # Calculate SMAs
    sma_20 = _calculate_sma(close, 20)
    sma_50 = _calculate_sma(close, 50)
    sma_200 = _calculate_sma(close, 200)

    # Calculate EMAs
    ema_12 = _calculate_ema(close, 12)
    ema_26 = _calculate_ema(close, 26)

    # MACD
    macd_line = [ema_12[i] - ema_26[i] if i < len(ema_12) and i < len(ema_26) else 0 for i in range(len(close))]
    macd_signal = _calculate_ema(macd_line, 9)

    # RSI
    rsi = _calculate_rsi(close, 14)

    # ATR (Average True Range) for volatility
    atr = _calculate_atr(high, low, close, 14)

    # ADX (Average Directional Index) for trend strength
    adx = _calculate_adx(high, low, close, 14)

    # Bollinger Bands
    bb_upper, bb_middle, bb_lower, bb_width = _calculate_bollinger_bands(close, 20, 2.0)

    # Volume analysis
    avg_volume = sum(volume[-20:]) / 20 if len(volume) >= 20 else sum(volume) / len(volume)
    volume_ratio = volume[-1] / avg_volume if avg_volume > 0 else 1.0

    # Price position relative to MAs
    current_price = close[-1]
    pct_above_sma20 = ((current_price - sma_20[-1]) / sma_20[-1] * 100) if sma_20 else 0
    pct_above_sma50 = ((current_price - sma_50[-1]) / sma_50[-1] * 100) if sma_50 else 0
    pct_above_sma200 = ((current_price - sma_200[-1]) / sma_200[-1] * 100) if sma_200 else 0

    # Rate of Change (ROC)
    roc_20 = ((close[-1] - close[-20]) / close[-20] * 100) if len(close) >= 20 else 0

    return {
        "current_price": current_price,
        "sma_20": sma_20[-1] if sma_20 else 0,
        "sma_50": sma_50[-1] if sma_50 else 0,
        "sma_200": sma_200[-1] if sma_200 else 0,
        "ema_12": ema_12[-1] if ema_12 else 0,
        "ema_26": ema_26[-1] if ema_26 else 0,
        "macd": macd_line[-1] if macd_line else 0,
        "macd_signal": macd_signal[-1] if macd_signal else 0,
        "macd_histogram": macd_line[-1] - macd_signal[-1] if (macd_line and macd_signal) else 0,
        "rsi": rsi[-1] if rsi else 50,
        "atr": atr[-1] if atr else 0,
        "adx": adx[-1] if adx else 0,
        "bb_upper": bb_upper[-1] if bb_upper else 0,
        "bb_middle": bb_middle[-1] if bb_middle else 0,
        "bb_lower": bb_lower[-1] if bb_lower else 0,
        "bb_width": bb_width[-1] if bb_width else 0,
        "volume_ratio": volume_ratio,
        "pct_above_sma20": pct_above_sma20,
        "pct_above_sma50": pct_above_sma50,
        "pct_above_sma200": pct_above_sma200,
        "roc_20": roc_20,
    }


def _classify_market_regime(indicators: Dict[str, Any]) -> MarketConditions:
    """Classify market regime based on indicators."""

    # Extract key indicators
    price = indicators["current_price"]
    sma_20 = indicators["sma_20"]
    sma_50 = indicators["sma_50"]
    sma_200 = indicators["sma_200"]
    adx = indicators["adx"]
    rsi = indicators["rsi"]
    roc_20 = indicators["roc_20"]
    atr = indicators["atr"]
    bb_width = indicators["bb_width"]
    pct_above_200 = indicators["pct_above_sma200"]

    # Determine trend direction
    trend_up = price > sma_50 and sma_50 > sma_200
    trend_down = price < sma_50 and sma_50 < sma_200

    # Determine trend strength (0-100)
    trend_strength = min(100, max(0, adx)) if adx else 0

    # Classify regime
    if trend_up and adx > 30 and roc_20 > 10:
        regime = MarketRegime.STRONG_UPTREND
        trend_strength = min(100, adx + abs(roc_20) / 2)
    elif trend_up and adx > 20:
        regime = MarketRegime.UPTREND
    elif trend_up and adx < 20:
        regime = MarketRegime.WEAK_UPTREND
    elif trend_down and adx > 30 and roc_20 < -10:
        regime = MarketRegime.STRONG_DOWNTREND
        trend_strength = min(100, adx + abs(roc_20) / 2)
    elif trend_down and adx > 20:
        regime = MarketRegime.DOWNTREND
    elif trend_down and adx < 20:
        regime = MarketRegime.WEAK_DOWNTREND
    elif adx < 15:
        regime = MarketRegime.CHOPPY
        trend_strength = 10
    else:
        regime = MarketRegime.RANGE_BOUND
        trend_strength = 20

    # Check for volatility
    if bb_width > 0.15 or atr / price > 0.03:
        if regime in [MarketRegime.RANGE_BOUND, MarketRegime.CHOPPY]:
            regime = MarketRegime.VOLATILE
        trend_strength = min(100, trend_strength * 1.2)

    # Determine volatility level
    if atr / price > 0.04 or bb_width > 0.20:
        volatility_level = "Extreme"
    elif atr / price > 0.03 or bb_width > 0.15:
        volatility_level = "High"
    elif atr / price > 0.02 or bb_width > 0.10:
        volatility_level = "Normal"
    else:
        volatility_level = "Low"

    # Calculate support/resistance levels
    support_levels = _calculate_support_levels(indicators)
    resistance_levels = _calculate_resistance_levels(indicators)

    return MarketConditions(
        regime=regime,
        trend_strength=round(trend_strength, 1),
        volatility_level=volatility_level,
        support_levels=support_levels,
        resistance_levels=resistance_levels
    )


def _calculate_support_levels(indicators: Dict[str, Any]) -> List[float]:
    """Calculate key support levels."""
    levels = []

    # Recent lows as support
    price = indicators["current_price"]
    sma_20 = indicators["sma_20"]
    sma_50 = indicators["sma_50"]
    sma_200 = indicators["sma_200"]
    bb_lower = indicators["bb_lower"]

    # Add moving averages as support if price is above them
    if price > sma_20 and sma_20 > 0:
        levels.append(round(sma_20, 2))
    if price > sma_50 and sma_50 > 0 and abs(sma_50 - sma_20) > price * 0.01:
        levels.append(round(sma_50, 2))
    if price > sma_200 and sma_200 > 0 and abs(sma_200 - sma_50) > price * 0.02:
        levels.append(round(sma_200, 2))

    # Bollinger lower band
    if bb_lower > 0 and bb_lower < price:
        levels.append(round(bb_lower, 2))

    # Psychological levels (round numbers)
    psychological_support = (price // 10) * 10
    if psychological_support not in levels and psychological_support < price:
        levels.append(psychological_support)

    return sorted(list(set(levels)), reverse=True)[:3]  # Top 3 closest support levels


def _calculate_resistance_levels(indicators: Dict[str, Any]) -> List[float]:
    """Calculate key resistance levels."""
    levels = []

    price = indicators["current_price"]
    sma_20 = indicators["sma_20"]
    sma_50 = indicators["sma_50"]
    sma_200 = indicators["sma_200"]
    bb_upper = indicators["bb_upper"]

    # Add moving averages as resistance if price is below them
    if price < sma_20 and sma_20 > 0:
        levels.append(round(sma_20, 2))
    if price < sma_50 and sma_50 > 0 and abs(sma_50 - sma_20) > price * 0.01:
        levels.append(round(sma_50, 2))
    if price < sma_200 and sma_200 > 0 and abs(sma_200 - sma_50) > price * 0.02:
        levels.append(round(sma_200, 2))

    # Bollinger upper band
    if bb_upper > price:
        levels.append(round(bb_upper, 2))

    # Psychological levels (round numbers)
    psychological_resistance = ((price // 10) + 1) * 10
    if psychological_resistance not in levels and psychological_resistance > price:
        levels.append(psychological_resistance)

    return sorted(list(set(levels)))[:3]  # Top 3 closest resistance levels


def _generate_market_analysis(
    symbol: str,
    timeframe: str,
    conditions: MarketConditions,
    indicators: Dict[str, Any]
) -> MarketAnalysis:
    """Generate comprehensive market analysis."""

    # Explain regime classification
    regime_explanation = _explain_regime(conditions, indicators)

    # Generate strategy recommendations
    strategy_recommendations = _generate_strategy_recommendations(conditions, indicators)

    # Risk assessment
    risk_assessment = _assess_market_risk(conditions, indicators)

    # Position sizing recommendation
    position_sizing = _recommend_position_sizing(conditions, indicators)

    return MarketAnalysis(
        symbol=symbol,
        timeframe=timeframe,
        analysis_date=datetime.now(),
        conditions=conditions,
        indicators={
            "RSI": f"{indicators['rsi']:.1f}",
            "MACD": f"{indicators['macd']:.2f}",
            "MACD Signal": f"{indicators['macd_signal']:.2f}",
            "MACD Histogram": f"{indicators['macd_histogram']:.2f}",
            "ADX": f"{indicators['adx']:.1f}",
            "ATR": f"{indicators['atr']:.2f}",
            "Bollinger Width": f"{indicators['bb_width']:.3f}",
            "20-Day ROC": f"{indicators['roc_20']:.1f}%",
            "Price vs 50 SMA": f"{indicators['pct_above_sma50']:+.1f}%",
            "Price vs 200 SMA": f"{indicators['pct_above_sma200']:+.1f}%",
        },
        regime_explanation=regime_explanation,
        strategy_recommendations=strategy_recommendations,
        risk_assessment=risk_assessment,
        position_sizing=position_sizing
    )


def _explain_regime(conditions: MarketConditions, indicators: Dict[str, Any]) -> str:
    """Explain why this regime was identified."""

    regime = conditions.regime
    adx = indicators["adx"]
    rsi = indicators["rsi"]
    roc = indicators["roc_20"]
    pct_above_50 = indicators["pct_above_sma50"]
    pct_above_200 = indicators["pct_above_sma200"]

    if regime == MarketRegime.STRONG_UPTREND:
        return (
            f"STRONG UPTREND identified because: Price is {pct_above_200:.1f}% above 200-day MA, "
            f"ADX is {adx:.1f} (>30 indicates strong trend), 20-day ROC is {roc:.1f}% (strong positive momentum), "
            f"and RSI at {rsi:.1f} shows bullish momentum. All trend indicators aligned bullish."
        )

    elif regime == MarketRegime.UPTREND:
        return (
            f"UPTREND identified because: Price trading above both 50-day MA ({pct_above_50:+.1f}%) and "
            f"200-day MA ({pct_above_200:+.1f}%), ADX at {adx:.1f} shows healthy trend strength, "
            f"and momentum indicators are positive. Established uptrend in progress."
        )

    elif regime == MarketRegime.WEAK_UPTREND:
        return (
            f"WEAK UPTREND identified because: While price is above key moving averages ({pct_above_200:+.1f}% above 200 MA), "
            f"ADX is only {adx:.1f} (<20 indicates weak trend), suggesting uptrend lacks conviction. "
            f"Could consolidate or reverse - watch for trend confirmation or breakdown."
        )

    elif regime == MarketRegime.STRONG_DOWNTREND:
        return (
            f"STRONG DOWNTREND identified because: Price is {pct_above_200:.1f}% below 200-day MA, "
            f"ADX is {adx:.1f} (>30 indicates strong trend), 20-day ROC is {roc:.1f}% (strong negative momentum), "
            f"and RSI at {rsi:.1f} shows sustained selling pressure. Clear downtrend in force."
        )

    elif regime == MarketRegime.DOWNTREND:
        return (
            f"DOWNTREND identified because: Price trading below both 50-day MA ({pct_above_50:.1f}%) and "
            f"200-day MA ({pct_above_200:.1f}%), ADX at {adx:.1f} shows trend strength, "
            f"and momentum is negative. Downtrend established and likely to continue."
        )

    elif regime == MarketRegime.WEAK_DOWNTREND:
        return (
            f"WEAK DOWNTREND identified because: Price below key moving averages but ADX only {adx:.1f} (<20), "
            f"indicating weak trend conviction. Downtrend lacks momentum and could reverse or consolidate. "
            f"Watch for either breakdown continuation or trend reversal."
        )

    elif regime == MarketRegime.CHOPPY:
        return (
            f"CHOPPY market identified because: ADX is very low at {adx:.1f} (<15), indicating no clear trend. "
            f"Price oscillating around moving averages without direction. High whipsaw risk - "
            f"trend following strategies will struggle here. Wait for trend emergence or use mean reversion."
        )

    elif regime == MarketRegime.RANGE_BOUND:
        return (
            f"RANGE-BOUND market identified because: ADX at {adx:.1f} shows weak trend, price trading between "
            f"support/resistance levels. RSI at {rsi:.1f} and MACD show no strong directional bias. "
            f"Market is consolidating - good for range trading strategies, poor for trend following."
        )

    elif regime == MarketRegime.VOLATILE:
        return (
            f"VOLATILE market identified because: Bollinger Band width at {indicators['bb_width']:.3f} and "
            f"ATR/price ratio of {(indicators['atr']/indicators['current_price']):.3f} indicate extreme volatility. "
            f"Large price swings expected - increase risk management, widen stops, reduce position size."
        )

    else:
        return f"Market regime classified as {regime.value} based on technical analysis of price action and indicators."


def _generate_strategy_recommendations(conditions: MarketConditions, indicators: Dict[str, Any]) -> List[str]:
    """Generate strategy recommendations based on regime."""

    regime = conditions.regime
    recommendations = []

    if regime in [MarketRegime.STRONG_UPTREND, MarketRegime.UPTREND]:
        recommendations.append(
            "⭐ TREND FOLLOWING: Perfect conditions for trend following strategies. "
            "Use MACD crossovers, moving average crossovers, or pullback entries to trend."
        )
        recommendations.append(
            "✓ MOMENTUM: Strong upward momentum favors momentum strategies. "
            "Look for stocks with high ROC and ride the wave."
        )
        recommendations.append(
            "✓ PULLBACK BUYING: Enter on dips to 20-day or 50-day MA in this uptrend. "
            "Pullbacks offer good risk/reward entry points."
        )
        recommendations.append(
            "✗ AVOID MEAN REVERSION: Don't fight the trend by shorting 'overbought' conditions. "
            "The trend can stay 'overbought' for extended periods."
        )

    elif regime in [MarketRegime.STRONG_DOWNTREND, MarketRegime.DOWNTREND]:
        recommendations.append(
            "⚠️ DEFENSIVE MODE: Strong downtrend - focus on capital preservation. "
            "Consider reducing exposure or moving to cash."
        )
        recommendations.append(
            "⭐ SHORT SELLING / INVERSE: If experienced, consider short positions or inverse ETFs. "
            "Trend following can work on the short side."
        )
        recommendations.append(
            "✓ RALLY FADING: Use bounces to 20-day or 50-day MA as short entry opportunities. "
            "Rallies in downtrends are selling opportunities."
        )
        recommendations.append(
            "✗ AVOID LONG POSITIONS: Don't try to catch falling knives. "
            "Wait for trend reversal confirmation before going long."
        )

    elif regime in [MarketRegime.WEAK_UPTREND, MarketRegime.WEAK_DOWNTREND]:
        recommendations.append(
            "⚠️ CAUTION: Weak trend lacks conviction - could reverse or strengthen. "
            "Use smaller position sizes and tighter stops."
        )
        recommendations.append(
            "✓ WAIT FOR CONFIRMATION: Wait for ADX to rise above 20 before committing capital. "
            "Current weakness makes trend continuation uncertain."
        )
        recommendations.append(
            "✓ HYBRID APPROACH: Consider combining small trend positions with mean reversion setups. "
            "Diversify strategy types in uncertain conditions."
        )

    elif regime == MarketRegime.RANGE_BOUND:
        recommendations.append(
            "⭐ MEAN REVERSION: Ideal conditions for mean reversion strategies. "
            "Buy support, sell resistance. Use RSI, Bollinger Bands."
        )
        recommendations.append(
            "✓ SELL PREMIUM: If options trading, range-bound markets favor selling premium "
            "(iron condors, strangles) as volatility mean reverts."
        )
        recommendations.append(
            "✓ WAIT FOR BREAKOUT: Or stay patient and wait for range break with volume. "
            "Breakout could signal start of new trend."
        )
        recommendations.append(
            "✗ AVOID TREND FOLLOWING: Don't use trend following in ranges - "
            "you'll get whipsawed constantly."
        )

    elif regime == MarketRegime.CHOPPY:
        recommendations.append(
            "🛑 STAY IN CASH: Choppy markets are trader killers. No edge for any strategy. "
            "Best trade is no trade - preserve capital."
        )
        recommendations.append(
            "✓ VERY SELECTIVE: If trading, be extremely selective. "
            "Only highest-conviction setups with tight stops."
        )
        recommendations.append(
            "✓ PAPER TRADE: Good time to paper trade and refine strategies without risking capital. "
            "Wait for regime change before deploying real money."
        )

    elif regime == MarketRegime.VOLATILE:
        recommendations.append(
            "⚠️ REDUCE POSITION SIZE: High volatility = high risk. "
            f"Cut normal position size by 40-50% to maintain same dollar risk."
        )
        recommendations.append(
            "✓ WIDEN STOPS: Normal stops will get hit by noise. "
            "Use 1.5-2x normal stop width to avoid premature stop-outs."
        )
        recommendations.append(
            "✓ VOLATILITY STRATEGIES: Consider Bollinger Band-based or ATR-based strategies "
            "that capitalize on volatility rather than fight it."
        )

    # Add general regime-agnostic recommendations
    recommendations.append(
        f"💡 SUPPORT LEVELS: Watch {', '.join(map(str, conditions.support_levels))} for support. "
        "Breaks below support could signal regime change."
    )
    recommendations.append(
        f"💡 RESISTANCE LEVELS: Watch {', '.join(map(str, conditions.resistance_levels))} for resistance. "
        "Breaks above resistance could signal continuation or breakout."
    )

    return recommendations


def _assess_market_risk(conditions: MarketConditions, indicators: Dict[str, Any]) -> str:
    """Assess overall market risk."""

    regime = conditions.regime
    volatility = conditions.volatility_level
    adx = indicators["adx"]
    rsi = indicators["rsi"]
    bb_width = indicators["bb_width"]

    risk_factors = []

    # Volatility risk
    if volatility in ["High", "Extreme"]:
        risk_factors.append(f"{volatility} volatility increases risk - large price swings expected")

    # Trend risk
    if regime in [MarketRegime.STRONG_DOWNTREND, MarketRegime.DOWNTREND]:
        risk_factors.append("Downtrend environment increases long position risk significantly")
    elif regime in [MarketRegime.CHOPPY, MarketRegime.VOLATILE]:
        risk_factors.append("Choppy/volatile conditions increase whipsaw and stop-out risk")

    # Overbought/oversold risk
    if rsi > 75:
        risk_factors.append(f"RSI at {rsi:.1f} is severely overbought - pullback risk elevated")
    elif rsi < 25:
        risk_factors.append(f"RSI at {rsi:.1f} is severely oversold - may continue lower in downtrend")

    # Trend exhaustion risk
    if adx > 40 and regime in [MarketRegime.STRONG_UPTREND, MarketRegime.STRONG_DOWNTREND]:
        risk_factors.append(f"ADX at {adx:.1f} suggests trend may be overextended - reversal risk")

    if not risk_factors:
        return "MODERATE RISK: Current market conditions present normal risk levels. Use standard position sizing and risk management."

    risk_count = len(risk_factors)
    if risk_count >= 3:
        risk_level = "VERY HIGH RISK"
    elif risk_count == 2:
        risk_level = "HIGH RISK"
    else:
        risk_level = "ELEVATED RISK"

    return f"{risk_level}: " + " | ".join(risk_factors) + ". Consider reducing exposure."


def _recommend_position_sizing(conditions: MarketConditions, indicators: Dict[str, Any]) -> str:
    """Recommend position sizing based on conditions."""

    regime = conditions.regime
    volatility = conditions.volatility_level
    trend_strength = conditions.trend_strength

    # Base position size
    base_size = 20  # 20% baseline

    # Adjust for regime
    if regime in [MarketRegime.STRONG_UPTREND, MarketRegime.UPTREND]:
        size_multiplier = 1.2  # Increase in strong conditions
    elif regime in [MarketRegime.STRONG_DOWNTREND, MarketRegime.DOWNTREND]:
        size_multiplier = 0.4  # Significantly reduce or stay out
    elif regime in [MarketRegime.CHOPPY, MarketRegime.VOLATILE]:
        size_multiplier = 0.5  # Cut in half for choppy markets
    elif regime in [MarketRegime.WEAK_UPTREND, MarketRegime.WEAK_DOWNTREND]:
        size_multiplier = 0.7  # Reduce for weak trends
    else:  # Range bound
        size_multiplier = 0.9

    # Adjust for volatility
    if volatility == "Extreme":
        size_multiplier *= 0.5
    elif volatility == "High":
        size_multiplier *= 0.7
    elif volatility == "Low":
        size_multiplier *= 1.2

    recommended_size = base_size * size_multiplier

    # Generate recommendation
    if recommended_size < 5:
        return (
            f"MINIMAL EXPOSURE: Recommend {recommended_size:.0f}% position sizes or stay in cash. "
            f"Conditions are unfavorable - preserve capital."
        )
    elif recommended_size < 10:
        return (
            f"REDUCED SIZING: Use {recommended_size:.0f}% position sizes (vs 20% normal). "
            f"Market conditions warrant defensive positioning."
        )
    elif recommended_size < 18:
        return (
            f"CAUTIOUS SIZING: Use {recommended_size:.0f}% position sizes. "
            f"Conditions are acceptable but not ideal."
        )
    elif recommended_size <= 22:
        return (
            f"NORMAL SIZING: Use {recommended_size:.0f}% position sizes. "
            f"Standard risk management applies."
        )
    else:
        return (
            f"AGGRESSIVE SIZING: Favorable conditions support {recommended_size:.0f}% position sizes. "
            f"Strong trend with manageable volatility - opportunity to capitalize."
        )


def _get_regime_trading_recommendation(regime: MarketRegime) -> str:
    """Get quick trading recommendation for regime."""

    recommendations = {
        MarketRegime.STRONG_UPTREND: "Trade WITH the trend - use trend following and momentum strategies",
        MarketRegime.UPTREND: "Long bias - look for pullback entries in uptrend",
        MarketRegime.WEAK_UPTREND: "Cautious long bias - wait for confirmation or use small positions",
        MarketRegime.STRONG_DOWNTREND: "Defensive mode - reduce exposure or go short if experienced",
        MarketRegime.DOWNTREND: "Avoid longs - wait for reversal or trade short",
        MarketRegime.WEAK_DOWNTREND: "Cautious - could reverse, wait for confirmation",
        MarketRegime.RANGE_BOUND: "Use mean reversion - buy support, sell resistance",
        MarketRegime.CHOPPY: "Stay in cash - no edge in choppy markets",
        MarketRegime.VOLATILE: "Reduce size and widen stops - high risk environment",
    }

    return recommendations.get(regime, "Assess conditions before trading")


# Helper functions for indicator calculations

def _calculate_sma(data: List[float], period: int) -> List[float]:
    """Calculate Simple Moving Average."""
    if len(data) < period:
        return [sum(data) / len(data)] * len(data)

    sma = []
    for i in range(len(data)):
        if i < period - 1:
            sma.append(sum(data[:i+1]) / (i+1))
        else:
            sma.append(sum(data[i-period+1:i+1]) / period)
    return sma


def _calculate_ema(data: List[float], period: int) -> List[float]:
    """Calculate Exponential Moving Average."""
    if len(data) == 0:
        return []

    multiplier = 2 / (period + 1)
    ema = [data[0]]

    for i in range(1, len(data)):
        ema.append((data[i] - ema[i-1]) * multiplier + ema[i-1])

    return ema


def _calculate_rsi(data: List[float], period: int = 14) -> List[float]:
    """Calculate Relative Strength Index."""
    if len(data) < period + 1:
        return [50.0] * len(data)

    deltas = [data[i] - data[i-1] for i in range(1, len(data))]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    rsi = [50.0] * (period + 1)

    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period

        if avg_loss == 0:
            rsi.append(100.0)
        else:
            rs = avg_gain / avg_loss
            rsi.append(100 - (100 / (1 + rs)))

    return rsi


def _calculate_atr(high: List[float], low: List[float], close: List[float], period: int = 14) -> List[float]:
    """Calculate Average True Range."""
    if len(high) < period:
        return [high[i] - low[i] for i in range(len(high))]

    tr = []
    for i in range(len(high)):
        if i == 0:
            tr.append(high[i] - low[i])
        else:
            tr.append(max(
                high[i] - low[i],
                abs(high[i] - close[i-1]),
                abs(low[i] - close[i-1])
            ))

    return _calculate_ema(tr, period)


def _calculate_adx(high: List[float], low: List[float], close: List[float], period: int = 14) -> List[float]:
    """Calculate Average Directional Index (simplified)."""
    if len(high) < period:
        return [20.0] * len(high)

    # Simplified ADX calculation
    # In production, use full +DI, -DI, ADX calculation
    atr = _calculate_atr(high, low, close, period)
    directional_movement = []

    for i in range(1, len(high)):
        up_move = high[i] - high[i-1]
        down_move = low[i-1] - low[i]

        if up_move > down_move and up_move > 0:
            directional_movement.append(up_move)
        elif down_move > up_move and down_move > 0:
            directional_movement.append(down_move)
        else:
            directional_movement.append(0)

    # Smooth and normalize
    adx_values = []
    for i in range(len(directional_movement)):
        if i < period:
            adx_values.append(20.0)
        else:
            avg_dm = sum(directional_movement[i-period:i]) / period
            avg_atr = atr[i] if i < len(atr) else 1
            adx_values.append((avg_dm / avg_atr * 100) if avg_atr > 0 else 20)

    return [20.0] + adx_values  # Prepend for alignment


def _calculate_bollinger_bands(data: List[float], period: int = 20, num_std: float = 2.0):
    """Calculate Bollinger Bands."""
    if len(data) < period:
        avg = sum(data) / len(data)
        return [avg] * len(data), [avg] * len(data), [avg] * len(data), [0.0] * len(data)

    middle = _calculate_sma(data, period)
    upper = []
    lower = []
    width = []

    for i in range(len(data)):
        if i < period - 1:
            std_dev = 0
        else:
            subset = data[i-period+1:i+1]
            mean = sum(subset) / period
            variance = sum((x - mean) ** 2 for x in subset) / period
            std_dev = variance ** 0.5

        upper.append(middle[i] + (std_dev * num_std))
        lower.append(middle[i] - (std_dev * num_std))
        width.append((upper[i] - lower[i]) / middle[i] if middle[i] > 0 else 0)

    return upper, middle, lower, width
