
# Enhanced Stock Analyzer - Installation Instructions

Step-by-step installation guide for all deployment options.

## 🚀 Quick Start Options

Choose your preferred installation method:

### Option 1: Desktop Application (Recommended for most users)
```bash
# Download and run the GUI application
git clone <repository>
cd enhanced-stock-analyzer
pip install -r gui_app/requirements.txt
python gui_app/main.py
```

### Option 2: Web Application (Browser-based)
```bash
# Run the web interface
pip install streamlit
streamlit run streamlit_app.py
```

### Option 3: Standalone Executable (No Python required)
```bash
# Download pre-built executable for your platform
# Windows: EnhancedStockAnalyzer_windows.exe
# macOS: EnhancedStockAnalyzer_macos
# Linux: EnhancedStockAnalyzer_linux
```

### Option 4: Command Line Interface (Advanced users)
```bash
# Use the CLI directly
python enhanced_stock_analyzer_cli.py AAPL 2023-01-01 2023-12-31
```

## 📋 Detailed Installation Instructions

### Prerequisites

**System Requirements:**
- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- 2GB free disk space
- Internet connection for market data

**Check Python Version:**
```bash
python --version
# or
python3 --version
```

If Python is not installed, download from [python.org](https://python.org)

### Step 1: Download the Application

**Option A: Git Clone (Recommended)**
```bash
git clone <repository-url>
cd enhanced-stock-analyzer
```

**Option B: Download ZIP**
1. Download ZIP file from repository
2. Extract to desired location
3. Open terminal/command prompt in extracted folder

### Step 2: Install Dependencies

**For Desktop Application:**
```bash
cd gui_app
pip install -r requirements.txt
```

**For Web Application:**
```bash
pip install streamlit pandas numpy plotly yfinance PyYAML openpyxl
```

**For Command Line Interface:**
```bash
pip install pandas numpy plotly yfinance PyYAML rich inquirer openpyxl
```

### Step 3: Verify Installation

**Test Core Functionality:**
```bash
python -c "import pandas, numpy, plotly, yfinance; print('Dependencies OK')"
```

**Test GUI Dependencies (if using desktop app):**
```bash
python -c "import PyQt5; print('PyQt5 OK')"
```

**Test Web Dependencies (if using web app):**
```bash
python -c "import streamlit; print('Streamlit OK')"
```

## 🖥️ Platform-Specific Instructions

### Windows Installation

**Prerequisites:**
- Windows 10 or higher
- Microsoft Visual C++ Redistributable (usually pre-installed)

**Installation Steps:**
1. **Install Python:**
   - Download from [python.org](https://python.org)
   - Check "Add Python to PATH" during installation
   - Verify: Open Command Prompt and run `python --version`

2. **Install Application:**
   ```cmd
   # Open Command Prompt as Administrator
   pip install --upgrade pip
   
   # Clone repository
   git clone <repository-url>
   cd enhanced-stock-analyzer
   
   # Install dependencies
   pip install -r gui_app/requirements.txt
   
   # Run application
   python gui_app/main.py
   ```

**Troubleshooting Windows:**
- If PyQt5 installation fails: `pip install --only-binary=all PyQt5`
- For permission issues: Run Command Prompt as Administrator
- For PATH issues: Restart Command Prompt after Python installation

### macOS Installation

**Prerequisites:**
- macOS 10.14 (Mojave) or higher
- Xcode Command Line Tools

**Installation Steps:**
1. **Install Xcode Command Line Tools:**
   ```bash
   xcode-select --install
   ```

2. **Install Python (if not already installed):**
   ```bash
   # Using Homebrew (recommended)
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   brew install python
   
   # Or download from python.org
   ```

3. **Install Application:**
   ```bash
   # Clone repository
   git clone <repository-url>
   cd enhanced-stock-analyzer
   
   # Create virtual environment (recommended)
   python3 -m venv venv
   source venv/bin/activate
   
   # Install dependencies
   pip install -r gui_app/requirements.txt
   
   # Run application
   python gui_app/main.py
   ```

**Troubleshooting macOS:**
- For permission issues: Use `sudo` with pip commands
- For Qt issues: `brew install qt5`
- For SSL certificate issues: Update certificates in Python

### Linux Installation

**Prerequisites:**
- Ubuntu 18.04+ / CentOS 7+ / Fedora 30+ or equivalent
- Python 3.8+ development packages

**Ubuntu/Debian:**
```bash
# Update package list
sudo apt update

# Install Python and development tools
sudo apt install python3 python3-pip python3-venv python3-dev

# Install Qt5 dependencies
sudo apt install python3-pyqt5 python3-pyqt5.qtwebengine

# Clone repository
git clone <repository-url>
cd enhanced-stock-analyzer

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r gui_app/requirements.txt

# Run application
python gui_app/main.py
```

**CentOS/RHEL/Fedora:**
```bash
# Install Python and development tools
sudo dnf install python3 python3-pip python3-devel

# Install Qt5 dependencies
sudo dnf install python3-qt5 python3-qt5-webkit

# Follow same steps as Ubuntu for application installation
```

**Troubleshooting Linux:**
- For Qt5 issues: Install system Qt5 packages first
- For permission issues: Use virtual environment
- For display issues: Ensure X11 forwarding if using SSH

## 🌐 Web Application Setup

### Local Development Server

```bash
# Install Streamlit
pip install streamlit

# Run the web application
streamlit run streamlit_app.py

# Access at http://localhost:8501
```

### Production Web Deployment

**Using Streamlit Cloud:**
1. Push code to GitHub repository
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Deploy the `streamlit_app.py` file

**Using Docker:**
```bash
# Create Dockerfile
cat > Dockerfile << EOF
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r gui_app/requirements.txt
RUN pip install streamlit
EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py", "--server.port=8501", "--server.address=0.0.0.0"]
EOF

# Build and run
docker build -t stock-analyzer .
docker run -p 8501:8501 stock-analyzer
```

**Using Heroku:**
```bash
# Install Heroku CLI
# Create Procfile
echo "web: streamlit run streamlit_app.py --server.port=\$PORT --server.address=0.0.0.0" > Procfile

# Deploy
heroku create your-app-name
git push heroku main
```

## 📦 Executable Installation

### Pre-built Executables

**Download:**
1. Go to releases page
2. Download executable for your platform:
   - Windows: `EnhancedStockAnalyzer_windows.exe`
   - macOS: `EnhancedStockAnalyzer_macos`
   - Linux: `EnhancedStockAnalyzer_linux`

**Installation:**

**Windows:**
1. Download `EnhancedStockAnalyzer_windows.exe`
2. Double-click to run
3. Windows may show security warning - click "More info" then "Run anyway"

**macOS:**
1. Download `EnhancedStockAnalyzer_macos`
2. Open Terminal and navigate to download folder
3. Make executable: `chmod +x EnhancedStockAnalyzer_macos`
4. Run: `./EnhancedStockAnalyzer_macos`
5. If blocked by Gatekeeper: System Preferences > Security & Privacy > Allow

**Linux:**
1. Download `EnhancedStockAnalyzer_linux`
2. Open Terminal and navigate to download folder
3. Make executable: `chmod +x EnhancedStockAnalyzer_linux`
4. Run: `./EnhancedStockAnalyzer_linux`

### Building Your Own Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
python build_executable.py --platform auto --onefile

# Or use the build script
chmod +x build.sh
./build.sh
```

## 🔧 Configuration

### Default Configuration

The application comes with several pre-configured setups:
- `config_default.yaml` - Balanced settings for most users
- `config_comprehensive.yaml` - Maximum analysis depth
- `config_quick_test.yaml` - Fast testing with fewer strategies
- `config_conservative.yaml` - Conservative risk parameters
- `config_aggressive.yaml` - Aggressive trading parameters

### Custom Configuration

Create your own configuration file:

```yaml
# my_config.yaml
execution:
  max_strategies: 500
  parallel_processing: true
  max_workers: 4

technical_indicators:
  sma:
    enabled: true
    parameter_ranges:
      window: [20, 50, 100]
  
  rsi:
    enabled: true
    parameter_ranges:
      window: [14]
      overbought: [70]
      oversold: [30]

backtesting:
  initial_capital: 10000
  commission: 0.001
```

Use custom configuration:
```bash
# GUI Application
python gui_app/main.py  # Load via GUI

# CLI Application
python enhanced_stock_analyzer_cli.py --config my_config.yaml AAPL 2023-01-01 2023-12-31

# Web Application
# Upload via web interface
```

## 🧪 Testing Installation

### Basic Functionality Test

```bash
# Test CLI with minimal parameters
python enhanced_stock_analyzer_cli.py AAPL 2024-01-01 2024-09-01 --strategies 10

# Expected output: Analysis completes without errors
```

### GUI Application Test

```bash
# Start GUI application
python gui_app/main.py

# Test steps:
# 1. Application window opens
# 2. Configuration tab loads
# 3. Can enter ticker symbol in Analysis tab
# 4. Can start analysis (test with small parameters)
```

### Web Application Test

```bash
# Start web application
streamlit run streamlit_app.py

# Test steps:
# 1. Browser opens to http://localhost:8501
# 2. Interface loads correctly
# 3. Can configure parameters in sidebar
# 4. Can run analysis with test data
```

## 🚨 Troubleshooting

### Common Installation Issues

**1. Python Not Found**
```bash
# Error: 'python' is not recognized
# Solution: Add Python to PATH or use 'python3'
python3 --version
```

**2. Permission Denied**
```bash
# Error: Permission denied
# Solution: Use virtual environment or --user flag
pip install --user package_name
```

**3. PyQt5 Installation Fails**
```bash
# Error: Failed building wheel for PyQt5
# Solution: Install system packages first (Linux) or use conda
conda install pyqt
```

**4. Module Not Found**
```bash
# Error: ModuleNotFoundError: No module named 'enhanced_rule_generator'
# Solution: Ensure you're in the correct directory
cd enhanced-stock-analyzer
python -c "import enhanced_rule_generator; print('OK')"
```

**5. SSL Certificate Error**
```bash
# Error: SSL certificate verify failed
# Solution: Update certificates or use --trusted-host
pip install --trusted-host pypi.org --trusted-host pypi.python.org package_name
```

### Performance Issues

**1. Slow Analysis**
- Reduce `max_strategies` parameter
- Enable parallel processing
- Use faster storage (SSD)
- Close other applications

**2. Memory Issues**
- Reduce `max_strategies`
- Increase system RAM
- Use 64-bit Python
- Monitor memory usage

**3. GUI Responsiveness**
- Update graphics drivers
- Reduce chart complexity
- Use hardware acceleration

### Data Issues

**1. No Market Data**
- Check internet connection
- Verify ticker symbol
- Try different date range
- Check yfinance service status

**2. Incomplete Data**
- Use longer date ranges
- Try different ticker symbols
- Check for market holidays
- Verify data source availability

## 📞 Getting Help

### Self-Help Resources

1. **Check Logs:**
   - GUI: View log output in Analysis tab
   - CLI: Use `--verbose` flag
   - Web: Check browser console

2. **Test with Minimal Parameters:**
   ```bash
   # Test with simple configuration
   python enhanced_stock_analyzer_cli.py AAPL 2024-01-01 2024-03-01 --strategies 5
   ```

3. **Verify Dependencies:**
   ```bash
   pip list | grep -E "(pandas|numpy|plotly|yfinance|PyQt5|streamlit)"
   ```

### Support Channels

1. **Documentation:** Check README files and guides
2. **Issue Tracker:** Report bugs and feature requests
3. **Community Forum:** Ask questions and share experiences
4. **Direct Support:** Contact maintainers for critical issues

### Reporting Issues

When reporting issues, include:
- Operating system and version
- Python version
- Installation method used
- Complete error message
- Steps to reproduce
- Configuration used

Example issue report:
```
**Environment:**
- OS: Windows 10 Pro 64-bit
- Python: 3.9.7
- Installation: pip install from source

**Issue:**
GUI application crashes when starting analysis

**Error Message:**
[Paste complete error traceback]

**Steps to Reproduce:**
1. Start GUI application
2. Enter ticker "AAPL"
3. Click "Start Analysis"
4. Application crashes

**Configuration:**
Using default configuration with 100 strategies
```

---

This installation guide covers all major deployment scenarios. Choose the method that best fits your needs and technical expertise level.
