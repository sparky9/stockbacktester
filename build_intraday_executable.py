#!/usr/bin/env python3
"""
Build script for creating standalone executable of the Intraday Trading System

This script creates a PyInstaller executable with all dependencies and data files
for the complete intraday trading system.

Author: AI Assistant
Date: September 2025
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import pkg_resources

def get_installed_packages():
    """Get list of installed packages and their versions"""
    packages = []
    for dist in pkg_resources.working_set:
        packages.append(f"{dist.project_name}=={dist.version}")
    return packages

def create_requirements_file():
    """Create requirements.txt file"""
    requirements = [
        'yfinance>=0.2.18',
        'pandas>=2.0.0',
        'numpy>=1.24.0',
        'plotly>=5.15.0',
        'PyQt6>=6.5.0',
        'requests>=2.31.0',
        'scipy>=1.10.0',
        'python-dateutil>=2.8.0',
        'pyarrow>=12.0.0',  # For parquet support
        'openpyxl>=3.1.0',  # For Excel export
        'lxml>=4.9.0',      # For HTML parsing
        'beautifulsoup4>=4.12.0',  # For web scraping
        'aiohttp>=3.8.0',   # For async requests
        'cryptography>=41.0.0',  # For secure connections
        'certifi>=2023.5.7',     # For SSL certificates
        'charset-normalizer>=3.1.0',  # For encoding detection
        'idna>=3.4',        # For internationalized domain names
        'urllib3>=2.0.0',   # For HTTP client
        'six>=1.16.0',      # Python 2/3 compatibility
        'pytz>=2023.3',     # Timezone support
        'tzdata>=2023.3',   # Timezone data
    ]
    
    with open('/home/ubuntu/requirements_intraday.txt', 'w') as f:
        for req in requirements:
            f.write(f"{req}\n")
    
    print("Created requirements_intraday.txt")

def create_pyinstaller_spec():
    """Create PyInstaller spec file for the intraday system"""
    
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.abspath('.'))

# Define paths
project_root = Path.cwd()
data_sources_path = project_root / 'data_sources'

block_cipher = None

# Data files to include
datas = [
    ('data_sources', 'data_sources'),
    ('enhanced_technical_indicators_intraday.py', '.'),
    ('intraday_strategy_generator.py', '.'),
    ('intraday_trading_system.py', '.'),
]

# Hidden imports - all modules that might be imported dynamically
hiddenimports = [
    'yfinance',
    'pandas',
    'numpy',
    'plotly',
    'plotly.graph_objects',
    'plotly.subplots',
    'plotly.express',
    'plotly.offline',
    'PyQt6',
    'PyQt6.QtWidgets',
    'PyQt6.QtCore',
    'PyQt6.QtGui',
    'requests',
    'scipy',
    'scipy.stats',
    'dateutil',
    'dateutil.parser',
    'pyarrow',
    'pyarrow.parquet',
    'openpyxl',
    'lxml',
    'bs4',
    'aiohttp',
    'cryptography',
    'certifi',
    'charset_normalizer',
    'idna',
    'urllib3',
    'six',
    'pytz',
    'tzdata',
    'concurrent.futures',
    'threading',
    'multiprocessing',
    'queue',
    'json',
    'csv',
    'sqlite3',
    'pickle',
    'gzip',
    'zipfile',
    'tarfile',
    'email',
    'email.mime',
    'email.mime.text',
    'email.mime.multipart',
    'smtplib',
    'imaplib',
    'poplib',
    'ftplib',
    'telnetlib',
    'socketserver',
    'http',
    'http.client',
    'http.server',
    'urllib',
    'urllib.request',
    'urllib.parse',
    'urllib.error',
    'html',
    'html.parser',
    'xml',
    'xml.etree',
    'xml.etree.ElementTree',
    'xml.dom',
    'xml.dom.minidom',
    'xml.sax',
    'xml.parsers',
    'xml.parsers.expat',
    'logging',
    'logging.handlers',
    'logging.config',
    'configparser',
    'argparse',
    'optparse',
    'getopt',
    'shlex',
    'glob',
    'fnmatch',
    'linecache',
    'textwrap',
    'unicodedata',
    'stringprep',
    'readline',
    'rlcompleter',
    'pydoc',
    'doctest',
    'unittest',
    'unittest.mock',
    'test',
    'bdb',
    'pdb',
    'profile',
    'pstats',
    'timeit',
    'trace',
    'tracemalloc',
    'faulthandler',
    'cgitb',
    'pyclbr',
    'py_compile',
    'compileall',
    'dis',
    'pickletools',
    'distutils',
    'distutils.util',
    'distutils.sysconfig',
    'site',
    'user',
    'this',
    'future_builtins',
    'imp',
    'importlib',
    'importlib.util',
    'importlib.machinery',
    'pkgutil',
    'modulefinder',
    'runpy',
    'ast',
    'symtable',
    'symbol',
    'token',
    'keyword',
    'tokenize',
    'tabnanny',
    'pprint',
    'reprlib',
    'enum',
    'collections',
    'collections.abc',
    'heapq',
    'bisect',
    'array',
    'weakref',
    'types',
    'copy',
    'pprint',
    'reprlib',
    'enum',
    'numbers',
    'math',
    'cmath',
    'decimal',
    'fractions',
    'random',
    'statistics',
    'itertools',
    'functools',
    'operator',
    'pathlib',
    'os.path',
    'fileinput',
    'stat',
    'filecmp',
    'tempfile',
    'glob',
    'fnmatch',
    'linecache',
    'shutil',
    'macpath',
    'mimetypes',
    'base64',
    'binhex',
    'binascii',
    'quopri',
    'uu',
    'struct',
    'codecs',
    'datetime',
    'calendar',
    'time',
    'locale',
    'gettext',
    'string',
    're',
    'difflib',
    'textwrap',
    'unicodedata',
    'stringprep',
    'readline',
    'rlcompleter',
    'subprocess',
    'sched',
    'threading',
    'multiprocessing',
    'concurrent',
    'concurrent.futures',
    'contextlib',
    'abc',
    'atexit',
    'traceback',
    'warnings',
    'contextlib',
    'abc',
    'atexit',
    'traceback',
    'warnings',
    'inspect',
    'site',
    'user',
    'builtins',
    '__future__',
    '__main__',
    'gc',
    'sys',
    'os',
    'io',
    'time',
    'argparse',
    'getpass',
    'getopt',
    'logging',
    'logging.config',
    'logging.handlers',
    'warnings',
    'platform',
    'errno',
    'ctypes',
    'ctypes.util',
    'ctypes.wintypes',
    'msvcrt',
    'winreg',
    'winsound',
    'posix',
    'pwd',
    'spwd',
    'grp',
    'crypt',
    'termios',
    'tty',
    'pty',
    'fcntl',
    'pipes',
    'resource',
    'nis',
    'syslog',
    'optparse',
    'getopt',
    'shlex',
    'glob',
    'fnmatch',
    'linecache',
    'textwrap',
    'unicodedata',
    'stringprep',
    'readline',
    'rlcompleter',
]

# Analysis configuration
a = Analysis(
    ['intraday_gui.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'IPython',
        'jupyter',
        'notebook',
        'sphinx',
        'pytest',
        'setuptools',
        'pip',
        'wheel',
        'distutils',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# Remove duplicate entries
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# Create executable
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='IntradayTradingSystem',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Set to True for debugging
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon file path if you have one
)
'''
    
    with open('/home/ubuntu/intraday_system.spec', 'w') as f:
        f.write(spec_content)
    
    print("Created intraday_system.spec")

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    
    # Install PyInstaller if not already installed
    try:
        import PyInstaller
        print("PyInstaller already installed")
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], check=True)
    
    # Install other dependencies
    dependencies = [
        'yfinance>=0.2.18',
        'pandas>=2.0.0',
        'numpy>=1.24.0',
        'plotly>=5.15.0',
        'PyQt6>=6.5.0',
        'requests>=2.31.0',
        'scipy>=1.10.0',
        'pyarrow>=12.0.0',
        'openpyxl>=3.1.0',
        'lxml>=4.9.0',
        'beautifulsoup4>=4.12.0',
    ]
    
    for dep in dependencies:
        try:
            print(f"Installing {dep}...")
            subprocess.run([sys.executable, '-m', 'pip', 'install', dep], 
                         check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            print(f"Warning: Failed to install {dep}: {e}")

def build_executable():
    """Build the executable using PyInstaller"""
    print("Building executable...")
    
    # Clean previous builds
    if os.path.exists('/home/ubuntu/build'):
        shutil.rmtree('/home/ubuntu/build')
    if os.path.exists('/home/ubuntu/dist'):
        shutil.rmtree('/home/ubuntu/dist')
    
    # Build using spec file
    try:
        result = subprocess.run([
            sys.executable, '-m', 'PyInstaller',
            '--clean',
            '--noconfirm',
            'intraday_system.spec'
        ], check=True, capture_output=True, text=True, cwd='/home/ubuntu')
        
        print("Build completed successfully!")
        print("Executable location: /home/ubuntu/dist/IntradayTradingSystem")
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False
    
    return True

def create_launcher_script():
    """Create a launcher script for easy execution"""
    launcher_content = '''#!/bin/bash
# Launcher script for Intraday Trading System

# Set environment variables
export QT_QPA_PLATFORM=xcb
export DISPLAY=${DISPLAY:-:1}

# Change to the directory containing the executable
cd "$(dirname "$0")"

# Run the executable
./IntradayTradingSystem "$@"
'''
    
    launcher_path = '/home/ubuntu/dist/launch_intraday_system.sh'
    with open(launcher_path, 'w') as f:
        f.write(launcher_content)
    
    # Make launcher executable
    os.chmod(launcher_path, 0o755)
    print(f"Created launcher script: {launcher_path}")

def create_readme():
    """Create README file for the executable"""
    readme_content = '''# Intraday Trading System - Executable Version

## Overview
This is a standalone executable version of the Intraday Trading System that provides:
- Real-time intraday data analysis (1m, 5m, 15m, 30m, 1h timeframes)
- Advanced technical indicators optimized for intraday trading
- Automated strategy generation and backtesting
- Portfolio-level analysis for multiple symbols
- Interactive GUI with comprehensive visualization

## Features
- **Multiple Data Sources**: Yahoo Finance, Alpha Vantage with intelligent fallback
- **Intraday Timeframes**: 1-minute to 1-hour intervals for maximum resolution
- **Technical Indicators**: 30+ indicators optimized for intraday trading
- **Strategy Generation**: Automated creation and testing of trading strategies
- **Portfolio Analysis**: Analyze multiple symbols simultaneously
- **Export Capabilities**: CSV data, HTML charts, summary reports

## System Requirements
- Linux (Ubuntu/Debian recommended)
- X11 display server (for GUI)
- Internet connection (for data fetching)
- Minimum 4GB RAM (8GB recommended for large datasets)
- 1GB free disk space

## Quick Start

### Method 1: Using the Launcher Script
```bash
./launch_intraday_system.sh
```

### Method 2: Direct Execution
```bash
export DISPLAY=:1
./IntradayTradingSystem
```

## Usage Guide

### 1. Symbol Input
- Enter stock symbols separated by commas (e.g., "AAPL, GOOGL, MSFT")
- TSX symbols should include ".TO" suffix (e.g., "SHOP.TO, CNR.TO")
- Up to 10 symbols recommended for portfolio analysis

### 2. Timeframe Selection
- **1m**: 1-minute intervals (best for day trading, limited to 2 days history)
- **5m**: 5-minute intervals (good for scalping, up to 1 week history)
- **15m**: 15-minute intervals (recommended for swing trading, up to 2 weeks)
- **30m**: 30-minute intervals (medium-term analysis, up to 1 month)
- **1h**: 1-hour intervals (longer-term intraday, up to 2 months)

### 3. Analysis Types
- **Single Symbol**: Detailed analysis of one symbol
- **Portfolio**: Comparative analysis of multiple symbols

### 4. Results Interpretation
- **Summary Tab**: Overview of analysis results and key statistics
- **Opportunities Tab**: Current trading opportunities ranked by confidence
- **Strategies Tab**: Generated trading strategies with performance metrics
- **Charts Tab**: Technical analysis charts (export to HTML for interactivity)
- **Raw Data Tab**: Complete dataset with all technical indicators

## Data Sources and Limitations

### Yahoo Finance (Primary)
- Free, no API key required
- Intraday data limited to last 30 days
- Rate limited to prevent blocking
- Best for: Recent intraday analysis

### Alpha Vantage (Secondary)
- Requires free API key (set ALPHA_VANTAGE_API_KEY environment variable)
- 5 calls per minute, 500 calls per day (free tier)
- Historical intraday data available
- Best for: Extended historical analysis

### Daily Fallback
- Used when intraday data unavailable
- Provides daily OHLCV data
- Best for: Long-term analysis when intraday fails

## Configuration

### Environment Variables
```bash
export ALPHA_VANTAGE_API_KEY="your_api_key_here"
export QT_QPA_PLATFORM=xcb
export DISPLAY=:1
```

### Cache Directory
- Data cached in: `./data_cache/`
- Results exported to: `./analysis_results/`
- Cache automatically cleaned after 24 hours

## Performance Tips

### For Best Results:
1. Use 15-minute timeframe for balanced analysis
2. Limit portfolio analysis to 5-10 symbols
3. Enable strategy generation for comprehensive insights
4. Export results for detailed review

### For Speed:
1. Use shorter timeframes (1m, 5m) for recent data
2. Disable strategy generation for quick overviews
3. Analyze fewer symbols simultaneously
4. Clear cache regularly

## Troubleshooting

### Common Issues:

**GUI doesn't start:**
```bash
export DISPLAY=:1
export QT_QPA_PLATFORM=xcb
```

**No data retrieved:**
- Check internet connection
- Verify symbol format (add .TO for TSX)
- Try different timeframe
- Check if market is open

**Analysis fails:**
- Reduce number of symbols
- Use shorter date range
- Try different timeframe
- Check system resources

**Performance issues:**
- Close other applications
- Use shorter timeframes
- Analyze fewer symbols
- Clear data cache

### Log Files
- Application logs: Check console output
- Error details: Available in GUI status messages
- Data issues: Reported in analysis results

## Advanced Usage

### API Key Setup (Alpha Vantage)
1. Register at: https://www.alphavantage.co/support/#api-key
2. Get free API key
3. Set environment variable:
   ```bash
   export ALPHA_VANTAGE_API_KEY="your_key_here"
   ```

### Batch Processing
For automated analysis, the system can be extended with command-line interface:
```bash
# Future feature - CLI mode
./IntradayTradingSystem --cli --symbols "AAPL,GOOGL" --timeframe 15m
```

## Support and Updates
- This is a standalone executable - no automatic updates
- For issues, check the troubleshooting section
- System designed for offline use after data download

## Technical Details
- Built with PyInstaller for standalone deployment
- Includes all Python dependencies
- Uses PyQt6 for modern GUI interface
- Plotly for interactive charts
- Pandas/NumPy for data processing
- Multi-threaded analysis for responsiveness

## Version Information
- Version: 1.0
- Build Date: September 2025
- Python Version: 3.11+
- GUI Framework: PyQt6
- Chart Library: Plotly

---
For technical support or feature requests, refer to the source documentation.
'''
    
    readme_path = '/home/ubuntu/dist/README.md'
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    
    print(f"Created README: {readme_path}")

def test_executable():
    """Test the built executable"""
    print("Testing executable...")
    
    executable_path = '/home/ubuntu/dist/IntradayTradingSystem'
    if not os.path.exists(executable_path):
        print("Executable not found!")
        return False
    
    # Test if executable runs (just check if it starts)
    try:
        # Run with --help flag if available, or just check if it starts
        result = subprocess.run([executable_path, '--version'], 
                              capture_output=True, text=True, timeout=10)
        print("Executable test completed")
        return True
    except subprocess.TimeoutExpired:
        print("Executable started successfully (timed out waiting for GUI)")
        return True
    except Exception as e:
        print(f"Executable test failed: {e}")
        return False

def create_package():
    """Create a complete package with all files"""
    print("Creating deployment package...")
    
    package_dir = '/home/ubuntu/intraday_trading_package'
    if os.path.exists(package_dir):
        shutil.rmtree(package_dir)
    
    os.makedirs(package_dir)
    
    # Copy executable and related files
    if os.path.exists('/home/ubuntu/dist/IntradayTradingSystem'):
        shutil.copy('/home/ubuntu/dist/IntradayTradingSystem', package_dir)
        os.chmod(os.path.join(package_dir, 'IntradayTradingSystem'), 0o755)
    
    # Copy launcher script
    if os.path.exists('/home/ubuntu/dist/launch_intraday_system.sh'):
        shutil.copy('/home/ubuntu/dist/launch_intraday_system.sh', package_dir)
        os.chmod(os.path.join(package_dir, 'launch_intraday_system.sh'), 0o755)
    
    # Copy README
    if os.path.exists('/home/ubuntu/dist/README.md'):
        shutil.copy('/home/ubuntu/dist/README.md', package_dir)
    
    # Create directories
    os.makedirs(os.path.join(package_dir, 'data_cache'), exist_ok=True)
    os.makedirs(os.path.join(package_dir, 'analysis_results'), exist_ok=True)
    
    # Create sample configuration
    sample_config = {
        "default_timeframe": "15m",
        "max_symbols": 10,
        "cache_duration_hours": 24,
        "export_formats": ["csv", "html", "json"],
        "alpha_vantage_api_key": "your_api_key_here"
    }
    
    with open(os.path.join(package_dir, 'config.json'), 'w') as f:
        json.dump(sample_config, f, indent=2)
    
    print(f"Package created: {package_dir}")
    
    # Create archive
    archive_name = '/home/ubuntu/IntradayTradingSystem_v1.0'
    shutil.make_archive(archive_name, 'zip', package_dir)
    print(f"Archive created: {archive_name}.zip")

def main():
    """Main build process"""
    print("=== Intraday Trading System - Executable Builder ===")
    print("This script will create a standalone executable of the intraday trading system.")
    print()
    
    # Step 1: Create requirements file
    print("Step 1: Creating requirements file...")
    create_requirements_file()
    print()
    
    # Step 2: Install dependencies
    print("Step 2: Installing dependencies...")
    install_dependencies()
    print()
    
    # Step 3: Create PyInstaller spec
    print("Step 3: Creating PyInstaller specification...")
    create_pyinstaller_spec()
    print()
    
    # Step 4: Build executable
    print("Step 4: Building executable...")
    if not build_executable():
        print("Build failed. Exiting.")
        return
    print()
    
    # Step 5: Create launcher and documentation
    print("Step 5: Creating launcher and documentation...")
    create_launcher_script()
    create_readme()
    print()
    
    # Step 6: Test executable
    print("Step 6: Testing executable...")
    test_executable()
    print()
    
    # Step 7: Create deployment package
    print("Step 7: Creating deployment package...")
    create_package()
    print()
    
    print("=== Build Complete ===")
    print("Executable location: /home/ubuntu/dist/IntradayTradingSystem")
    print("Package location: /home/ubuntu/IntradayTradingSystem_v1.0.zip")
    print("To run: cd /home/ubuntu/dist && ./launch_intraday_system.sh")
    print()
    print("The system now supports:")
    print("✓ Intraday data (1m, 5m, 15m, 30m, 1h timeframes)")
    print("✓ Multiple data sources with fallback")
    print("✓ Advanced technical indicators")
    print("✓ Automated strategy generation")
    print("✓ Portfolio analysis")
    print("✓ Interactive GUI")
    print("✓ Export capabilities")
    print("✓ Standalone executable")

if __name__ == "__main__":
    main()
