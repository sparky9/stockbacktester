"""Report generation tools for creating formatted reports and executive summaries."""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from types.schemas import (
    Report,
    ReportSection,
    ExecutiveSummary,
    PerformanceGrade,
    StrategyMetrics,
)


async def generate_report_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generates formatted reports in multiple formats.

    Args:
        arguments: Dict with 'data', 'report_type', optional 'format' and 'include_charts'

    Returns:
        Dict with generated report
    """
    data = arguments["data"]
    report_type = arguments["report_type"]
    output_format = arguments.get("format", "markdown")
    include_charts = arguments.get("include_charts", False)

    # Generate report based on type
    if report_type == "executive":
        report = _generate_executive_report(data, include_charts)
    elif report_type == "detailed":
        report = _generate_detailed_report(data, include_charts)
    elif report_type == "technical":
        report = _generate_technical_report(data, include_charts)
    else:
        raise ValueError(f"Unknown report type: {report_type}")

    # Format the report
    if output_format == "markdown":
        formatted_report = _format_report_markdown(report)
    elif output_format == "html":
        formatted_report = _format_report_html(report)
    elif output_format == "json":
        formatted_report = json.dumps(report.model_dump(), indent=2)
    else:
        raise ValueError(f"Unknown format: {output_format}")

    return {
        "report": formatted_report,
        "format": output_format,
        "report_type": report_type,
        "generated_at": report.generated_at.isoformat()
    }


async def create_executive_summary_tool(arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Creates concise executive summary of strategy performance.

    Args:
        arguments: Dict with 'results' (list of strategy results) and optional 'context'

    Returns:
        Dict with executive summary
    """
    results = arguments["results"]
    context = arguments.get("context", "")

    # Calculate aggregate metrics
    aggregate_metrics = _calculate_aggregate_metrics(results)

    # Generate executive summary
    summary = _create_executive_summary(results, aggregate_metrics, context)

    return summary.model_dump()


def _generate_executive_report(data: Dict[str, Any], include_charts: bool) -> Report:
    """Generate executive-level report for stakeholders."""

    # Extract strategy results
    strategies = data.get("strategies", [])
    if not strategies:
        strategies = [data]  # Single strategy

    # Calculate aggregates
    total_strategies = len(strategies)
    avg_return = sum(s.get("metrics", {}).get("total_return", 0) for s in strategies) / total_strategies if total_strategies > 0 else 0
    avg_sharpe = sum(s.get("metrics", {}).get("sharpe_ratio", 0) for s in strategies if s.get("metrics", {}).get("sharpe_ratio")) / total_strategies if total_strategies > 0 else 0
    avg_drawdown = sum(abs(s.get("metrics", {}).get("max_drawdown", 0)) for s in strategies) / total_strategies if total_strategies > 0 else 0

    # Create sections
    sections = []

    # Executive Summary Section
    executive_section = ReportSection(
        title="Executive Summary",
        content=(
            f"Analysis of {total_strategies} trading strateg{'ies' if total_strategies != 1 else 'y'} "
            f"reveals {'strong' if avg_return > 25 else 'solid' if avg_return > 15 else 'moderate' if avg_return > 10 else 'weak'} "
            f"performance potential with average returns of {avg_return:.1f}% and risk-adjusted returns "
            f"(Sharpe ratio) of {avg_sharpe:.2f}. Maximum drawdown averaged {avg_drawdown:.1f}%, indicating "
            f"{'controlled' if avg_drawdown < 20 else 'moderate' if avg_drawdown < 30 else 'elevated'} risk exposure."
        )
    )
    sections.append(executive_section)

    # Key Findings Section
    key_findings = _extract_key_findings(strategies)
    findings_section = ReportSection(
        title="Key Findings",
        content="\n\n".join([f"• {finding}" for finding in key_findings])
    )
    sections.append(findings_section)

    # Top Performers Section
    top_performers = sorted(strategies, key=lambda s: s.get("metrics", {}).get("total_return", 0), reverse=True)[:5]
    top_content = "**Top 5 Performing Strategies:**\n\n"
    for i, strategy in enumerate(top_performers, 1):
        metrics = strategy.get("metrics", {})
        name = strategy.get("strategy_name", f"Strategy {i}")
        ret = metrics.get("total_return", 0)
        sharpe = metrics.get("sharpe_ratio", 0)
        dd = metrics.get("max_drawdown", 0)
        top_content += f"{i}. **{name}**: {ret:.1f}% return, Sharpe {sharpe:.2f}, {abs(dd):.1f}% max drawdown\n"

    sections.append(ReportSection(title="Top Performers", content=top_content))

    # Risk Assessment Section
    risk_section = ReportSection(
        title="Risk Assessment",
        content=_generate_risk_assessment_text(strategies)
    )
    sections.append(risk_section)

    # Recommendations Section
    recommendations = _generate_recommendations(strategies, avg_return, avg_sharpe, avg_drawdown)
    rec_section = ReportSection(
        title="Recommendations",
        content="\n\n".join([f"{i}. {rec}" for i, rec in enumerate(recommendations, 1)])
    )
    sections.append(rec_section)

    # Create report
    report = Report(
        title="Executive Strategy Performance Report",
        report_type="executive",
        generated_at=datetime.now(),
        sections=sections,
        summary=(
            f"Analyzed {total_strategies} strategies with average {avg_return:.1f}% returns. "
            f"{'Recommend deployment' if avg_return > 20 and avg_sharpe > 1.0 else 'Suggest further optimization' if avg_return > 10 else 'Require significant improvements'} "
            f"before live trading."
        ),
        metadata={
            "total_strategies": total_strategies,
            "avg_return": avg_return,
            "avg_sharpe": avg_sharpe,
            "avg_drawdown": avg_drawdown
        }
    )

    return report


def _generate_detailed_report(data: Dict[str, Any], include_charts: bool) -> Report:
    """Generate detailed analysis report for analysts."""

    strategies = data.get("strategies", [])
    if not strategies:
        strategies = [data]

    sections = []

    # Overview Section
    overview = ReportSection(
        title="Overview",
        content=(
            f"This detailed report analyzes {len(strategies)} trading strategies across multiple "
            f"performance dimensions including returns, risk-adjusted performance, consistency, "
            f"trade efficiency, and drawdown control."
        )
    )
    sections.append(overview)

    # Strategy-by-Strategy Analysis
    for i, strategy in enumerate(strategies[:10], 1):  # Limit to top 10 for readability
        strategy_section = _generate_strategy_detail_section(strategy, i)
        sections.append(strategy_section)

    # Performance Comparison Section
    comparison = _generate_performance_comparison(strategies)
    sections.append(comparison)

    # Statistical Analysis Section
    stats = _generate_statistical_analysis(strategies)
    sections.append(stats)

    # Risk/Return Analysis Section
    risk_return = _generate_risk_return_analysis(strategies)
    sections.append(risk_return)

    # Optimization Opportunities Section
    optimization = _generate_optimization_opportunities(strategies)
    sections.append(optimization)

    report = Report(
        title="Detailed Strategy Analysis Report",
        report_type="detailed",
        generated_at=datetime.now(),
        sections=sections,
        summary="Comprehensive analysis of strategy performance with detailed breakdowns and optimization recommendations.",
        metadata={"total_strategies_analyzed": len(strategies)}
    )

    return report


def _generate_technical_report(data: Dict[str, Any], include_charts: bool) -> Report:
    """Generate technical report for researchers."""

    strategies = data.get("strategies", [])
    if not strategies:
        strategies = [data]

    sections = []

    # Methodology Section
    methodology = ReportSection(
        title="Methodology",
        content=(
            "**Backtesting Framework:**\n"
            "• Historical simulation using daily/intraday price data\n"
            "• Commission: 0.1%, Slippage: 0.05%\n"
            "• Initial capital: $100,000\n"
            "• Position sizing: Percentage-based with risk management\n\n"
            "**Performance Metrics:**\n"
            "• Total Return: Cumulative percentage return\n"
            "• Sharpe Ratio: Risk-adjusted return measure (excess return / std dev)\n"
            "• Maximum Drawdown: Peak-to-trough decline\n"
            "• Win Rate: Percentage of profitable trades\n"
            "• Profit Factor: Gross profit / gross loss\n"
            "• Trade Efficiency: Quality and frequency of trades"
        )
    )
    sections.append(methodology)

    # Technical Indicators Section
    indicators_used = set()
    for strategy in strategies:
        indicators_used.update(strategy.get("indicators", []))

    indicators_section = ReportSection(
        title="Technical Indicators Used",
        content="**Indicators across all strategies:**\n\n" + "\n".join([f"• {ind}" for ind in sorted(indicators_used)])
    )
    sections.append(indicators_section)

    # Strategy Types Distribution
    types_section = _generate_strategy_types_distribution(strategies)
    sections.append(types_section)

    # Parameter Analysis
    params_section = _generate_parameter_analysis(strategies)
    sections.append(params_section)

    # Statistical Significance
    significance = _generate_statistical_significance_analysis(strategies)
    sections.append(significance)

    # Correlation Analysis
    correlation = _generate_correlation_analysis(strategies)
    sections.append(correlation)

    # Limitations and Future Work
    limitations = ReportSection(
        title="Limitations and Future Work",
        content=(
            "**Limitations:**\n"
            "• Historical performance may not predict future results\n"
            "• Backtests may suffer from look-ahead bias or overfitting\n"
            "• Transaction costs may be underestimated in real trading\n"
            "• Slippage and liquidity not fully modeled\n"
            "• Market regime changes may affect strategy performance\n\n"
            "**Future Work:**\n"
            "• Walk-forward analysis to validate parameter stability\n"
            "• Monte Carlo simulation for confidence intervals\n"
            "• Out-of-sample testing on different time periods\n"
            "• Cross-asset validation (test on different symbols)\n"
            "• Live paper trading before capital deployment"
        )
    )
    sections.append(limitations)

    report = Report(
        title="Technical Strategy Research Report",
        report_type="technical",
        generated_at=datetime.now(),
        sections=sections,
        summary="Technical analysis report with methodology, statistical analysis, and research recommendations.",
        metadata={"strategies_analyzed": len(strategies), "indicators_used": len(indicators_used)}
    )

    return report


def _calculate_aggregate_metrics(results: List[Dict[str, Any]]) -> Dict[str, float]:
    """Calculate aggregate metrics across all strategies."""
    if not results:
        return {}

    metrics_list = [r.get("metrics", {}) for r in results]

    returns = [m.get("total_return", 0) for m in metrics_list]
    sharpes = [m.get("sharpe_ratio", 0) for m in metrics_list if m.get("sharpe_ratio")]
    drawdowns = [abs(m.get("max_drawdown", 0)) for m in metrics_list]
    win_rates = [m.get("win_rate", 0) for m in metrics_list]
    profit_factors = [m.get("profit_factor", 0) for m in metrics_list if m.get("profit_factor")]

    return {
        "avg_return": sum(returns) / len(returns) if returns else 0,
        "max_return": max(returns) if returns else 0,
        "min_return": min(returns) if returns else 0,
        "avg_sharpe": sum(sharpes) / len(sharpes) if sharpes else 0,
        "avg_drawdown": sum(drawdowns) / len(drawdowns) if drawdowns else 0,
        "min_drawdown": min(drawdowns) if drawdowns else 0,
        "avg_win_rate": sum(win_rates) / len(win_rates) if win_rates else 0,
        "avg_profit_factor": sum(profit_factors) / len(profit_factors) if profit_factors else 0,
    }


def _create_executive_summary(
    results: List[Dict[str, Any]],
    aggregate_metrics: Dict[str, float],
    context: str
) -> ExecutiveSummary:
    """Create executive summary from results."""

    # Calculate overall grade
    avg_return = aggregate_metrics.get("avg_return", 0)
    avg_sharpe = aggregate_metrics.get("avg_sharpe", 0)
    avg_drawdown = aggregate_metrics.get("avg_drawdown", 0)

    # Score calculation (0-100)
    return_score = min(20, avg_return / 5)
    sharpe_score = min(20, avg_sharpe * 10) if avg_sharpe else 10
    drawdown_score = max(0, 20 - (avg_drawdown / 2))
    consistency_score = min(20, aggregate_metrics.get("avg_win_rate", 50) / 5)
    profit_factor_score = min(20, aggregate_metrics.get("avg_profit_factor", 1) * 10)

    overall_score = return_score + sharpe_score + drawdown_score + consistency_score + profit_factor_score

    # Assign grade
    if overall_score >= 90:
        grade = PerformanceGrade.A_PLUS
    elif overall_score >= 85:
        grade = PerformanceGrade.A
    elif overall_score >= 80:
        grade = PerformanceGrade.A_MINUS
    elif overall_score >= 75:
        grade = PerformanceGrade.B_PLUS
    elif overall_score >= 70:
        grade = PerformanceGrade.B
    elif overall_score >= 65:
        grade = PerformanceGrade.B_MINUS
    elif overall_score >= 60:
        grade = PerformanceGrade.C_PLUS
    elif overall_score >= 55:
        grade = PerformanceGrade.C
    elif overall_score >= 50:
        grade = PerformanceGrade.C_MINUS
    elif overall_score >= 45:
        grade = PerformanceGrade.D
    else:
        grade = PerformanceGrade.F

    # Key findings
    key_findings = []
    if avg_return > 25:
        key_findings.append(f"Excellent return potential: {avg_return:.1f}% average returns across strategies")
    elif avg_return > 15:
        key_findings.append(f"Strong return potential: {avg_return:.1f}% average returns")
    else:
        key_findings.append(f"Moderate returns: {avg_return:.1f}% average - optimization opportunities exist")

    if avg_sharpe > 1.0:
        key_findings.append(f"Superior risk-adjusted returns: {avg_sharpe:.2f} Sharpe ratio indicates good risk management")
    else:
        key_findings.append(f"Risk-adjusted returns need improvement: {avg_sharpe:.2f} Sharpe ratio below optimal")

    if avg_drawdown < 20:
        key_findings.append(f"Well-controlled risk: {avg_drawdown:.1f}% average drawdown within acceptable limits")
    else:
        key_findings.append(f"Elevated risk: {avg_drawdown:.1f}% drawdown - stronger risk controls recommended")

    # Add strategy diversity finding
    strategy_types = set(r.get("type", "Unknown") for r in results)
    key_findings.append(f"Strategy portfolio includes {len(strategy_types)} different approach{'es' if len(strategy_types) != 1 else ''} for diversification")

    # Top strategies
    top_strategies = sorted(results, key=lambda r: r.get("metrics", {}).get("total_return", 0), reverse=True)[:3]
    top_strategy_names = [s.get("strategy_name", f"Strategy {i+1}") for i, s in enumerate(top_strategies)]

    # Recommendation
    if overall_score >= 75:
        recommendation = (
            "RECOMMENDED FOR DEPLOYMENT: Strategy performance meets investment criteria. "
            "Proceed with live paper trading for 2-3 months to validate performance before full capital deployment. "
            "Allocate 20-30% of portfolio to top-performing strategies."
        )
    elif overall_score >= 60:
        recommendation = (
            "CONDITIONAL RECOMMENDATION: Performance is acceptable but has room for improvement. "
            "Implement optimization recommendations before live trading. Start with small position sizes (10-15% allocation) "
            "and scale up as confidence builds."
        )
    else:
        recommendation = (
            "NOT RECOMMENDED FOR LIVE TRADING: Performance below investment-grade standards. "
            "Focus on addressing identified weaknesses through parameter optimization, additional filters, "
            "and improved risk management. Re-evaluate after improvements."
        )

    # Next steps
    next_steps = []
    if overall_score >= 75:
        next_steps.append("Begin paper trading with top 3 strategies")
        next_steps.append("Monitor performance vs backtest expectations for 2-3 months")
        next_steps.append("Gradually scale position sizes as confidence builds")
    else:
        next_steps.append("Implement optimization recommendations from detailed analysis")
        next_steps.append("Re-run backtests with improved parameters")
        next_steps.append("Focus on strategies scoring above 70/100")

    next_steps.append("Set up automated performance monitoring and alerts")
    next_steps.append("Review and adjust strategy mix quarterly")

    # Risk summary
    if avg_drawdown > 30:
        risk_summary = (
            f"HIGH RISK: {avg_drawdown:.1f}% average drawdown indicates significant risk exposure. "
            "Implement stricter stop losses and reduce position sizes before trading."
        )
    elif avg_drawdown > 20:
        risk_summary = (
            f"MODERATE RISK: {avg_drawdown:.1f}% drawdowns are manageable but require discipline to trade through. "
            "Ensure proper risk management and position sizing."
        )
    else:
        risk_summary = (
            f"CONTROLLED RISK: {avg_drawdown:.1f}% average drawdown is within acceptable ranges. "
            "Risk management appears effective."
        )

    return ExecutiveSummary(
        title=f"Strategy Performance Summary - {datetime.now().strftime('%B %Y')}",
        overall_grade=grade,
        overall_score=round(overall_score, 1),
        key_findings=key_findings[:5],  # Top 5 findings
        top_strategies=top_strategy_names,
        recommendation=recommendation,
        next_steps=next_steps,
        risk_summary=risk_summary
    )


def _extract_key_findings(strategies: List[Dict[str, Any]]) -> List[str]:
    """Extract key findings from strategy analysis."""
    findings = []

    if not strategies:
        return ["No strategies analyzed"]

    # Calculate statistics
    returns = [s.get("metrics", {}).get("total_return", 0) for s in strategies]
    win_rates = [s.get("metrics", {}).get("win_rate", 0) for s in strategies]
    drawdowns = [abs(s.get("metrics", {}).get("max_drawdown", 0)) for s in strategies]

    avg_return = sum(returns) / len(returns)
    max_return = max(returns)
    avg_win_rate = sum(win_rates) / len(win_rates)
    avg_drawdown = sum(drawdowns) / len(drawdowns)

    # Returns finding
    profitable = sum(1 for r in returns if r > 0)
    findings.append(
        f"**Returns**: {profitable}/{len(strategies)} strategies profitable, "
        f"averaging {avg_return:.1f}% (best: {max_return:.1f}%)"
    )

    # Win rate finding
    findings.append(f"**Win Rate**: Average {avg_win_rate:.1f}% across all strategies")

    # Risk finding
    findings.append(f"**Risk**: Average maximum drawdown of {avg_drawdown:.1f}%")

    # Strategy diversity
    types = [s.get("type", "Unknown") for s in strategies]
    type_counts = {}
    for t in types:
        type_counts[t] = type_counts.get(t, 0) + 1
    findings.append(f"**Diversity**: {len(type_counts)} strategy types represented")

    # Best risk-adjusted
    sharpes = [(s.get("strategy_name", "Unknown"), s.get("metrics", {}).get("sharpe_ratio", 0))
               for s in strategies if s.get("metrics", {}).get("sharpe_ratio")]
    if sharpes:
        best_sharpe = max(sharpes, key=lambda x: x[1])
        findings.append(f"**Best Risk-Adjusted**: {best_sharpe[0]} (Sharpe {best_sharpe[1]:.2f})")

    return findings


def _generate_risk_assessment_text(strategies: List[Dict[str, Any]]) -> str:
    """Generate risk assessment text."""
    if not strategies:
        return "No strategies to assess"

    drawdowns = [abs(s.get("metrics", {}).get("max_drawdown", 0)) for s in strategies]
    avg_dd = sum(drawdowns) / len(drawdowns)
    max_dd = max(drawdowns)

    sharpes = [s.get("metrics", {}).get("sharpe_ratio", 0) for s in strategies
               if s.get("metrics", {}).get("sharpe_ratio")]
    avg_sharpe = sum(sharpes) / len(sharpes) if sharpes else 0

    risk_text = f"**Drawdown Analysis:**\n"
    risk_text += f"• Average maximum drawdown: {avg_dd:.1f}%\n"
    risk_text += f"• Worst-case drawdown: {max_dd:.1f}%\n"
    risk_text += f"• Assessment: {'Low risk' if avg_dd < 15 else 'Moderate risk' if avg_dd < 25 else 'High risk'}\n\n"

    risk_text += f"**Risk-Adjusted Performance:**\n"
    risk_text += f"• Average Sharpe ratio: {avg_sharpe:.2f}\n"
    risk_text += f"• Assessment: {'Excellent' if avg_sharpe > 1.5 else 'Good' if avg_sharpe > 1.0 else 'Fair' if avg_sharpe > 0.7 else 'Poor'}\n\n"

    risk_text += "**Risk Mitigation Recommendations:**\n"
    if avg_dd > 25:
        risk_text += "• Implement stricter stop losses across all strategies\n"
        risk_text += "• Reduce position sizes by 30-40%\n"
    if avg_sharpe < 1.0:
        risk_text += "• Focus on improving consistency rather than chasing returns\n"
        risk_text += "• Consider diversifying across uncorrelated strategies\n"

    risk_text += "• Maintain portfolio-level stop loss at 20% drawdown\n"
    risk_text += "• Regular monitoring and rebalancing recommended\n"

    return risk_text


def _generate_recommendations(strategies: List[Dict[str, Any]], avg_return: float,
                             avg_sharpe: float, avg_drawdown: float) -> List[str]:
    """Generate recommendations based on analysis."""
    recommendations = []

    # Return-based recommendations
    if avg_return > 25:
        recommendations.append(
            "Deploy top-performing strategies with confidence - returns exceed benchmarks"
        )
    elif avg_return < 15:
        recommendations.append(
            "Optimize parameters and filters to improve returns before live trading"
        )

    # Risk-based recommendations
    if avg_drawdown > 25:
        recommendations.append(
            "Implement tighter risk controls - current drawdowns too high for most investors"
        )

    # Sharpe-based recommendations
    if avg_sharpe < 1.0:
        recommendations.append(
            "Focus on improving risk-adjusted returns through better position sizing and diversification"
        )

    # Portfolio recommendations
    recommendations.append(
        f"Build diversified portfolio using top {min(5, len(strategies))} strategies"
    )

    # Monitoring recommendation
    recommendations.append(
        "Establish automated performance tracking with weekly reviews for first 3 months"
    )

    return recommendations


def _generate_strategy_detail_section(strategy: Dict[str, Any], index: int) -> ReportSection:
    """Generate detailed section for a single strategy."""
    metrics = strategy.get("metrics", {})
    name = strategy.get("strategy_name", f"Strategy {index}")

    content = f"**Configuration:**\n"
    content += f"• Type: {strategy.get('type', 'Unknown')}\n"
    content += f"• Indicators: {', '.join(strategy.get('indicators', ['None']))}\n"
    content += f"• Timeframe: {strategy.get('timeframe', 'Unknown')}\n\n"

    content += f"**Performance:**\n"
    content += f"• Total Return: {metrics.get('total_return', 0):.2f}%\n"
    content += f"• Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.2f}\n"
    content += f"• Max Drawdown: {abs(metrics.get('max_drawdown', 0)):.2f}%\n"
    content += f"• Win Rate: {metrics.get('win_rate', 0):.1f}%\n"
    content += f"• Profit Factor: {metrics.get('profit_factor', 0):.2f}\n"
    content += f"• Total Trades: {metrics.get('total_trades', 0)}\n"

    return ReportSection(title=f"Strategy {index}: {name}", content=content)


def _generate_performance_comparison(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate performance comparison section."""
    if not strategies:
        return ReportSection(title="Performance Comparison", content="No strategies to compare")

    # Sort by return
    by_return = sorted(strategies, key=lambda s: s.get("metrics", {}).get("total_return", 0), reverse=True)[:5]

    content = "**Top 5 by Returns:**\n"
    for i, s in enumerate(by_return, 1):
        content += f"{i}. {s.get('strategy_name', 'Unknown')}: {s.get('metrics', {}).get('total_return', 0):.1f}%\n"

    # Sort by Sharpe
    by_sharpe = sorted([s for s in strategies if s.get("metrics", {}).get("sharpe_ratio")],
                       key=lambda s: s.get("metrics", {}).get("sharpe_ratio", 0), reverse=True)[:5]

    content += "\n**Top 5 by Risk-Adjusted Returns (Sharpe):**\n"
    for i, s in enumerate(by_sharpe, 1):
        content += f"{i}. {s.get('strategy_name', 'Unknown')}: Sharpe {s.get('metrics', {}).get('sharpe_ratio', 0):.2f}\n"

    # Best risk control
    by_drawdown = sorted(strategies, key=lambda s: abs(s.get("metrics", {}).get("max_drawdown", 100)))[:5]

    content += "\n**Top 5 by Risk Control (Lowest Drawdown):**\n"
    for i, s in enumerate(by_drawdown, 1):
        content += f"{i}. {s.get('strategy_name', 'Unknown')}: {abs(s.get('metrics', {}).get('max_drawdown', 0)):.1f}% max DD\n"

    return ReportSection(title="Performance Comparison", content=content)


def _generate_statistical_analysis(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate statistical analysis section."""
    if not strategies:
        return ReportSection(title="Statistical Analysis", content="No data")

    returns = [s.get("metrics", {}).get("total_return", 0) for s in strategies]
    sharpes = [s.get("metrics", {}).get("sharpe_ratio", 0) for s in strategies if s.get("metrics", {}).get("sharpe_ratio")]
    drawdowns = [abs(s.get("metrics", {}).get("max_drawdown", 0)) for s in strategies]
    win_rates = [s.get("metrics", {}).get("win_rate", 0) for s in strategies]

    content = "**Return Statistics:**\n"
    content += f"• Mean: {sum(returns)/len(returns):.2f}%\n"
    content += f"• Median: {sorted(returns)[len(returns)//2]:.2f}%\n"
    content += f"• Std Dev: {_std_dev(returns):.2f}%\n"
    content += f"• Min: {min(returns):.2f}%\n"
    content += f"• Max: {max(returns):.2f}%\n\n"

    if sharpes:
        content += "**Sharpe Ratio Statistics:**\n"
        content += f"• Mean: {sum(sharpes)/len(sharpes):.2f}\n"
        content += f"• Median: {sorted(sharpes)[len(sharpes)//2]:.2f}\n\n"

    content += "**Drawdown Statistics:**\n"
    content += f"• Mean: {sum(drawdowns)/len(drawdowns):.2f}%\n"
    content += f"• Median: {sorted(drawdowns)[len(drawdowns)//2]:.2f}%\n"
    content += f"• Max: {max(drawdowns):.2f}%\n\n"

    content += "**Win Rate Statistics:**\n"
    content += f"• Mean: {sum(win_rates)/len(win_rates):.1f}%\n"
    content += f"• Median: {sorted(win_rates)[len(win_rates)//2]:.1f}%\n"

    return ReportSection(title="Statistical Analysis", content=content)


def _generate_risk_return_analysis(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate risk/return analysis."""
    content = "**Risk vs Return Trade-offs:**\n\n"

    # Categorize strategies
    high_return_low_risk = []
    high_return_high_risk = []
    low_return_low_risk = []
    low_return_high_risk = []

    for s in strategies:
        ret = s.get("metrics", {}).get("total_return", 0)
        dd = abs(s.get("metrics", {}).get("max_drawdown", 0))

        if ret > 20 and dd < 20:
            high_return_low_risk.append(s)
        elif ret > 20 and dd >= 20:
            high_return_high_risk.append(s)
        elif ret <= 20 and dd < 20:
            low_return_low_risk.append(s)
        else:
            low_return_high_risk.append(s)

    content += f"**Optimal (High Return, Low Risk):** {len(high_return_low_risk)} strategies\n"
    if high_return_low_risk:
        for s in high_return_low_risk[:3]:
            content += f"  • {s.get('strategy_name', 'Unknown')}\n"

    content += f"\n**Aggressive (High Return, High Risk):** {len(high_return_high_risk)} strategies\n"
    content += f"\n**Conservative (Low Return, Low Risk):** {len(low_return_low_risk)} strategies\n"
    content += f"\n**Poor (Low Return, High Risk):** {len(low_return_high_risk)} strategies - avoid these\n"

    return ReportSection(title="Risk/Return Analysis", content=content)


def _generate_optimization_opportunities(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate optimization opportunities section."""
    content = "**Identified Optimization Opportunities:**\n\n"

    # Analyze for common issues
    low_win_rate = [s for s in strategies if s.get("metrics", {}).get("win_rate", 0) < 45]
    high_drawdown = [s for s in strategies if abs(s.get("metrics", {}).get("max_drawdown", 0)) > 25]
    low_trades = [s for s in strategies if s.get("metrics", {}).get("total_trades", 0) < 30]

    if low_win_rate:
        content += f"**1. Improve Win Rate ({len(low_win_rate)} strategies):**\n"
        content += "• Add additional entry filters for selectivity\n"
        content += "• Implement trend filters to avoid trading against major trends\n"
        content += "• Optimize indicator parameters\n\n"

    if high_drawdown:
        content += f"**2. Reduce Drawdown ({len(high_drawdown)} strategies):**\n"
        content += "• Implement stricter stop losses\n"
        content += "• Reduce position sizes\n"
        content += "• Add portfolio-level stop loss\n\n"

    if low_trades:
        content += f"**3. Increase Sample Size ({len(low_trades)} strategies):**\n"
        content += "• Run longer backtest periods\n"
        content += "• Trade multiple symbols\n"
        content += "• Relax entry conditions slightly\n\n"

    content += "**4. General Optimizations:**\n"
    content += "• Walk-forward analysis to validate parameters\n"
    content += "• Monte Carlo simulation for confidence intervals\n"
    content += "• Out-of-sample testing\n"

    return ReportSection(title="Optimization Opportunities", content=content)


def _generate_strategy_types_distribution(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate strategy types distribution section."""
    types = {}
    for s in strategies:
        t = s.get("type", "Unknown")
        types[t] = types.get(t, 0) + 1

    content = "**Strategy Type Distribution:**\n\n"
    for strategy_type, count in sorted(types.items(), key=lambda x: x[1], reverse=True):
        pct = (count / len(strategies)) * 100
        content += f"• {strategy_type}: {count} ({pct:.1f}%)\n"

    return ReportSection(title="Strategy Types", content=content)


def _generate_parameter_analysis(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate parameter analysis section."""
    content = "**Common Parameters Across Strategies:**\n\n"

    # Collect all parameters
    all_params = {}
    for s in strategies:
        params = s.get("parameters", {})
        for key, value in params.items():
            if key not in all_params:
                all_params[key] = []
            all_params[key].append(value)

    # Analyze each parameter
    for param, values in sorted(all_params.items()):
        if isinstance(values[0], (int, float)):
            avg_val = sum(values) / len(values)
            content += f"• **{param}**: Average = {avg_val:.2f}, Range = [{min(values)}, {max(values)}]\n"

    return ReportSection(title="Parameter Analysis", content=content)


def _generate_statistical_significance_analysis(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate statistical significance analysis."""
    content = "**Statistical Significance Assessment:**\n\n"

    total_trades = sum(s.get("metrics", {}).get("total_trades", 0) for s in strategies)
    avg_trades = total_trades / len(strategies) if strategies else 0

    content += f"• Total trades across all strategies: {total_trades}\n"
    content += f"• Average trades per strategy: {avg_trades:.0f}\n"

    if avg_trades >= 50:
        content += "• **Assessment**: Sufficient sample size for statistical confidence\n"
    elif avg_trades >= 30:
        content += "• **Assessment**: Marginal sample size - results are indicative but not conclusive\n"
    else:
        content += "• **Assessment**: Insufficient sample size - results may be due to luck\n"

    content += "\n**Recommendation**: Run Monte Carlo simulation with 1000+ iterations to establish confidence intervals.\n"

    return ReportSection(title="Statistical Significance", content=content)


def _generate_correlation_analysis(strategies: List[Dict[str, Any]]) -> ReportSection:
    """Generate correlation analysis section."""
    content = "**Strategy Correlation Analysis:**\n\n"

    # Group by type to assess diversification
    types = {}
    for s in strategies:
        t = s.get("type", "Unknown")
        if t not in types:
            types[t] = []
        types[t].append(s)

    content += f"Strategies span {len(types)} different types, providing diversification.\n\n"

    for strategy_type, strats in types.items():
        avg_return = sum(s.get("metrics", {}).get("total_return", 0) for s in strats) / len(strats)
        content += f"• **{strategy_type}**: {len(strats)} strategies, avg return {avg_return:.1f}%\n"

    content += "\n**Diversification Benefit**: Using multiple strategy types reduces correlation and smooths equity curve.\n"

    return ReportSection(title="Correlation Analysis", content=content)


def _format_report_markdown(report: Report) -> str:
    """Format report as Markdown."""
    md = f"# {report.title}\n\n"
    md += f"**Generated:** {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    md += f"**Report Type:** {report.report_type.capitalize()}\n\n"
    md += "---\n\n"

    for section in report.sections:
        md += f"## {section.title}\n\n"
        md += f"{section.content}\n\n"

        for subsection in section.subsections:
            md += f"### {subsection.title}\n\n"
            md += f"{subsection.content}\n\n"

    md += "---\n\n"
    md += f"## Summary\n\n{report.summary}\n"

    return md


def _format_report_html(report: Report) -> str:
    """Format report as HTML."""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>{report.title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
        h1 {{ color: #333; border-bottom: 3px solid #0066cc; }}
        h2 {{ color: #0066cc; margin-top: 30px; }}
        h3 {{ color: #555; }}
        .metadata {{ color: #666; font-size: 0.9em; margin-bottom: 20px; }}
        .summary {{ background: #f0f8ff; padding: 15px; border-left: 4px solid #0066cc; }}
        ul {{ margin: 10px 0; }}
        li {{ margin: 5px 0; }}
    </style>
</head>
<body>
    <h1>{report.title}</h1>
    <div class="metadata">
        <strong>Generated:</strong> {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}<br>
        <strong>Report Type:</strong> {report.report_type.capitalize()}
    </div>
"""

    for section in report.sections:
        html += f"    <h2>{section.title}</h2>\n"
        html += f"    <div>{_markdown_to_html(section.content)}</div>\n"

        for subsection in section.subsections:
            html += f"    <h3>{subsection.title}</h3>\n"
            html += f"    <div>{_markdown_to_html(subsection.content)}</div>\n"

    html += f"""    <div class="summary">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>
</body>
</html>"""

    return html


def _markdown_to_html(markdown_text: str) -> str:
    """Simple Markdown to HTML conversion."""
    html = markdown_text
    # Bold
    html = html.replace("**", "<strong>").replace("**", "</strong>")
    # Bullets
    lines = html.split("\n")
    in_list = False
    result = []
    for line in lines:
        if line.strip().startswith("•") or line.strip().startswith("-"):
            if not in_list:
                result.append("<ul>")
                in_list = True
            result.append(f"<li>{line.strip()[1:].strip()}</li>")
        else:
            if in_list:
                result.append("</ul>")
                in_list = False
            result.append(f"<p>{line}</p>" if line.strip() else "")

    if in_list:
        result.append("</ul>")

    return "\n".join(result)


def _std_dev(values: List[float]) -> float:
    """Calculate standard deviation."""
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return variance ** 0.5
