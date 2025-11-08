
#!/bin/bash

# Weekly Trading Optimization Test Suite
# Tests the enhanced system with multiple TSX stocks and generates comprehensive reports

echo "🚀 Starting Weekly Trading Optimization Test Suite"
echo "=================================================="

# Configuration
CONFIG_FILE="config_weekly_optimized.yaml"
RESULTS_DIR="weekly_test_results"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Create results directory
mkdir -p "$RESULTS_DIR"

# High SCTR TSX stocks for testing
TSX_STOCKS=(
    "APM.TO"    # Agnico Eagle Mines
    "SHOP.TO"   # Shopify
    "CNR.TO"    # Canadian National Railway
    "RY.TO"     # Royal Bank of Canada
    "TDB.TO"    # TD Bank
    "ENB.TO"    # Enbridge
    "SU.TO"     # Suncor Energy
    "CNQ.TO"    # Canadian Natural Resources
    "CP.TO"     # Canadian Pacific Railway
    "WCN.TO"    # Waste Connections
)

echo "📊 Testing with ${#TSX_STOCKS[@]} TSX stocks"
echo "📁 Results will be saved to: $RESULTS_DIR"
echo ""

# Function to run analysis for a single stock
run_stock_analysis() {
    local stock=$1
    local output_file="$RESULTS_DIR/${stock}_${TIMESTAMP}.json"
    local log_file="$RESULTS_DIR/${stock}_${TIMESTAMP}.log"
    
    echo "🔍 Analyzing $stock..."
    
    # Run the enhanced analyzer
    python3 enhanced_stock_analyzer_cli.py \
        --ticker "$stock" \
        --config "$CONFIG_FILE" \
        --start-date "2023-01-01" \
        --end-date "2024-12-31" \
        --output-format json \
        --output-file "$output_file" \
        --parallel \
        --max-workers 4 \
        > "$log_file" 2>&1
    
    local exit_code=$?
    
    if [ $exit_code -eq 0 ]; then
        echo "✅ $stock analysis completed successfully"
        
        # Run failure analysis if results exist
        if [ -f "$output_file" ]; then
            echo "📊 Running failure analysis for $stock..."
            python3 analyze_strategy_failures.py "$output_file" "$CONFIG_FILE" > /dev/null 2>&1
        fi
    else
        echo "❌ $stock analysis failed (exit code: $exit_code)"
    fi
    
    return $exit_code
}

# Function to generate summary report
generate_summary_report() {
    local summary_file="$RESULTS_DIR/weekly_optimization_summary_${TIMESTAMP}.html"
    
    echo "📋 Generating summary report..."
    
    python3 << EOF
import json
import glob
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import os

# Find all result files
result_files = glob.glob("$RESULTS_DIR/*_${TIMESTAMP}.json")
summary_data = []

for file in result_files:
    try:
        with open(file, 'r') as f:
            data = json.load(f)
        
        ticker = data.get('ticker', 'Unknown')
        total_strategies = data.get('total_strategies', 0)
        successful_backtests = data.get('successful_backtests', 0)
        filtered_results = data.get('filtered_results', 0)
        
        # Calculate weekly frequency from top strategies
        weekly_capable = 0
        avg_trades_per_week = 0
        
        if data.get('results'):
            for result in data['results'][:10]:  # Top 10 strategies
                metrics = result.get('metrics', {})
                total_trades = metrics.get('total_trades', 0)
                holding_period = metrics.get('avg_holding_period', 0)
                
                if total_trades > 0 and holding_period > 0:
                    # Estimate trades per week
                    trades_per_week = 5 / max(holding_period, 1) * total_trades / 252
                    avg_trades_per_week += trades_per_week
                    
                    if trades_per_week >= 1:
                        weekly_capable += 1
            
            avg_trades_per_week /= min(len(data['results']), 10)
        
        summary_data.append({
            'Ticker': ticker,
            'Total_Strategies': total_strategies,
            'Successful_Backtests': successful_backtests,
            'Passed_Filters': filtered_results,
            'Success_Rate': f"{filtered_results/total_strategies*100:.1f}%" if total_strategies > 0 else "0%",
            'Weekly_Capable_Strategies': weekly_capable,
            'Avg_Trades_Per_Week': f"{avg_trades_per_week:.2f}",
            'Best_Return': f"{data['results'][0]['metrics']['total_return']:.2f}%" if data.get('results') else "N/A"
        })
        
    except Exception as e:
        print(f"Error processing {file}: {e}")

# Create summary DataFrame
df = pd.DataFrame(summary_data)

# Create visualizations
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=['Success Rates by Stock', 'Weekly Capable Strategies', 'Strategy Generation', 'Best Returns'],
    specs=[[{"type": "bar"}, {"type": "bar"}],
           [{"type": "bar"}, {"type": "bar"}]]
)

if not df.empty:
    # Success rates
    fig.add_trace(
        go.Bar(x=df['Ticker'], y=[float(x.rstrip('%')) for x in df['Success_Rate']], 
               name='Success Rate %', marker_color='green'),
        row=1, col=1
    )
    
    # Weekly capable strategies
    fig.add_trace(
        go.Bar(x=df['Ticker'], y=df['Weekly_Capable_Strategies'], 
               name='Weekly Capable', marker_color='blue'),
        row=1, col=2
    )
    
    # Strategy generation
    fig.add_trace(
        go.Bar(x=df['Ticker'], y=df['Total_Strategies'], 
               name='Total Generated', marker_color='orange'),
        row=2, col=1
    )
    
    # Best returns
    returns = [float(x.rstrip('%')) if x != 'N/A' else 0 for x in df['Best_Return']]
    fig.add_trace(
        go.Bar(x=df['Ticker'], y=returns, 
               name='Best Return %', marker_color='purple'),
        row=2, col=2
    )

fig.update_layout(height=800, title_text="Weekly Trading Optimization Summary", showlegend=False)

# Generate HTML report
html_content = f'''
<!DOCTYPE html>
<html>
<head>
    <title>Weekly Trading Optimization Summary</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .summary {{ background: #f0f8ff; padding: 15px; margin: 15px 0; border-radius: 8px; }}
        .success {{ background: #d4edda; padding: 10px; margin: 10px 0; border-radius: 5px; }}
        .warning {{ background: #fff3cd; padding: 10px; margin: 10px 0; border-radius: 5px; }}
        .error {{ background: #f8d7da; padding: 10px; margin: 10px 0; border-radius: 5px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #f2f2f2; font-weight: bold; }}
        .metric {{ display: inline-block; margin: 10px; padding: 15px; background: #f8f9fa; border-radius: 5px; text-align: center; }}
    </style>
</head>
<body>
    <h1>📈 Weekly Trading Optimization Summary</h1>
    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p><strong>Test Configuration:</strong> {CONFIG_FILE}</p>
    
    <div class="summary">
        <h2>🎯 Overall Results</h2>
        <div class="metric">
            <h3>{len(df)}</h3>
            <p>Stocks Tested</p>
        </div>
        <div class="metric">
            <h3>{df['Total_Strategies'].sum() if not df.empty else 0}</h3>
            <p>Total Strategies</p>
        </div>
        <div class="metric">
            <h3>{df['Passed_Filters'].sum() if not df.empty else 0}</h3>
            <p>Strategies Passed</p>
        </div>
        <div class="metric">
            <h3>{df['Weekly_Capable_Strategies'].sum() if not df.empty else 0}</h3>
            <p>Weekly Capable</p>
        </div>
    </div>
    
    <h2>📊 Detailed Results by Stock</h2>
    {df.to_html(index=False, classes='table') if not df.empty else '<p>No data available</p>'}
    
    <h2>📈 Performance Charts</h2>
    <div id="plotly-div"></div>
    
    <h2>🔍 Analysis Summary</h2>
'''

# Add analysis summary
total_stocks = len(df)
successful_stocks = len(df[df['Passed_Filters'] > 0]) if not df.empty else 0
weekly_capable_stocks = len(df[df['Weekly_Capable_Strategies'] > 0]) if not df.empty else 0

if successful_stocks > 0:
    html_content += f'<div class="success">✅ {successful_stocks}/{total_stocks} stocks generated successful strategies</div>'
else:
    html_content += f'<div class="error">❌ No stocks generated successful strategies - filters may be too restrictive</div>'

if weekly_capable_stocks > 0:
    html_content += f'<div class="success">✅ {weekly_capable_stocks}/{total_stocks} stocks have weekly-capable strategies</div>'
else:
    html_content += f'<div class="warning">⚠️ No stocks have weekly-capable strategies - consider optimizing for higher frequency</div>'

html_content += f'''
    <h2>💡 Recommendations</h2>
    <div class="summary">
        <h3>Next Steps:</h3>
        <ul>
            <li>Review individual stock failure analysis reports</li>
            <li>Consider adjusting performance filters if success rates are low</li>
            <li>Focus on stocks with weekly-capable strategies for implementation</li>
            <li>Test with different time periods to validate consistency</li>
        </ul>
    </div>
    
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <script>
        var plotlyData = {fig.to_json()};
        Plotly.newPlot('plotly-div', plotlyData.data, plotlyData.layout);
    </script>
</body>
</html>
'''

# Save summary report
with open("$summary_file", 'w') as f:
    f.write(html_content)

print(f"Summary report saved to: $summary_file")
EOF
}

# Main execution
echo "🔧 Checking dependencies..."

# Check if required files exist
if [ ! -f "$CONFIG_FILE" ]; then
    echo "❌ Configuration file $CONFIG_FILE not found!"
    exit 1
fi

if [ ! -f "enhanced_stock_analyzer_cli.py" ]; then
    echo "❌ Enhanced stock analyzer not found!"
    exit 1
fi

if [ ! -f "analyze_strategy_failures.py" ]; then
    echo "❌ Failure analyzer not found!"
    exit 1
fi

echo "✅ All dependencies found"
echo ""

# Run analysis for each stock
successful_analyses=0
failed_analyses=0

for stock in "${TSX_STOCKS[@]}"; do
    if run_stock_analysis "$stock"; then
        ((successful_analyses++))
    else
        ((failed_analyses++))
    fi
    echo ""
done

echo "📊 Analysis Summary:"
echo "==================="
echo "✅ Successful analyses: $successful_analyses"
echo "❌ Failed analyses: $failed_analyses"
echo ""

# Generate summary report
generate_summary_report

echo "🎉 Weekly optimization test suite completed!"
echo "📁 Check the $RESULTS_DIR directory for detailed results"
echo ""
echo "📋 Key files generated:"
echo "  - Individual stock results: ${RESULTS_DIR}/*_${TIMESTAMP}.json"
echo "  - Failure analysis reports: failure_analysis_*.html"
echo "  - Summary report: ${RESULTS_DIR}/weekly_optimization_summary_${TIMESTAMP}.html"
EOF

chmod +x run_weekly_optimization_tests.sh
