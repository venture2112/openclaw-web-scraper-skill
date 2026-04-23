#!/bin/bash

# Web Scraper Script for OpenClaw
# Simple bash-based website scraper

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[*]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Check dependencies
check_dependencies() {
    local deps=("curl" "wget" "unzip" "zip" "sed" "grep")
    local missing=()
    
    for dep in "${deps[@]}"; do
        if ! command -v "$dep" &> /dev/null; then
            missing+=("$dep")
        fi
    done
    
    if [ ${#missing[@]} -gt 0 ]; then
        print_error "Missing dependencies: ${missing[*]}"
        print_status "Please install with: apt-get install ${missing[*]}"
        exit 1
    fi
}

# Main scraping function
scrape_website() {
    local url="$1"
    local output_dir="$2"
    
    # Create directories
    mkdir -p "${output_dir}/assets"
    
    print_status "Fetching main page from: $url"
    
    # Download main page with curl
    if ! curl -s -L -A "Mozilla/5.0" -o "${output_dir}/index.html" "$url"; then
        print_error "Failed to download main page"
        return 1
    fi
    
    print_success "Main page downloaded"
    
    # Extract base URL for relative paths
    local base_url=$(echo "$url" | sed 's|/[^/]*$||')
    local domain=$(echo "$url" | sed 's|https\?://||' | sed 's|/.*||')
    
    # Change to output directory
    cd "$output_dir"
    
    # Download CSS files
    print_status "Looking for CSS files..."
    grep -o 'href="[^"]*\.css[^"]*"' index.html | sed 's/href="//' | sed 's/"//' | while read -r css; do
        download_asset "$css" "$base_url" "$domain" "css"
    done
    
    # Download JavaScript files
    print_status "Looking for JavaScript files..."
    grep -o 'src="[^"]*\.js[^"]*"' index.html | sed 's/src="//' | sed 's/"//' | while read -r js; do
        download_asset "$js" "$base_url" "$domain" "js"
    done
    
    # Download images
    print_status "Looking for images..."
    grep -o 'src="[^"]*\.\(png\|jpg\|jpeg\|gif\|svg\|ico\|webp\)[^"]*"' index.html | sed 's/src="//' | sed 's/"//' | while read -r img; do
        download_asset "$img" "$base_url" "$domain" "img"
    done
    
    # Download fonts
    print_status "Looking for fonts..."
    grep -o 'href="[^"]*\.\(woff\|woff2\|ttf\|eot\)[^"]*"' index.html | sed 's/href="//' | sed 's/"//' | while read -r font; do
        download_asset "$font" "$base_url" "$domain" "font"
    done
    
    # Go back to original directory
    cd - > /dev/null
    
    print_success "All assets downloaded"
}

# Download a single asset
download_asset() {
    local asset_url="$1"
    local base_url="$2"
    local domain="$3"
    local asset_type="$4"
    
    # Skip empty or data URLs
    if [[ -z "$asset_url" ]] || [[ "$asset_url" == data:* ]] || [[ "$asset_url" == javascript:* ]]; then
        return
    fi
    
    # Determine full URL
    local full_url="$asset_url"
    if [[ "$asset_url" == //* ]]; then
        full_url="https:$asset_url"
    elif [[ "$asset_url" != http* ]]; then
        if [[ "$asset_url" == /* ]]; then
            full_url="${base_url%/*}$asset_url"
        else
            full_url="$base_url/$asset_url"
        fi
    fi
    
    # Generate filename
    local filename=$(basename "$full_url" | sed 's/?.*//')
    if [[ -z "$filename" ]]; then
        filename="${asset_type}_$(date +%s%N).${asset_type}"
    fi
    
    # Clean filename
    filename=$(echo "$filename" | sed 's/[^a-zA-Z0-9._-]/_/g')
    
    print_status "  Downloading: $filename"
    
    # Download the asset
    if curl -s -L -A "Mozilla/5.0" -o "assets/$filename" "$full_url"; then
        # Update HTML to use local path
        sed -i "s|$asset_url|assets/$filename|g" index.html
        print_success "    Downloaded: $filename"
    else
        print_warning "    Failed: $filename"
    fi
}

# Create ZIP archive
create_zip() {
    local output_dir="$1"
    local zip_file="${output_dir}.zip"
    
    print_status "Creating ZIP archive: $zip_file"
    
    if zip -qr "$zip_file" "$output_dir"; then
        print_success "ZIP created: $zip_file"
        echo "$zip_file"
    else
        print_error "Failed to create ZIP"
        return 1
    fi
}

# Cleanup function
cleanup() {
    local output_dir="$1"
    
    if [[ -d "$output_dir" ]]; then
        print_status "Cleaning up temporary directory: $output_dir"
        rm -rf "$output_dir"
    fi
}

# Main function
main() {
    if [[ $# -lt 1 ]]; then
        echo "Usage: $0 <url> [output_directory]"
        echo "Example: $0 https://example.com"
        exit 1
    fi
    
    local url="$1"
    local output_dir="$2"
    
    # Validate URL
    if [[ ! "$url" =~ ^https?:// ]]; then
        print_error "Invalid URL. Must start with http:// or https://"
        exit 1
    fi
    
    # Generate output directory name if not provided
    if [[ -z "$output_dir" ]]; then
        local domain=$(echo "$url" | sed 's|https\?://||' | sed 's|/.*||' | sed 's/[^a-zA-Z0-9]/_/g')
        local timestamp=$(date +%Y%m%d_%H%M%S)
        output_dir="scraped_${domain}_${timestamp}"
    fi
    
    print_status "Starting website scrape..."
    print_status "URL: $url"
    print_status "Output: $output_dir"
    
    # Check dependencies
    check_dependencies
    
    # Scrape website
    if ! scrape_website "$url" "$output_dir"; then
        print_error "Scraping failed"
        cleanup "$output_dir"
        exit 1
    fi
    
    # Create ZIP
    local zip_file
    if ! zip_file=$(create_zip "$output_dir"); then
        cleanup "$output_dir"
        exit 1
    fi
    
    # Cleanup temporary directory
    cleanup "$output_dir"
    
    # Final output
    echo ""
    print_success "Website scraping complete!"
    print_success "ZIP file: $zip_file"
    print_success "You can download it from: $(pwd)/$zip_file"
    
    # For OpenClaw integration
    echo "DOWNLOAD_PATH:$zip_file"
}

# Run main function
main "$@"