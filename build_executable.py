
#!/usr/bin/env python3
"""
Build script for creating Enhanced Stock Analyzer executables
Supports Windows, macOS, and Linux platforms

Usage:
    python build_executable.py [--platform windows|macos|linux] [--onefile] [--debug]
"""

import os
import sys
import subprocess
import shutil
import argparse
from pathlib import Path
import platform

def get_platform():
    """Detect the current platform"""
    system = platform.system().lower()
    if system == 'windows':
        return 'windows'
    elif system == 'darwin':
        return 'macos'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'

def install_dependencies():
    """Install required dependencies for building"""
    print("📦 Installing build dependencies...")
    
    dependencies = [
        'pyinstaller>=4.10',
        'PyQt5>=5.15.0',
        'PyQtWebEngine>=5.15.0',
        'pandas>=1.3.0',
        'numpy>=1.21.0',
        'plotly>=5.0.0',
        'yfinance>=0.1.70',
        'PyYAML>=6.0',
        'scipy>=1.7.0',
        'scikit-learn>=1.0.0',
        'rich>=10.0.0',
        'openpyxl>=3.0.9',
        'python-dateutil>=2.8.0',
        'psutil>=5.8.0'
    ]
    
    for dep in dependencies:
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', dep], 
                         check=True, capture_output=True)
            print(f"✅ Installed {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {dep}: {e}")
            return False
    
    return True

def create_build_directory():
    """Create and prepare build directory"""
    build_dir = Path('build_output')
    if build_dir.exists():
        shutil.rmtree(build_dir)
    
    build_dir.mkdir(exist_ok=True)
    
    # Copy necessary files
    files_to_copy = [
        'config_default.yaml',
        'config_comprehensive.yaml', 
        'config_conservative.yaml',
        'config_aggressive.yaml',
        'enhanced_rule_generator.py',
        'enhanced_technical_indicators.py',
        'advanced_stock_analyzer_enhanced.py',
        'detailed_performance_analyzer.py'
    ]
    
    for file_name in files_to_copy:
        src = Path(file_name)
        if src.exists():
            shutil.copy2(src, build_dir / file_name)
            print(f"📄 Copied {file_name}")
    
    # Copy GUI app
    gui_src = Path('gui_app')
    gui_dst = build_dir / 'gui_app'
    if gui_src.exists():
        shutil.copytree(gui_src, gui_dst)
        print("📁 Copied GUI application")
    
    return build_dir

def build_executable(platform_name, onefile=True, debug=False):
    """Build the executable using PyInstaller"""
    
    print(f"🔨 Building executable for {platform_name}...")
    
    # Prepare build directory
    build_dir = create_build_directory()
    os.chdir(build_dir)
    
    # PyInstaller command
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--clean',
        '--noconfirm'
    ]
    
    if onefile:
        cmd.append('--onefile')
    else:
        cmd.append('--onedir')
    
    if not debug:
        cmd.append('--noconsole')
    
    # Add data files
    data_files = [
        '--add-data=config_*.yaml;.',
        '--add-data=enhanced_rule_generator.py;.',
        '--add-data=enhanced_technical_indicators.py;.',
        '--add-data=advanced_stock_analyzer_enhanced.py;.',
        '--add-data=detailed_performance_analyzer.py;.'
    ]
    
    # Platform-specific data file separator
    if platform_name == 'windows':
        data_files = [df.replace(';', ';') for df in data_files]
    else:
        data_files = [df.replace(';', ':') for df in data_files]
    
    cmd.extend(data_files)
    
    # Hidden imports
    hidden_imports = [
        'PyQt5.QtCore',
        'PyQt5.QtGui',
        'PyQt5.QtWidgets', 
        'PyQt5.QtWebEngineWidgets',
        'numpy',
        'pandas',
        'plotly',
        'yfinance',
        'yaml',
        'openpyxl',
        'enhanced_rule_generator',
        'enhanced_technical_indicators',
        'advanced_stock_analyzer_enhanced'
    ]
    
    for imp in hidden_imports:
        cmd.extend(['--hidden-import', imp])
    
    # Exclude unnecessary modules
    excludes = [
        'tkinter',
        'matplotlib',
        'IPython',
        'jupyter',
        'notebook'
    ]
    
    for exc in excludes:
        cmd.extend(['--exclude-module', exc])
    
    # Set executable name
    exe_name = f'EnhancedStockAnalyzer_{platform_name}'
    if platform_name == 'windows':
        exe_name += '.exe'
    
    cmd.extend(['--name', exe_name])
    
    # Main script
    cmd.append('gui_app/main.py')
    
    print(f"🚀 Running PyInstaller command:")
    print(' '.join(cmd))
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Build completed successfully!")
        
        # Find the executable
        if onefile:
            exe_path = Path('dist') / exe_name
        else:
            exe_path = Path('dist') / exe_name / exe_name
        
        if exe_path.exists():
            print(f"📦 Executable created: {exe_path.absolute()}")
            
            # Copy to parent directory
            parent_exe = Path('..') / exe_name
            shutil.copy2(exe_path, parent_exe)
            print(f"📦 Executable copied to: {parent_exe.absolute()}")
            
            return True
        else:
            print("❌ Executable not found after build")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        return False
    
    finally:
        # Return to original directory
        os.chdir('..')

def create_installer_script(platform_name):
    """Create platform-specific installer script"""
    
    if platform_name == 'windows':
        # Create Windows batch installer
        installer_content = f"""@echo off
echo Enhanced Stock Analyzer - Windows Installer
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r gui_app\\requirements.txt

REM Run the application
echo Starting Enhanced Stock Analyzer...
EnhancedStockAnalyzer_windows.exe

pause
"""
        
        with open('install_windows.bat', 'w') as f:
            f.write(installer_content)
        
        print("📝 Created Windows installer: install_windows.bat")
    
    elif platform_name == 'macos':
        # Create macOS shell installer
        installer_content = f"""#!/bin/bash
echo "Enhanced Stock Analyzer - macOS Installer"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed"
    echo "Please install Python 3.8 or higher from https://python.org"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r gui_app/requirements.txt

# Make executable runnable
chmod +x EnhancedStockAnalyzer_macos

# Run the application
echo "Starting Enhanced Stock Analyzer..."
./EnhancedStockAnalyzer_macos

echo "Press any key to continue..."
read -n 1
"""
        
        with open('install_macos.sh', 'w') as f:
            f.write(installer_content)
        
        os.chmod('install_macos.sh', 0o755)
        print("📝 Created macOS installer: install_macos.sh")
    
    elif platform_name == 'linux':
        # Create Linux shell installer
        installer_content = f"""#!/bin/bash
echo "Enhanced Stock Analyzer - Linux Installer"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed"
    echo "Please install Python 3.8 or higher using your package manager"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r gui_app/requirements.txt

# Make executable runnable
chmod +x EnhancedStockAnalyzer_linux

# Run the application
echo "Starting Enhanced Stock Analyzer..."
./EnhancedStockAnalyzer_linux

echo "Press any key to continue..."
read -n 1
"""
        
        with open('install_linux.sh', 'w') as f:
            f.write(installer_content)
        
        os.chmod('install_linux.sh', 0o755)
        print("📝 Created Linux installer: install_linux.sh")

def create_readme():
    """Create README for the executable distribution"""
    
    readme_content = """# Enhanced Stock Analyzer - Executable Distribution

## Quick Start

### Windows
1. Double-click `install_windows.bat` to install dependencies and run the application
2. Or run `EnhancedStockAnalyzer_windows.exe` directly

### macOS
1. Open Terminal and run: `./install_macos.sh`
2. Or run `./EnhancedStockAnalyzer_macos` directly

### Linux
1. Open Terminal and run: `./install_linux.sh`
2. Or run `./EnhancedStockAnalyzer_linux` directly

## System Requirements

- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Memory**: 4GB RAM minimum, 8GB recommended
- **Storage**: 500MB free space
- **Internet**: Required for downloading market data

## Features

- Generate and test 1000+ trading strategies
- 18+ technical indicators with customizable parameters
- Comprehensive backtesting engine
- Interactive charts and visualizations
- Export results to CSV, Excel, JSON
- Professional GUI interface

## Usage

1. **Configuration Tab**: Set up analysis parameters
2. **Analysis Tab**: Enter ticker symbol and date range, then start analysis
3. **Results Tab**: View results, charts, and export data

## Troubleshooting

### Common Issues

1. **Application won't start**
   - Ensure you have the latest version of your operating system
   - Try running the installer script first
   - Check that no antivirus software is blocking the executable

2. **"No market data" error**
   - Check your internet connection
   - Verify the ticker symbol is correct
   - Try a different date range

3. **Performance issues**
   - Reduce the number of strategies to generate
   - Close other applications to free up memory
   - Disable parallel processing in the configuration

### Getting Help

If you encounter issues:
1. Check the application log output
2. Try running with different parameters
3. Ensure all system requirements are met

## License

This software is provided as-is for educational and research purposes.
See the main project documentation for full license terms.

## Version Information

- **Version**: 2.0
- **Build Date**: {datetime.now().strftime('%Y-%m-%d')}
- **Platform**: Multi-platform (Windows, macOS, Linux)
"""
    
    with open('README_EXECUTABLE.md', 'w') as f:
        f.write(readme_content)
    
    print("📝 Created executable README: README_EXECUTABLE.md")

def main():
    """Main build function"""
    
    parser = argparse.ArgumentParser(description='Build Enhanced Stock Analyzer executable')
    parser.add_argument('--platform', choices=['windows', 'macos', 'linux', 'auto'], 
                       default='auto', help='Target platform')
    parser.add_argument('--onefile', action='store_true', default=True,
                       help='Create single file executable')
    parser.add_argument('--debug', action='store_true', default=False,
                       help='Enable debug mode (show console)')
    parser.add_argument('--skip-deps', action='store_true', default=False,
                       help='Skip dependency installation')
    
    args = parser.parse_args()
    
    # Determine platform
    if args.platform == 'auto':
        target_platform = get_platform()
    else:
        target_platform = args.platform
    
    print(f"🎯 Building for platform: {target_platform}")
    
    # Install dependencies
    if not args.skip_deps:
        if not install_dependencies():
            print("❌ Failed to install dependencies")
            return 1
    
    # Build executable
    success = build_executable(target_platform, args.onefile, args.debug)
    
    if success:
        # Create installer script
        create_installer_script(target_platform)
        
        # Create README
        create_readme()
        
        print("\n🎉 Build completed successfully!")
        print(f"📦 Executable: EnhancedStockAnalyzer_{target_platform}")
        print(f"📝 Installer: install_{target_platform}")
        print("📖 Documentation: README_EXECUTABLE.md")
        
        return 0
    else:
        print("\n❌ Build failed!")
        return 1

if __name__ == '__main__':
    exit(main())
