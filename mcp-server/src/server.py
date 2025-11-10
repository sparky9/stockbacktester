"""Stock Backtester MCP Server - Main server implementation."""

import asyncio
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import tool implementations
from tools.analyze import (
    analyze_strategy_tool,
    interpret_results_tool,
    select_best_strategies_tool,
    explain_indicator_tool,
)
from tools.configure import (
    configure_system_tool,
    validate_config_tool,
    optimize_parameters_tool,
    assess_risks_tool,
)
from tools.debug import (
    debug_strategy_tool,
    diagnose_performance_tool,
)
from tools.market import (
    analyze_market_tool,
    assess_market_regime_tool,
)
from tools.report import (
    generate_report_tool,
    create_executive_summary_tool,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mcp-server.log'),
        logging.StreamHandler(sys.stderr)
    ]
)
logger = logging.getLogger(__name__)


class StockBacktesterMCPServer:
    """MCP Server for Stock Backtester integration."""

    def __init__(self):
        """Initialize the MCP server."""
        self.server = Server("stock-backtester")
        self.project_root = Path(__file__).parent.parent.parent
        logger.info(f"Initialized Stock Backtester MCP Server at {self.project_root}")

        # Register tools
        self._register_tools()
        self._register_handlers()

    def _register_tools(self):
        """Register all available tools with the MCP server."""

        # Analysis tools
        self.server.list_tools_handler(self._list_analysis_tools)
        self.server.list_tools_handler(self._list_configuration_tools)
        self.server.list_tools_handler(self._list_debug_tools)
        self.server.list_tools_handler(self._list_market_tools)
        self.server.list_tools_handler(self._list_report_tools)

        logger.info("Registered all tool handlers")

    def _list_analysis_tools(self) -> List[Tool]:
        """List analysis tools."""
        return [
            Tool(
                name="analyze_strategy",
                description=(
                    "Analyzes a trading strategy and explains how it works in plain English. "
                    "Provides insights on why it works, best market conditions, and risk factors. "
                    "Input: strategy name or strategy configuration (indicators, rules, parameters). "
                    "Output: Detailed analysis including how it works, why it works, best conditions, and risks."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "strategy_name": {
                            "type": "string",
                            "description": "Name of the strategy to analyze (e.g., 'RSI Mean Reversion')"
                        },
                        "strategy_config": {
                            "type": "object",
                            "description": "Strategy configuration with indicators, rules, and parameters",
                            "properties": {
                                "indicators": {"type": "array", "items": {"type": "string"}},
                                "entry_rules": {"type": "array", "items": {"type": "string"}},
                                "exit_rules": {"type": "array", "items": {"type": "string"}},
                                "parameters": {"type": "object"}
                            }
                        }
                    },
                    "oneOf": [
                        {"required": ["strategy_name"]},
                        {"required": ["strategy_config"]}
                    ]
                }
            ),
            Tool(
                name="interpret_results",
                description=(
                    "Interprets strategy backtest results and converts metrics into actionable insights. "
                    "Provides performance grades (A+ to F), identifies strengths/weaknesses, and recommends actions. "
                    "Input: Strategy metrics (returns, Sharpe, drawdown, win rate, etc.). "
                    "Output: Grade, score breakdown, strengths, weaknesses, recommendation, action items."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "metrics": {
                            "type": "object",
                            "description": "Performance metrics from backtest",
                            "properties": {
                                "total_return": {"type": "number"},
                                "sharpe_ratio": {"type": "number"},
                                "max_drawdown": {"type": "number"},
                                "win_rate": {"type": "number"},
                                "profit_factor": {"type": "number"},
                                "total_trades": {"type": "integer"},
                                "trades_per_week": {"type": "number"}
                            },
                            "required": ["total_return", "max_drawdown", "win_rate", "total_trades"]
                        },
                        "strategy_type": {
                            "type": "string",
                            "description": "Strategy type: Trend Following, Mean Reversion, Momentum, etc.",
                            "enum": ["Trend Following", "Mean Reversion", "Momentum", "Breakout", "Volatility", "Hybrid"]
                        }
                    },
                    "required": ["metrics"]
                }
            ),
            Tool(
                name="select_best_strategies",
                description=(
                    "Ranks and selects the best performing strategies from a set of results. "
                    "Filters by criteria and sorts by performance score. "
                    "Input: List of strategy results, optional filters (min Sharpe, max drawdown, etc.). "
                    "Output: Ranked list of top strategies with scores and recommendations."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "results": {
                            "type": "array",
                            "description": "Array of strategy results",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "strategy_name": {"type": "string"},
                                    "metrics": {"type": "object"}
                                }
                            }
                        },
                        "filters": {
                            "type": "object",
                            "description": "Optional filtering criteria",
                            "properties": {
                                "min_sharpe": {"type": "number"},
                                "max_drawdown": {"type": "number"},
                                "min_trades": {"type": "integer"},
                                "min_win_rate": {"type": "number"}
                            }
                        },
                        "top_n": {
                            "type": "integer",
                            "description": "Number of top strategies to return",
                            "default": 10
                        }
                    },
                    "required": ["results"]
                }
            ),
            Tool(
                name="explain_indicator",
                description=(
                    "Provides educational explanations of technical indicators (RSI, MACD, Bollinger Bands, etc.). "
                    "Explains what it measures, how to interpret it, use cases, and limitations. "
                    "Input: Indicator name and optional detail level (beginner/intermediate/advanced). "
                    "Output: Comprehensive explanation with examples and trading applications."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "indicator": {
                            "type": "string",
                            "description": "Name of the technical indicator (e.g., 'RSI', 'MACD', 'Bollinger Bands')"
                        },
                        "detail_level": {
                            "type": "string",
                            "description": "Level of detail: beginner, intermediate, advanced",
                            "enum": ["beginner", "intermediate", "advanced"],
                            "default": "intermediate"
                        }
                    },
                    "required": ["indicator"]
                }
            )
        ]

    def _list_configuration_tools(self) -> List[Tool]:
        """List configuration tools."""
        return [
            Tool(
                name="configure_system",
                description=(
                    "Interactive wizard that generates YAML configuration files for the backtesting system. "
                    "Guides users through risk tolerance, timeframe, indicators, and strategy preferences. "
                    "Input: Preferences (risk level, timeframe, target returns, etc.). "
                    "Output: Complete YAML configuration ready to use."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "risk_tolerance": {
                            "type": "string",
                            "enum": ["Very Low", "Low", "Moderate", "High", "Very High"],
                            "description": "Risk tolerance level"
                        },
                        "timeframe": {
                            "type": "string",
                            "enum": ["intraday", "daily", "weekly"],
                            "description": "Trading timeframe"
                        },
                        "target_return": {
                            "type": "number",
                            "description": "Annual target return percentage"
                        },
                        "max_drawdown": {
                            "type": "number",
                            "description": "Maximum acceptable drawdown percentage"
                        },
                        "strategy_types": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": ["Trend Following", "Mean Reversion", "Momentum", "Breakout", "Volatility"]
                            },
                            "description": "Preferred strategy types"
                        }
                    },
                    "required": ["risk_tolerance", "timeframe"]
                }
            ),
            Tool(
                name="validate_config",
                description=(
                    "Validates configuration files for errors and provides warnings/suggestions. "
                    "Checks parameter ranges, compatibility, and best practices. "
                    "Input: Configuration object or file path. "
                    "Output: Validation results with errors, warnings, and optimization suggestions."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "config": {
                            "type": "object",
                            "description": "Configuration object to validate"
                        },
                        "config_file": {
                            "type": "string",
                            "description": "Path to YAML configuration file"
                        }
                    },
                    "oneOf": [
                        {"required": ["config"]},
                        {"required": ["config_file"]}
                    ]
                }
            ),
            Tool(
                name="optimize_parameters",
                description=(
                    "Suggests parameter tuning ranges and optimization strategies. "
                    "Analyzes current parameters and recommends improvements. "
                    "Input: Strategy configuration and current performance. "
                    "Output: Parameter optimization suggestions with expected impact."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "strategy_config": {
                            "type": "object",
                            "description": "Current strategy configuration"
                        },
                        "current_metrics": {
                            "type": "object",
                            "description": "Current performance metrics"
                        },
                        "optimization_goal": {
                            "type": "string",
                            "enum": ["sharpe", "return", "drawdown", "consistency", "trade_frequency"],
                            "description": "What to optimize for"
                        }
                    },
                    "required": ["strategy_config"]
                }
            ),
            Tool(
                name="assess_risks",
                description=(
                    "Provides plain English risk assessment for strategies and configurations. "
                    "Identifies risk factors, suggests mitigations, and recommends position sizing. "
                    "Input: Strategy or configuration to assess. "
                    "Output: Risk level, factors, mitigation strategies, position sizing recommendations."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "strategy_config": {
                            "type": "object",
                            "description": "Strategy configuration to assess"
                        },
                        "metrics": {
                            "type": "object",
                            "description": "Historical performance metrics"
                        },
                        "market_conditions": {
                            "type": "object",
                            "description": "Current market conditions"
                        }
                    },
                    "required": ["strategy_config"]
                }
            )
        ]

    def _list_debug_tools(self) -> List[Tool]:
        """List debug and diagnostic tools."""
        return [
            Tool(
                name="debug_strategy",
                description=(
                    "Diagnoses strategy performance issues and provides specific fixes. "
                    "Identifies problems like low win rate, high drawdown, insufficient trades, etc. "
                    "Provides root cause analysis and actionable solutions. "
                    "Input: Strategy configuration and performance metrics. "
                    "Output: List of issues with severity, root causes, specific fixes, and expected improvements."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "strategy": {
                            "type": "object",
                            "description": "Strategy configuration",
                            "properties": {
                                "name": {"type": "string"},
                                "indicators": {"type": "array"},
                                "rules": {"type": "object"}
                            }
                        },
                        "metrics": {
                            "type": "object",
                            "description": "Performance metrics",
                            "required": ["total_return", "max_drawdown", "win_rate", "total_trades", "trades_per_week"]
                        }
                    },
                    "required": ["strategy", "metrics"]
                }
            ),
            Tool(
                name="diagnose_performance",
                description=(
                    "Comprehensive performance diagnostics comparing strategy to benchmarks. "
                    "Analyzes returns, risk-adjusted performance, consistency, and trade efficiency. "
                    "Input: Strategy metrics and optional benchmark data. "
                    "Output: Detailed diagnostic report with comparisons and improvement areas."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "metrics": {
                            "type": "object",
                            "description": "Strategy performance metrics"
                        },
                        "strategy_type": {
                            "type": "string",
                            "description": "Strategy type for benchmarking"
                        },
                        "benchmark": {
                            "type": "object",
                            "description": "Optional benchmark metrics to compare against"
                        }
                    },
                    "required": ["metrics"]
                }
            )
        ]

    def _list_market_tools(self) -> List[Tool]:
        """List market analysis tools."""
        return [
            Tool(
                name="analyze_market",
                description=(
                    "Analyzes market conditions and classifies the current regime. "
                    "Identifies trend direction, strength, volatility, support/resistance levels. "
                    "Provides strategy recommendations based on regime. "
                    "Input: Symbol and optional timeframe. "
                    "Output: Market regime, trend strength, indicators, strategy recommendations, position sizing advice."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "Stock symbol (e.g., 'AAPL', 'SPY')"
                        },
                        "timeframe": {
                            "type": "string",
                            "enum": ["intraday", "daily", "weekly"],
                            "default": "daily",
                            "description": "Analysis timeframe"
                        },
                        "lookback_days": {
                            "type": "integer",
                            "default": 252,
                            "description": "Number of days to analyze"
                        }
                    },
                    "required": ["symbol"]
                }
            ),
            Tool(
                name="assess_market_regime",
                description=(
                    "Quick market regime assessment without full analysis. "
                    "Classifies regime as: Strong Uptrend, Uptrend, Range-Bound, Choppy, Downtrend, etc. "
                    "Input: Symbol and timeframe. "
                    "Output: Regime classification and brief explanation."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "symbol": {
                            "type": "string",
                            "description": "Stock symbol"
                        },
                        "timeframe": {
                            "type": "string",
                            "enum": ["intraday", "daily", "weekly"],
                            "default": "daily"
                        }
                    },
                    "required": ["symbol"]
                }
            )
        ]

    def _list_report_tools(self) -> List[Tool]:
        """List report generation tools."""
        return [
            Tool(
                name="generate_report",
                description=(
                    "Generates formatted reports in multiple formats (Markdown, HTML, JSON). "
                    "Report types: Executive (for stakeholders), Detailed (for analysts), Technical (for researchers). "
                    "Input: Results data, report type, format. "
                    "Output: Formatted report with sections, charts, and summaries."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "data": {
                            "type": "object",
                            "description": "Strategy results and analysis data"
                        },
                        "report_type": {
                            "type": "string",
                            "enum": ["executive", "detailed", "technical"],
                            "description": "Type of report to generate"
                        },
                        "format": {
                            "type": "string",
                            "enum": ["markdown", "html", "json"],
                            "default": "markdown",
                            "description": "Output format"
                        },
                        "include_charts": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include chart references"
                        }
                    },
                    "required": ["data", "report_type"]
                }
            ),
            Tool(
                name="create_executive_summary",
                description=(
                    "Creates concise executive summary of strategy performance for stakeholders. "
                    "Includes overall grade, key findings, top strategies, recommendations, and next steps. "
                    "Input: Strategy results (single or multiple strategies). "
                    "Output: Executive summary with grade, findings, recommendations, risk summary."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "results": {
                            "type": "array",
                            "description": "Array of strategy results",
                            "items": {
                                "type": "object"
                            }
                        },
                        "context": {
                            "type": "string",
                            "description": "Additional context (e.g., portfolio goals, constraints)"
                        }
                    },
                    "required": ["results"]
                }
            )
        ]

    def _register_handlers(self):
        """Register tool execution handlers."""

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool execution requests."""
            logger.info(f"Executing tool: {name}")
            logger.debug(f"Arguments: {json.dumps(arguments, indent=2)}")

            try:
                # Route to appropriate tool handler
                if name == "analyze_strategy":
                    result = await analyze_strategy_tool(arguments)
                elif name == "interpret_results":
                    result = await interpret_results_tool(arguments)
                elif name == "select_best_strategies":
                    result = await select_best_strategies_tool(arguments)
                elif name == "explain_indicator":
                    result = await explain_indicator_tool(arguments)
                elif name == "configure_system":
                    result = await configure_system_tool(arguments, self.project_root)
                elif name == "validate_config":
                    result = await validate_config_tool(arguments, self.project_root)
                elif name == "optimize_parameters":
                    result = await optimize_parameters_tool(arguments)
                elif name == "assess_risks":
                    result = await assess_risks_tool(arguments)
                elif name == "debug_strategy":
                    result = await debug_strategy_tool(arguments)
                elif name == "diagnose_performance":
                    result = await diagnose_performance_tool(arguments)
                elif name == "analyze_market":
                    result = await analyze_market_tool(arguments)
                elif name == "assess_market_regime":
                    result = await assess_market_regime_tool(arguments)
                elif name == "generate_report":
                    result = await generate_report_tool(arguments)
                elif name == "create_executive_summary":
                    result = await create_executive_summary_tool(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")

                logger.info(f"Tool {name} executed successfully")
                return [TextContent(type="text", text=json.dumps(result, indent=2))]

            except Exception as e:
                logger.error(f"Error executing tool {name}: {str(e)}", exc_info=True)
                error_response = {
                    "error": str(e),
                    "tool": name,
                    "message": f"Failed to execute {name}. Please check the arguments and try again."
                }
                return [TextContent(type="text", text=json.dumps(error_response, indent=2))]

    async def run(self):
        """Run the MCP server."""
        logger.info("Starting Stock Backtester MCP Server...")
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(read_stream, write_stream, self.server.create_initialization_options())


def main():
    """Main entry point."""
    server = StockBacktesterMCPServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
