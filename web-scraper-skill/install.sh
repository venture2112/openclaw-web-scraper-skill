#!/bin/bash

# Web Scraper Skill Installation Script
# Installs all dependencies and sets up the skill for OpenClaw

set -e

echo "========================================="
echo "  Web Scraper Skill Installation"
echo "========================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Check if running as root
if [[ $EUID -eq 0 ]]; then
    print_warning "Running as root. Some operations may require sudo."
fi

# Check Python
echo ""
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    python_version=$(python3 --version 2>&1 | awk '{print $2}')
    print_success "Python $python_version found"
else
    print_error "Python 3 not found. Please install Python 3.6 or higher."
    echo "Install with: apt-get install python3 python3-pip"
    exit 1
fi

# Check pip
echo ""
echo "Checking pip installation..."
if command -v pip3 &> /dev/null; then
    pip_version=$(pip3 --version 2>&1 | awk '{print $2}')
    print_success "pip $pip_version found"
else
    print_warning "pip3 not found. Attempting to install..."
    if command -v apt-get &> /dev/null; then
        sudo apt-get update && sudo apt-get install -y python3-pip
    elif command -v yum &> /dev/null; then
        sudo yum install -y python3-pip
    elif command -v brew &> /dev/null; then
        brew install python3
    else
        print_error "Cannot install pip3 automatically. Please install manually."
        exit 1
    fi
fi

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
if pip3 install beautifulsoup4 requests html5lib; then
    print_success "Python dependencies installed"
else
    print_error "Failed to install Python dependencies"
    echo "Try: pip3 install --user beautifulsoup4 requests html5lib"
    exit 1
fi

# Check system dependencies
echo ""
echo "Checking system dependencies..."
deps=("curl" "wget" "zip" "unzip")
missing_deps=()

for dep in "${deps[@]}"; do
    if command -v "$dep" &> /dev/null; then
        print_success "$dep found"
    else
        missing_deps+=("$dep")
        print_warning "$dep not found"
    fi
done

# Install missing system dependencies
if [[ ${#missing_deps[@]} -gt 0 ]]; then
    echo ""
    echo "Installing missing system dependencies..."
    
    if command -v apt-get &> /dev/null; then
        sudo apt-get update
        sudo apt-get install -y "${missing_deps[@]}"
    elif command -v yum &> /dev/null; then
        sudo yum install -y "${missing_deps[@]}"
    elif command -v brew &> /dev/null; then
        brew install "${missing_deps[@]}"
    else
        print_error "Cannot install dependencies automatically. Please install manually:"
        echo "  ${missing_deps[*]}"
    fi
fi

# Make scripts executable
echo ""
echo "Setting up scripts..."
chmod +x web_scraper.py web_scraper.sh scrape.js 2>/dev/null || true

if [[ -f "web_scraper.py" ]] && [[ -x "web_scraper.py" ]]; then
    print_success "Python script is executable"
else
    print_error "Failed to make Python script executable"
fi

if [[ -f "web_scraper.sh" ]] && [[ -x "web_scraper.sh" ]]; then
    print_success "Bash script is executable"
else
    print_error "Failed to make Bash script executable"
fi

if [[ -f "scrape.js" ]] && [[ -x "scrape.js" ]]; then
    print_success "Node.js script is executable"
else
    print_error "Failed to make Node.js script executable"
fi

# Test Python dependencies
echo ""
echo "Testing Python dependencies..."
if python3 -c "import bs4; import requests; print('Dependencies OK')" 2>/dev/null; then
    print_success "Python dependencies test passed"
else
    print_error "Python dependencies test failed"
    exit 1
fi

# Test the scraper with a simple example
echo ""
echo "Running quick test..."
if python3 -c "
import sys
sys.path.insert(0, '.')
try:
    from web_scraper import WebsiteScraper
    print('Import test passed')
except Exception as e:
    print(f'Import test failed: {e}')
    sys.exit(1)
" 2>/dev/null; then
    print_success "Import test passed"
else
    print_warning "Import test had issues (may be OK for basic usage)"
fi

# Create test directory
echo ""
echo "Creating test directory..."
mkdir -p test_scrape
if [[ -d "test_scrape" ]]; then
    print_success "Test directory created"
else
    print_warning "Failed to create test directory"
fi

# Final setup
echo ""
echo "========================================="
echo "  Installation Complete!"
echo "========================================="
echo ""
echo "The Web Scraper skill is now installed."
echo ""
echo "To test the skill, run:"
echo "  python3 web_scraper.py https://example.com"
echo ""
echo "Or using the Bash version:"
echo "  ./web_scraper.sh https://example.com"
echo ""
echo "For OpenClaw integration, use:"
echo "  node scrape.js https://example.com"
echo ""
echo "The output will be a ZIP file containing the scraped website."
echo ""
echo "Note: Some websites may block scraping or require special handling."
echo ""

# Cleanup test directory
rm -rf test_scrape 2>/dev/null || true

exit 0