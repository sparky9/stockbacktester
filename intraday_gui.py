
#!/usr/bin/env python3
"""
Intraday Trading System GUI

PyQt6-based GUI for the intraday trading system with timeframe selection,
real-time analysis, and comprehensive visualization.

Author: AI Assistant
Date: September 2025
"""

import sys
import os
sys.path.append('/home/ubuntu')
sys.path.append('/home/ubuntu/data_sources')

from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QGridLayout, QLabel, QLineEdit, 
                            QPushButton, QComboBox, QTextEdit, QProgressBar,
                            QTabWidget, QTableWidget, QTableWidgetItem,
                            QSplitter, QGroupBox, QCheckBox, QSpinBox,
                            QDateEdit, QMessageBox, QFileDialog, QScrollArea)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QDate
from PyQt6.QtGui import QFont, QPixmap, QPalette, QColor
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import warnings
from typing import Dict, List, Any, Optional, Tuple

# Import our trading system
from intraday_trading_system import IntradayTradingSystem

warnings.filterwarnings('ignore')

class AnalysisWorker(QThread):
    """Worker thread for running analysis without blocking GUI"""
    
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    analysis_completed = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, trading_system, symbols, timeframe, start_date, end_date, analysis_type='single'):
        super().__init__()
        self.trading_system = trading_system
        self.symbols = symbols if isinstance(symbols, list) else [symbols]
        self.timeframe = timeframe
        self.start_date = start_date
        self.end_date = end_date
        self.analysis_type = analysis_type
        
    def run(self):
        try:
            if self.analysis_type == 'single' and len(self.symbols) == 1:
                self.status_updated.emit(f"Analyzing {self.symbols[0]}...")
                result = self.trading_system.analyze_symbol(
                    symbol=self.symbols[0],
                    timeframe=self.timeframe,
                    start_date=self.start_date,
                    end_date=self.end_date
                )
                self.progress_updated.emit(100)
                self.analysis_completed.emit(result)
                
            elif self.analysis_type == 'portfolio':
                self.status_updated.emit(f"Analyzing portfolio of {len(self.symbols)} symbols...")
                result = self.trading_system.analyze_portfolio(
                    symbols=self.symbols,
                    timeframe=self.timeframe,
                    start_date=self.start_date,
                    end_date=self.end_date
                )
                self.progress_updated.emit(100)
                self.analysis_completed.emit(result)
                
        except Exception as e:
            self.error_occurred.emit(str(e))

class IntradayTradingGUI(QMainWindow):
    """Main GUI application for intraday trading system"""
    
    def __init__(self):
        super().__init__()
        self.trading_system = IntradayTradingSystem()
        self.current_results = {}
        self.analysis_worker = None
        
        self.init_ui()
        self.setup_styles()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Intraday Trading System - Advanced Analysis")
        self.setGeometry(100, 100, 1400, 900)
        
        # Create central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Create main splitter
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(main_splitter)
        
        # Left panel for controls
        left_panel = self.create_control_panel()
        main_splitter.addWidget(left_panel)
        
        # Right panel for results
        right_panel = self.create_results_panel()
        main_splitter.addWidget(right_panel)
        
        # Set splitter proportions
        main_splitter.setSizes([400, 1000])
        
        # Status bar
        self.statusBar().showMessage("Ready - Select symbols and timeframe to begin analysis")
        
    def create_control_panel(self) -> QWidget:
        """Create the left control panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Analysis Configuration Group
        config_group = QGroupBox("Analysis Configuration")
        config_layout = QGridLayout(config_group)
        
        # Symbol input
        config_layout.addWidget(QLabel("Symbols:"), 0, 0)
        self.symbol_input = QLineEdit()
        self.symbol_input.setPlaceholderText("e.g., SHOP.TO, CNR.TO, RY.TO")
        self.symbol_input.setText("SHOP.TO, CNR.TO, RY.TO, TD.TO, WEED.TO")
        config_layout.addWidget(self.symbol_input, 0, 1)
        
        # Timeframe selection
        config_layout.addWidget(QLabel("Timeframe:"), 1, 0)
        self.timeframe_combo = QComboBox()
        self.timeframe_combo.addItems(['1m', '5m', '15m', '30m', '1h'])
        self.timeframe_combo.setCurrentText('15m')
        config_layout.addWidget(self.timeframe_combo, 1, 1)
        
        # Date range
        config_layout.addWidget(QLabel("Start Date:"), 2, 0)
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-14))
        self.start_date.setCalendarPopup(True)
        config_layout.addWidget(self.start_date, 2, 1)
        
        config_layout.addWidget(QLabel("End Date:"), 3, 0)
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        config_layout.addWidget(self.end_date, 3, 1)
        
        # Analysis options
        self.generate_strategies_cb = QCheckBox("Generate Trading Strategies")
        self.generate_strategies_cb.setChecked(True)
        config_layout.addWidget(self.generate_strategies_cb, 4, 0, 1, 2)
        
        self.export_results_cb = QCheckBox("Auto-export Results")
        self.export_results_cb.setChecked(True)
        config_layout.addWidget(self.export_results_cb, 5, 0, 1, 2)
        
        layout.addWidget(config_group)
        
        # Analysis Buttons Group
        buttons_group = QGroupBox("Analysis Actions")
        buttons_layout = QVBoxLayout(buttons_group)
        
        self.analyze_single_btn = QPushButton("Analyze Single Symbol")
        self.analyze_single_btn.clicked.connect(self.analyze_single_symbol)
        buttons_layout.addWidget(self.analyze_single_btn)
        
        self.analyze_portfolio_btn = QPushButton("Analyze Portfolio")
        self.analyze_portfolio_btn.clicked.connect(self.analyze_portfolio)
        buttons_layout.addWidget(self.analyze_portfolio_btn)
        
        self.clear_results_btn = QPushButton("Clear Results")
        self.clear_results_btn.clicked.connect(self.clear_results)
        buttons_layout.addWidget(self.clear_results_btn)
        
        layout.addWidget(buttons_group)
        
        # Progress Group
        progress_group = QGroupBox("Analysis Progress")
        progress_layout = QVBoxLayout(progress_group)
        
        self.progress_bar = QProgressBar()
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Ready")
        progress_layout.addWidget(self.status_label)
        
        layout.addWidget(progress_group)
        
        # System Status Group
        status_group = QGroupBox("System Status")
        status_layout = QVBoxLayout(status_group)
        
        self.system_status_text = QTextEdit()
        self.system_status_text.setMaximumHeight(150)
        self.system_status_text.setReadOnly(True)
        status_layout.addWidget(self.system_status_text)
        
        self.refresh_status_btn = QPushButton("Refresh Status")
        self.refresh_status_btn.clicked.connect(self.refresh_system_status)
        status_layout.addWidget(self.refresh_status_btn)
        
        layout.addWidget(status_group)
        
        # Export Group
        export_group = QGroupBox("Export Options")
        export_layout = QVBoxLayout(export_group)
        
        self.export_data_btn = QPushButton("Export Data to CSV")
        self.export_data_btn.clicked.connect(self.export_data)
        export_layout.addWidget(self.export_data_btn)
        
        self.export_charts_btn = QPushButton("Export Charts to HTML")
        self.export_charts_btn.clicked.connect(self.export_charts)
        export_layout.addWidget(self.export_charts_btn)
        
        self.export_summary_btn = QPushButton("Export Summary Report")
        self.export_summary_btn.clicked.connect(self.export_summary)
        export_layout.addWidget(self.export_summary_btn)
        
        layout.addWidget(export_group)
        
        # Add stretch to push everything to top
        layout.addStretch()
        
        # Initialize system status
        self.refresh_system_status()
        
        return panel
    
    def create_results_panel(self) -> QWidget:
        """Create the right results panel"""
        # Create tab widget for different result views
        self.results_tabs = QTabWidget()
        
        # Summary tab
        self.summary_tab = self.create_summary_tab()
        self.results_tabs.addTab(self.summary_tab, "Summary")
        
        # Opportunities tab
        self.opportunities_tab = self.create_opportunities_tab()
        self.results_tabs.addTab(self.opportunities_tab, "Opportunities")
        
        # Strategies tab
        self.strategies_tab = self.create_strategies_tab()
        self.results_tabs.addTab(self.strategies_tab, "Strategies")
        
        # Charts tab
        self.charts_tab = self.create_charts_tab()
        self.results_tabs.addTab(self.charts_tab, "Charts")
        
        # Data tab
        self.data_tab = self.create_data_tab()
        self.results_tabs.addTab(self.data_tab, "Raw Data")
        
        return self.results_tabs
    
    def create_summary_tab(self) -> QWidget:
        """Create summary results tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Summary text area
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.summary_text.setFont(QFont("Consolas", 10))
        layout.addWidget(self.summary_text)
        
        return widget
    
    def create_opportunities_tab(self) -> QWidget:
        """Create opportunities tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Opportunities table
        self.opportunities_table = QTableWidget()
        self.opportunities_table.setColumnCount(6)
        self.opportunities_table.setHorizontalHeaderLabels([
            "Symbol", "Type", "Signal", "Confidence", "Description", "Timeframe"
        ])
        layout.addWidget(self.opportunities_table)
        
        return widget
    
    def create_strategies_tab(self) -> QWidget:
        """Create strategies tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Strategies table
        self.strategies_table = QTableWidget()
        self.strategies_table.setColumnCount(8)
        self.strategies_table.setHorizontalHeaderLabels([
            "Symbol", "Rules", "Total Return", "Win Rate", "Profit Factor", 
            "Max Drawdown", "Sharpe Ratio", "Total Trades"
        ])
        layout.addWidget(self.strategies_table)
        
        return widget
    
    def create_charts_tab(self) -> QWidget:
        """Create charts tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Chart display area
        self.chart_display = QTextEdit()
        self.chart_display.setReadOnly(True)
        self.chart_display.setText("Charts will be displayed here after analysis.\nUse 'Export Charts to HTML' to view interactive charts.")
        layout.addWidget(self.chart_display)
        
        return widget
    
    def create_data_tab(self) -> QWidget:
        """Create raw data tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Data table
        self.data_table = QTableWidget()
        layout.addWidget(self.data_table)
        
        return widget
    
    def setup_styles(self):
        """Setup GUI styles"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f0f0;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                font-size: 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QComboBox, QLineEdit, QDateEdit {
                padding: 5px;
                border: 1px solid #ddd;
                border-radius: 3px;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                background-color: white;
            }
            QTabWidget::pane {
                border: 1px solid #cccccc;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
                color: white;
            }
        """)
    
    def get_symbols_list(self) -> List[str]:
        """Get list of symbols from input"""
        symbols_text = self.symbol_input.text().strip()
        if not symbols_text:
            return []
        
        symbols = [s.strip().upper() for s in symbols_text.split(',')]
        return [s for s in symbols if s]  # Remove empty strings
    
    def get_date_range(self) -> Tuple[str, str]:
        """Get date range from inputs"""
        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")
        return start, end
    
    def analyze_single_symbol(self):
        """Analyze single symbol"""
        symbols = self.get_symbols_list()
        if not symbols:
            QMessageBox.warning(self, "Warning", "Please enter at least one symbol")
            return
        
        if len(symbols) > 1:
            QMessageBox.information(self, "Info", f"Analyzing first symbol: {symbols[0]}")
        
        self.start_analysis([symbols[0]], 'single')
    
    def analyze_portfolio(self):
        """Analyze portfolio of symbols"""
        symbols = self.get_symbols_list()
        if not symbols:
            QMessageBox.warning(self, "Warning", "Please enter at least one symbol")
            return
        
        if len(symbols) > 10:
            reply = QMessageBox.question(
                self, "Confirm", 
                f"You've entered {len(symbols)} symbols. This may take a while. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        self.start_analysis(symbols, 'portfolio')
    
    def start_analysis(self, symbols: List[str], analysis_type: str):
        """Start analysis in worker thread"""
        if self.analysis_worker and self.analysis_worker.isRunning():
            QMessageBox.warning(self, "Warning", "Analysis already in progress")
            return
        
        # Disable buttons during analysis
        self.analyze_single_btn.setEnabled(False)
        self.analyze_portfolio_btn.setEnabled(False)
        
        # Reset progress
        self.progress_bar.setValue(0)
        
        # Get parameters
        timeframe = self.timeframe_combo.currentText()
        start_date, end_date = self.get_date_range()
        
        # Create and start worker
        self.analysis_worker = AnalysisWorker(
            self.trading_system, symbols, timeframe, start_date, end_date, analysis_type
        )
        
        # Connect signals
        self.analysis_worker.progress_updated.connect(self.progress_bar.setValue)
        self.analysis_worker.status_updated.connect(self.status_label.setText)
        self.analysis_worker.analysis_completed.connect(self.on_analysis_completed)
        self.analysis_worker.error_occurred.connect(self.on_analysis_error)
        self.analysis_worker.finished.connect(self.on_analysis_finished)
        
        # Start analysis
        self.analysis_worker.start()
        self.statusBar().showMessage("Analysis in progress...")
    
    def on_analysis_completed(self, results: Dict[str, Any]):
        """Handle completed analysis"""
        self.current_results = results
        self.update_results_display()
        
        if self.export_results_cb.isChecked():
            self.trading_system.export_results()
        
        self.statusBar().showMessage("Analysis completed successfully")
    
    def on_analysis_error(self, error_message: str):
        """Handle analysis error"""
        QMessageBox.critical(self, "Analysis Error", f"Analysis failed:\n{error_message}")
        self.statusBar().showMessage("Analysis failed")
    
    def on_analysis_finished(self):
        """Handle analysis thread finished"""
        # Re-enable buttons
        self.analyze_single_btn.setEnabled(True)
        self.analyze_portfolio_btn.setEnabled(True)
        
        # Reset progress
        self.progress_bar.setValue(0)
        self.status_label.setText("Ready")
    
    def update_results_display(self):
        """Update all result displays"""
        if not self.current_results:
            return
        
        # Update summary
        self.update_summary_display()
        
        # Update opportunities
        self.update_opportunities_display()
        
        # Update strategies
        self.update_strategies_display()
        
        # Update data display
        self.update_data_display()
    
    def update_summary_display(self):
        """Update summary tab"""
        if not self.current_results:
            return
        
        summary_text = ""
        
        if 'portfolio_summary' in self.current_results:
            # Portfolio analysis
            summary = self.current_results['portfolio_summary']
            summary_text += "=== PORTFOLIO ANALYSIS SUMMARY ===\n\n"
            summary_text += f"Total Symbols: {summary['total_symbols']}\n"
            summary_text += f"Successful Analyses: {summary['successful_analyses']}\n"
            summary_text += f"Failed Analyses: {summary['failed_analyses']}\n"
            summary_text += f"Total Strategies Generated: {summary['total_strategies']}\n"
            summary_text += f"Total Opportunities Found: {summary['total_opportunities']}\n"
            summary_text += f"Avg Strategies per Symbol: {summary['avg_strategies_per_symbol']:.1f}\n"
            summary_text += f"Avg Opportunities per Symbol: {summary['avg_opportunities_per_symbol']:.1f}\n\n"
            
            # Individual symbol summaries
            for symbol, result in self.current_results['individual_results'].items():
                if result['status'] == 'success':
                    summary_text += f"--- {symbol} ---\n"
                    summary_text += f"Data Points: {result['data_points']}\n"
                    summary_text += f"Data Source: {result['data_source']}\n"
                    summary_text += f"Strategies: {len(result.get('strategies', []))}\n"
                    summary_text += f"Opportunities: {len(result.get('opportunities', []))}\n"
                    
                    if result.get('summary_stats'):
                        stats = result['summary_stats']
                        if 'price_stats' in stats:
                            ps = stats['price_stats']
                            summary_text += f"Current Price: ${ps.get('current_price', 0):.2f}\n"
                            summary_text += f"Price Change: {ps.get('price_change_pct', 0):.2f}%\n"
                            summary_text += f"Volatility: {ps.get('volatility', 0):.2f}%\n"
                    summary_text += "\n"
        else:
            # Single symbol analysis
            symbol = self.current_results.get('symbol', 'Unknown')
            summary_text += f"=== {symbol} ANALYSIS SUMMARY ===\n\n"
            
            if self.current_results['status'] == 'success':
                summary_text += f"Status: Success\n"
                summary_text += f"Data Points: {self.current_results['data_points']}\n"
                summary_text += f"Data Source: {self.current_results['data_source']}\n"
                summary_text += f"Timeframe: {self.current_results['timeframe']}\n"
                summary_text += f"Date Range: {self.current_results['start_date']} to {self.current_results['end_date']}\n"
                summary_text += f"Strategies Generated: {len(self.current_results.get('strategies', []))}\n"
                summary_text += f"Opportunities Found: {len(self.current_results.get('opportunities', []))}\n\n"
                
                if self.current_results.get('summary_stats'):
                    stats = self.current_results['summary_stats']
                    if 'price_stats' in stats:
                        ps = stats['price_stats']
                        summary_text += "PRICE STATISTICS:\n"
                        summary_text += f"Current Price: ${ps.get('current_price', 0):.2f}\n"
                        summary_text += f"Price Change: {ps.get('price_change_pct', 0):.2f}%\n"
                        summary_text += f"High: ${ps.get('high', 0):.2f}\n"
                        summary_text += f"Low: ${ps.get('low', 0):.2f}\n"
                        summary_text += f"Volatility: {ps.get('volatility', 0):.2f}%\n"
                        summary_text += f"Avg Volume: {ps.get('avg_volume', 0):,.0f}\n\n"
                    
                    if 'technical_stats' in stats:
                        ts = stats['technical_stats']
                        summary_text += "TECHNICAL STATISTICS:\n"
                        for key, value in ts.items():
                            summary_text += f"{key.replace('_', ' ').title()}: {value}\n"
                        summary_text += "\n"
            else:
                summary_text += f"Status: Failed\n"
                summary_text += f"Error: {self.current_results.get('error', 'Unknown error')}\n"
        
        self.summary_text.setText(summary_text)
    
    def update_opportunities_display(self):
        """Update opportunities tab"""
        opportunities = []
        
        if 'top_opportunities' in self.current_results:
            # Portfolio opportunities
            opportunities = self.current_results['top_opportunities']
        elif self.current_results.get('opportunities'):
            # Single symbol opportunities
            symbol = self.current_results.get('symbol', 'Unknown')
            for opp in self.current_results['opportunities']:
                opp['symbol'] = symbol
                opportunities.append(opp)
        
        # Update table
        self.opportunities_table.setRowCount(len(opportunities))
        
        for row, opp in enumerate(opportunities):
            self.opportunities_table.setItem(row, 0, QTableWidgetItem(opp.get('symbol', '')))
            self.opportunities_table.setItem(row, 1, QTableWidgetItem(opp.get('type', '')))
            self.opportunities_table.setItem(row, 2, QTableWidgetItem(opp.get('signal', '')))
            self.opportunities_table.setItem(row, 3, QTableWidgetItem(f"{opp.get('confidence', 0):.1f}%"))
            self.opportunities_table.setItem(row, 4, QTableWidgetItem(opp.get('description', '')))
            self.opportunities_table.setItem(row, 5, QTableWidgetItem(opp.get('timeframe', '')))
        
        self.opportunities_table.resizeColumnsToContents()
    
    def update_strategies_display(self):
        """Update strategies tab"""
        strategies = []
        
        if 'individual_results' in self.current_results:
            # Portfolio strategies
            for symbol, result in self.current_results['individual_results'].items():
                if result['status'] == 'success':
                    for strategy in result.get('strategies', []):
                        strategy_info = {
                            'symbol': symbol,
                            'strategy': strategy
                        }
                        strategies.append(strategy_info)
        elif self.current_results.get('strategies'):
            # Single symbol strategies
            symbol = self.current_results.get('symbol', 'Unknown')
            for strategy in self.current_results['strategies']:
                strategy_info = {
                    'symbol': symbol,
                    'strategy': strategy
                }
                strategies.append(strategy_info)
        
        # Update table
        self.strategies_table.setRowCount(len(strategies))
        
        for row, strategy_info in enumerate(strategies):
            strategy = strategy_info['strategy']
            
            self.strategies_table.setItem(row, 0, QTableWidgetItem(strategy_info['symbol']))
            self.strategies_table.setItem(row, 1, QTableWidgetItem(', '.join(strategy.rules_used[:3])))  # First 3 rules
            self.strategies_table.setItem(row, 2, QTableWidgetItem(f"{strategy.total_return:.2%}"))
            self.strategies_table.setItem(row, 3, QTableWidgetItem(f"{strategy.win_rate:.2%}"))
            self.strategies_table.setItem(row, 4, QTableWidgetItem(f"{strategy.profit_factor:.2f}"))
            self.strategies_table.setItem(row, 5, QTableWidgetItem(f"{strategy.max_drawdown:.2%}"))
            self.strategies_table.setItem(row, 6, QTableWidgetItem(f"{strategy.sharpe_ratio:.2f}"))
            self.strategies_table.setItem(row, 7, QTableWidgetItem(str(strategy.total_trades)))
        
        self.strategies_table.resizeColumnsToContents()
    
    def update_data_display(self):
        """Update raw data tab"""
        # Show data from first successful analysis
        data = None
        
        if 'individual_results' in self.current_results:
            # Portfolio - find first successful result
            for result in self.current_results['individual_results'].values():
                if result['status'] == 'success' and 'data_with_indicators' in result:
                    data = result['data_with_indicators']
                    break
        elif self.current_results.get('status') == 'success':
            # Single symbol
            data = self.current_results.get('data_with_indicators')
        
        if data is not None and not data.empty:
            # Display last 100 rows
            display_data = data.tail(100)
            
            self.data_table.setRowCount(len(display_data))
            self.data_table.setColumnCount(len(display_data.columns))
            self.data_table.setHorizontalHeaderLabels(display_data.columns.tolist())
            
            for row in range(len(display_data)):
                for col in range(len(display_data.columns)):
                    value = display_data.iloc[row, col]
                    if pd.isna(value):
                        item_text = "NaN"
                    elif isinstance(value, (int, float)):
                        item_text = f"{value:.4f}" if abs(value) < 1000 else f"{value:.2f}"
                    else:
                        item_text = str(value)
                    
                    self.data_table.setItem(row, col, QTableWidgetItem(item_text))
            
            self.data_table.resizeColumnsToContents()
    
    def clear_results(self):
        """Clear all results"""
        self.current_results = {}
        self.summary_text.clear()
        self.opportunities_table.setRowCount(0)
        self.strategies_table.setRowCount(0)
        self.data_table.setRowCount(0)
        self.chart_display.setText("Charts will be displayed here after analysis.")
        self.statusBar().showMessage("Results cleared")
    
    def refresh_system_status(self):
        """Refresh system status display"""
        status = self.trading_system.get_system_status()
        
        status_text = "=== SYSTEM STATUS ===\n\n"
        for key, value in status.items():
            if isinstance(value, list):
                status_text += f"{key.replace('_', ' ').title()}: {', '.join(map(str, value))}\n"
            else:
                status_text += f"{key.replace('_', ' ').title()}: {value}\n"
        
        self.system_status_text.setText(status_text)
    
    def export_data(self):
        """Export data to CSV"""
        if not self.current_results:
            QMessageBox.warning(self, "Warning", "No results to export")
            return
        
        try:
            self.trading_system.export_results()
            QMessageBox.information(self, "Success", "Data exported successfully to /home/ubuntu/analysis_results/")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")
    
    def export_charts(self):
        """Export charts to HTML"""
        if not self.current_results:
            QMessageBox.warning(self, "Warning", "No results to export")
            return
        
        try:
            # Generate and save charts
            if 'individual_results' in self.current_results:
                # Portfolio - export all charts
                for symbol, result in self.current_results['individual_results'].items():
                    if result['status'] == 'success':
                        fig = self.trading_system.create_analysis_chart(symbol, result['timeframe'])
                        filename = f"/home/ubuntu/analysis_results/{symbol}_{result['timeframe']}_chart.html"
                        fig.write_html(filename)
            elif self.current_results.get('status') == 'success':
                # Single symbol
                symbol = self.current_results['symbol']
                timeframe = self.current_results['timeframe']
                fig = self.trading_system.create_analysis_chart(symbol, timeframe)
                filename = f"/home/ubuntu/analysis_results/{symbol}_{timeframe}_chart.html"
                fig.write_html(filename)
            
            QMessageBox.information(self, "Success", "Charts exported successfully to /home/ubuntu/analysis_results/")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Chart export failed: {str(e)}")
    
    def export_summary(self):
        """Export summary report"""
        if not self.current_results:
            QMessageBox.warning(self, "Warning", "No results to export")
            return
        
        try:
            filename = f"/home/ubuntu/analysis_results/summary_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, 'w') as f:
                f.write(self.summary_text.toPlainText())
            
            QMessageBox.information(self, "Success", f"Summary report exported to {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Summary export failed: {str(e)}")


def main():
    """Main function to run the GUI"""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Intraday Trading System")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("Trading Analytics")
    
    # Create and show main window
    window = IntradayTradingGUI()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
