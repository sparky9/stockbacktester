
#!/bin/bash

# Enhanced Stock Analyzer - Build Script
# Builds executables for multiple platforms

set -e

echo "🚀 Enhanced Stock Analyzer - Build Script"
echo "=========================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

# Create virtual environment for building
echo "📦 Setting up build environment..."
python3 -m venv build_env
source build_env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install build dependencies
echo "📥 Installing build dependencies..."
pip install pyinstaller>=4.10

# Install application dependencies
pip install -r gui_app/requirements.txt

# Clean previous builds
echo "🧹 Cleaning previous builds..."
rm -rf build dist *.spec build_output
rm -f EnhancedStockAnalyzer_*

# Build executable
echo "🔨 Building executable..."
python build_executable.py --platform auto --onefile

# Test the executable (basic check)
echo "🧪 Testing executable..."
if [ -f "EnhancedStockAnalyzer_"* ]; then
    echo "✅ Executable created successfully"
    ls -la EnhancedStockAnalyzer_*
else
    echo "❌ Executable not found"
    exit 1
fi

# Create distribution package
echo "📦 Creating distribution package..."
mkdir -p dist_package
cp EnhancedStockAnalyzer_* dist_package/
cp install_*.* dist_package/ 2>/dev/null || true
cp README_EXECUTABLE.md dist_package/ 2>/dev/null || true
cp -r gui_app dist_package/
cp config_*.yaml dist_package/ 2>/dev/null || true

# Create archive
PLATFORM=$(python3 -c "import platform; print(platform.system().lower())")
ARCHIVE_NAME="EnhancedStockAnalyzer_${PLATFORM}_$(date +%Y%m%d).tar.gz"

tar -czf "$ARCHIVE_NAME" -C dist_package .

echo "✅ Build completed successfully!"
echo "📦 Distribution package: $ARCHIVE_NAME"
echo "📁 Files included:"
tar -tzf "$ARCHIVE_NAME" | head -20

# Cleanup
deactivate
rm -rf build_env build_output

echo ""
echo "🎉 Ready for distribution!"
echo "Extract the archive and run the installer script to use the application."
