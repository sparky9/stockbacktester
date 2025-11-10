"""Type definitions and schemas for Stock Backtester MCP Server."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field, validator


class PerformanceGrade(str, Enum):
    """Performance grade classifications."""
    A_PLUS = "A+"
    A = "A"
    A_MINUS = "A-"
    B_PLUS = "B+"
    B = "B"
    B_MINUS = "B-"
    C_PLUS = "C+"
    C = "C"
    C_MINUS = "C-"
    D = "D"
    F = "F"


class MarketRegime(str, Enum):
    """Market regime classifications."""
    STRONG_UPTREND = "Strong Uptrend"
    UPTREND = "Uptrend"
    WEAK_UPTREND = "Weak Uptrend"
    RANGE_BOUND = "Range-Bound"
    CHOPPY = "Choppy"
    WEAK_DOWNTREND = "Weak Downtrend"
    DOWNTREND = "Downtrend"
    STRONG_DOWNTREND = "Strong Downtrend"
    VOLATILE = "Volatile"


class StrategyType(str, Enum):
    """Strategy type classifications."""
    TREND_FOLLOWING = "Trend Following"
    MEAN_REVERSION = "Mean Reversion"
    MOMENTUM = "Momentum"
    BREAKOUT = "Breakout"
    VOLATILITY = "Volatility"
    HYBRID = "Hybrid"


class RiskLevel(str, Enum):
    """Risk level classifications."""
    VERY_LOW = "Very Low"
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    VERY_HIGH = "Very High"


class StrategyMetrics(BaseModel):
    """Performance metrics for a trading strategy."""
    total_return: float = Field(..., description="Total return percentage")
    sharpe_ratio: Optional[float] = Field(None, description="Sharpe ratio")
    max_drawdown: float = Field(..., description="Maximum drawdown percentage")
    win_rate: float = Field(..., description="Win rate percentage")
    profit_factor: Optional[float] = Field(None, description="Profit factor")
    total_trades: int = Field(..., description="Total number of trades")
    trades_per_week: float = Field(..., description="Average trades per week")
    avg_win: Optional[float] = Field(None, description="Average winning trade")
    avg_loss: Optional[float] = Field(None, description="Average losing trade")
    avg_hold_days: Optional[float] = Field(None, description="Average holding period in days")
    volatility: Optional[float] = Field(None, description="Strategy volatility")


class StrategyInfo(BaseModel):
    """Information about a trading strategy."""
    name: str = Field(..., description="Strategy name")
    type: StrategyType = Field(..., description="Strategy type")
    indicators: List[str] = Field(default_factory=list, description="Technical indicators used")
    entry_rules: List[str] = Field(default_factory=list, description="Entry condition rules")
    exit_rules: List[str] = Field(default_factory=list, description="Exit condition rules")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Strategy parameters")
    timeframe: str = Field(..., description="Trading timeframe (e.g., daily, intraday)")


class StrategyResult(BaseModel):
    """Complete strategy result with info and metrics."""
    strategy: StrategyInfo
    metrics: StrategyMetrics
    grade: Optional[PerformanceGrade] = None
    score: Optional[float] = Field(None, ge=0, le=100, description="Overall score 0-100")


class PerformanceDimensions(BaseModel):
    """Breakdown of performance across dimensions."""
    returns: float = Field(..., ge=0, le=20, description="Returns score (0-20)")
    risk_adjusted: float = Field(..., ge=0, le=20, description="Risk-adjusted score (0-20)")
    consistency: float = Field(..., ge=0, le=20, description="Consistency score (0-20)")
    trade_efficiency: float = Field(..., ge=0, le=20, description="Trade efficiency score (0-20)")
    drawdown_control: float = Field(..., ge=0, le=20, description="Drawdown control score (0-20)")


class StrategyAnalysis(BaseModel):
    """Detailed analysis of a strategy."""
    strategy: StrategyInfo
    how_it_works: str = Field(..., description="Plain English explanation of strategy logic")
    why_it_works: str = Field(..., description="Market behavior that makes this profitable")
    best_conditions: List[str] = Field(..., description="Market conditions where this excels")
    risk_factors: List[str] = Field(..., description="Key risks and failure modes")
    typical_performance: Dict[str, str] = Field(..., description="Expected performance characteristics")


class InterpretedResults(BaseModel):
    """Human-readable interpretation of strategy results."""
    grade: PerformanceGrade
    score: float = Field(..., ge=0, le=100)
    dimensions: PerformanceDimensions
    strengths: List[str] = Field(..., description="Key strengths")
    weaknesses: List[str] = Field(..., description="Key weaknesses")
    recommendation: str = Field(..., description="Investment recommendation")
    action_items: List[str] = Field(..., description="Specific improvement suggestions")


class DebugIssue(BaseModel):
    """Identified issue with a strategy."""
    category: str = Field(..., description="Issue category")
    severity: str = Field(..., description="Severity level: Critical, High, Medium, Low")
    description: str = Field(..., description="Issue description")
    root_cause: str = Field(..., description="Root cause analysis")
    fixes: List[str] = Field(..., description="Specific fixes to implement")
    expected_improvement: str = Field(..., description="Expected improvement from fixes")


class StrategyDebugReport(BaseModel):
    """Comprehensive debug report for a strategy."""
    strategy: StrategyInfo
    metrics: StrategyMetrics
    issues: List[DebugIssue]
    benchmark_comparison: Dict[str, str] = Field(..., description="How it compares to benchmarks")
    priority_actions: List[str] = Field(..., description="Top priority actions ranked")


class MarketConditions(BaseModel):
    """Current market conditions and analysis."""
    regime: MarketRegime
    trend_strength: float = Field(..., ge=0, le=100, description="Trend strength 0-100")
    volatility_level: str = Field(..., description="Low, Normal, High, Extreme")
    support_levels: List[float] = Field(default_factory=list, description="Key support levels")
    resistance_levels: List[float] = Field(default_factory=list, description="Key resistance levels")


class MarketAnalysis(BaseModel):
    """Comprehensive market analysis."""
    symbol: str
    timeframe: str
    analysis_date: datetime
    conditions: MarketConditions
    indicators: Dict[str, Any] = Field(..., description="Technical indicator values")
    regime_explanation: str = Field(..., description="Why this regime was identified")
    strategy_recommendations: List[str] = Field(..., description="Recommended strategy types")
    risk_assessment: str = Field(..., description="Current risk environment assessment")
    position_sizing: str = Field(..., description="Recommended position sizing approach")


class ConfigurationProfile(BaseModel):
    """Trading system configuration profile."""
    profile_name: str
    risk_tolerance: RiskLevel
    timeframe: str
    max_positions: int = Field(..., ge=1)
    position_size_pct: float = Field(..., gt=0, le=100)
    stop_loss_pct: Optional[float] = Field(None, gt=0, le=100)
    take_profit_pct: Optional[float] = Field(None, gt=0)
    indicators_enabled: List[str]
    strategy_types: List[StrategyType]
    min_trades_per_week: float = Field(..., ge=0)
    min_sharpe: float = Field(..., ge=0)
    max_drawdown_pct: float = Field(..., gt=0, le=100)


class ConfigurationValidation(BaseModel):
    """Validation results for a configuration."""
    is_valid: bool
    errors: List[str] = Field(default_factory=list, description="Validation errors")
    warnings: List[str] = Field(default_factory=list, description="Validation warnings")
    suggestions: List[str] = Field(default_factory=list, description="Optimization suggestions")


class OptimizationSuggestion(BaseModel):
    """Parameter optimization suggestion."""
    parameter: str
    current_value: Any
    suggested_range: str
    reasoning: str
    expected_impact: str


class RiskAssessment(BaseModel):
    """Risk assessment for a strategy or configuration."""
    overall_risk: RiskLevel
    risk_factors: List[str] = Field(..., description="Identified risk factors")
    mitigation_strategies: List[str] = Field(..., description="Risk mitigation approaches")
    position_sizing_recommendation: str
    max_portfolio_allocation: float = Field(..., gt=0, le=100, description="Max % of portfolio")
    stop_loss_recommendation: Optional[float] = Field(None, description="Recommended stop loss %")


class ReportSection(BaseModel):
    """Section within a report."""
    title: str
    content: str
    subsections: List['ReportSection'] = Field(default_factory=list)


class Report(BaseModel):
    """Generated report."""
    title: str
    report_type: str
    generated_at: datetime
    sections: List[ReportSection]
    summary: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ExecutiveSummary(BaseModel):
    """Executive summary of strategy performance."""
    title: str
    overall_grade: PerformanceGrade
    overall_score: float = Field(..., ge=0, le=100)
    key_findings: List[str] = Field(..., min_items=3, max_items=5)
    top_strategies: List[str] = Field(..., description="Top performing strategy names")
    recommendation: str = Field(..., description="High-level investment recommendation")
    next_steps: List[str] = Field(..., description="Recommended next steps")
    risk_summary: str = Field(..., description="Risk assessment summary")


class IndicatorExplanation(BaseModel):
    """Educational explanation of a technical indicator."""
    indicator_name: str
    category: str = Field(..., description="e.g., Trend, Momentum, Volatility, Volume")
    description: str = Field(..., description="What the indicator measures")
    calculation: str = Field(..., description="How it's calculated")
    interpretation: Dict[str, str] = Field(..., description="How to read the values")
    use_cases: List[str] = Field(..., description="Common trading applications")
    limitations: List[str] = Field(..., description="Known limitations and pitfalls")
    example_strategies: List[str] = Field(..., description="Example strategies using this")


# Enable forward references
ReportSection.model_rebuild()
