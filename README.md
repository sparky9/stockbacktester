# Enhanced Stock Analyzer

Enhanced Stock Analyzer is a complete trading strategy research environment that ships with three primary experiences: a desktop GUI, a Streamlit web app, and a command line toolkit. The project can generate thousands of rule-based strategies, backtest them against historical data, and surface the best candidates with detailed diagnostics.

This repository contains the full codebase plus the documentation package that accompanies the Enhanced Stock Analyzer engagement. Highlights include detailed deployment guides, configuration presets, troubleshooting playbooks, and final deliverable summaries.

## Feature Highlights

- Automated strategy generation across 18+ technical indicators and multiple rule templates
- Backtesting engine with configurable risk controls and rich performance analytics
- Multiple user interfaces (PyQt5 GUI, Streamlit web app, CLI utilities)
- Export support for CSV, Excel, JSON, and HTML reporting
- Optional standalone executables for zero-dependency distribution

## Quick Start

Clone the repository and choose the interface that fits your workflow.

```bash
git clone https://github.com/sparky9/stockbacktester.git
cd stockbacktester
python -m venv .venv
.venv\Scripts\activate    # PowerShell on Windows
pip install -r requirements_intraday.txt
```

### Streamlit Web App

```bash
pip install streamlit plotly pandas yfinance PyYAML openpyxl
streamlit run streamlit_app.py
```

### Desktop GUI (PyQt5)

```bash
pip install -r requirements_intraday.txt
python intraday_gui.py
```

### Command Line Toolkit

```bash
python enhanced_stock_analyzer_cli.py AAPL 2023-01-01 2023-12-31 --strategies 250
python analyze_strategy_failures.py results/latest_run.csv
```

### Build Executables

```bash
pip install pyinstaller
python build_executable.py --onefile --platform auto
```

## Repository Guide

- `enhanced_stock_analyzer_cli.py` and `intraday_trading_system.py` implement the automated research and intraday execution flows
- `streamlit_app.py` and `intraday_gui.py` host the web and desktop interfaces
- `config_*.yaml` files capture ready-to-use presets for conservative, aggressive, and weekly optimization scenarios
- `advanced_stock_analyzer_enhanced.py`, `enhanced_rule_generator.py`, and related helpers power strategy generation, diagnostics, and optimization
- Documentation PDFs and markdown files cover installation, deployment, troubleshooting, and final deliverable summaries

## Documentation Bundle

The documentation package in the project root provides:

- `INSTALLATION_INSTRUCTIONS.*` for environment setup and dependency guidance
- `DEPLOYMENT_GUIDE.*`, `IMPLEMENTATION_GUIDE.*`, and `DEPLOYMENT_CHECKLIST.*` for operations teams
- `SOLUTION_SUMMARY.*`, `FINAL_DELIVERABLES_SUMMARY.*`, and `OPTIMIZATION_RESULTS_SUMMARY.*` for executive stakeholders
- `README_ENHANCED_SYSTEM.md`, `README_EXECUTABLE.md`, and `README_weekly_optimization.md` for scenario-specific walkthroughs

## Testing

Run the targeted regression suites before shipping changes:

```bash
python -m pytest test_complete_system.py
python -m pytest test_enhanced_system.py
```

You can also execute `quick_diagnosis.py` to validate data sources and configuration integrity for fast troubleshooting.

## Support and Troubleshooting

- Review `ROOT_CAUSE_ANALYSIS.*` and `analysis_current_limitations.*` for known limitations and recommended mitigations
- Use `diagnostics.py` to generate system health reports when an analysis run fails or underperforms
- `quick_start_intraday.py` bootstraps a minimal intraday environment to confirm real-time data connectivity

## Contributing

1. Create a feature branch from `main`
2. Update or add configuration presets and documentation as needed
3. Run the regression tests and linting relevant to the components you touched
4. Open a pull request summarizing scope, datasets touched, and test coverage

For roadmap discussions or feature requests, open an issue describing the scenario you want to support and the metrics you plan to optimize.
