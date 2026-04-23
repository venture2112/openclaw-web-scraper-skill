# Web Scraper Skill

## Purpose
Scrape a website, save the main page as index.html, download all linked assets (CSS, JS, images, fonts), and bundle everything into a zip file for download.

## Capabilities
- Fetch HTML content from any public website
- Parse HTML to identify linked assets (CSS, JS, images, fonts, videos)
- Download all assets and rewrite local paths
- Create a self-contained website bundle
- Generate ZIP file for easy download
- Handle relative and absolute URLs
- Preserve website structure and functionality

## Dependencies Required
This skill requires the following tools and packages:

### System Packages:
```bash
# Required for web scraping and asset downloading
curl, wget, unzip, zip

# HTML processing
python3, python3-pip

# Python packages:
pip3 install beautifulsoup4 requests html5lib
```

### Node.js Packages (if using Node.js approach):
```bash
npm install puppeteer cheerio axios fs-extra archiver
```

## Skill Implementation

### Option 1: Python-based Scraper (Recommended)
```python
#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import zipfile
import shutil
import re

class WebsiteScraper:
    def __init__(self, url, output_dir="scraped_site"):
        self.url = url
        self.base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        self.output_dir = output_dir
        self.assets_dir = os.path.join(output_dir, "assets")
        self.downloaded_urls = set()
        
    def scrape(self):
        # Create directories
        os.makedirs(self.assets_dir, exist_ok=True)
        
        # Download main page
        html_content = self.download_page(self.url)
        
        # Parse and rewrite HTML
        soup = BeautifulSoup(html_content, 'html.parser')
        self.rewrite_assets(soup)
        
        # Save index.html
        with open(os.path.join(self.output_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(str(soup))
            
        # Create ZIP
        self.create_zip()
        
    def download_page(self, url):
        response = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        return response.text
        
    def rewrite_assets(self, soup):
        # Find and rewrite all asset links
        tags_to_process = [
            ('link', 'href', ['stylesheet', 'icon', 'preload', 'prefetch']),
            ('script', 'src', []),
            ('img', 'src', []),
            ('img', 'srcset', []),
            ('source', 'src', []),
            ('source', 'srcset', []),
            ('video', 'src', []),
            ('audio', 'src', []),
            ('iframe', 'src', []),
            ('embed', 'src', []),
            ('object', 'data', []),
            ('meta', 'content', ['og:image', 'twitter:image']),
            ('a', 'href', ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot'])
        ]
        
        for tag_name, attr_name, filters in tags_to_process:
            for element in soup.find_all(tag_name):
                if element.has_attr(attr_name):
                    asset_url = element[attr_name]
                    if not asset_url or asset_url.startswith(('data:', 'javascript:', 'mailto:', 'tel:')):
                        continue
                    
                    # Handle srcset attribute (multiple images)
                    if attr_name == 'srcset':
                        new_srcset = []
                        for src in asset_url.split(','):
                            src = src.strip()
                            if ' ' in src:
                                img_url, descriptor = src.rsplit(' ', 1)
                                local_path = self.download_asset(img_url.strip())
                                if local_path:
                                    new_srcset.append(f"{local_path} {descriptor}")
                            else:
                                local_path = self.download_asset(src)
                                if local_path:
                                    new_srcset.append(local_path)
                        if new_srcset:
                            element[attr_name] = ', '.join(new_srcset)
                    else:
                        local_path = self.download_asset(asset_url)
                        if local_path:
                            element[attr_name] = local_path
                            
    def download_asset(self, asset_url):
        # Convert relative URLs to absolute
        if not asset_url.startswith(('http://', 'https://')):
            asset_url = urljoin(self.base_url, asset_url)
            
        # Skip if already downloaded
        if asset_url in self.downloaded_urls:
            return self.get_local_path(asset_url)
            
        try:
            response = requests.get(asset_url, stream=True, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            
            if response.status_code == 200:
                # Generate filename
                parsed_url = urlparse(asset_url)
                filename = os.path.basename(parsed_url.path)
                if not filename:
                    filename = f"asset_{len(self.downloaded_urls)}"
                    
                # Add extension if missing
                if '.' not in filename:
                    content_type = response.headers.get('content-type', '')
                    if 'css' in content_type:
                        filename += '.css'
                    elif 'javascript' in content_type:
                        filename += '.js'
                    elif 'image' in content_type:
                        if 'png' in content_type:
                            filename += '.png'
                        elif 'jpeg' in content_type:
                            filename += '.jpg'
                        elif 'gif' in content_type:
                            filename += '.gif'
                        elif 'svg' in content_type:
                            filename += '.svg'
                            
                # Save file
                local_path = os.path.join(self.assets_dir, filename)
                with open(local_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                        
                self.downloaded_urls.add(asset_url)
                return f"assets/{filename}"
                
        except Exception as e:
            print(f"Failed to download {asset_url}: {e}")
            
        return None
        
    def get_local_path(self, asset_url):
        # Find already downloaded asset
        for url in self.downloaded_urls:
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if filename:
                return f"assets/{filename}"
        return None
        
    def create_zip(self):
        zip_filename = f"{self.output_dir}.zip"
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.output_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.output_dir)
                    zipf.write(file_path, arcname)
                    
        # Cleanup
        shutil.rmtree(self.output_dir)
        return zip_filename
```

### Option 2: Bash/curl based (Simple)
```bash
#!/bin/bash

# Web Scraper Script
# Usage: ./web-scraper.sh https://example.com

URL="$1"
SITE_NAME=$(echo "$URL" | sed 's|https\?://||' | sed 's|/|_|g' | sed 's|\.|_|g')
OUTPUT_DIR="scraped_${SITE_NAME}"
ZIP_FILE="${OUTPUT_DIR}.zip"

# Create directories
mkdir -p "${OUTPUT_DIR}/assets"

# Download main page
curl -s -L -A "Mozilla/5.0" -o "${OUTPUT_DIR}/index.html" "$URL"

# Extract and download assets (simplified)
cd "${OUTPUT_DIR}"

# Find and download CSS files
grep -o 'href="[^"]*\.css"' index.html | sed 's/href="//' | sed 's/"//' | while read css; do
    if [[ $css == http* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$css")" "$css"
        sed -i "s|$css|assets/$(basename "$css")|g" index.html
    elif [[ $css == /* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$css")" "${URL%/*}$css"
        sed -i "s|$css|assets/$(basename "$css")|g" index.html
    else
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$css")" "${URL%/*}/$css"
        sed -i "s|$css|assets/$(basename "$css")|g" index.html
    fi
done

# Find and download JS files
grep -o 'src="[^"]*\.js"' index.html | sed 's/src="//' | sed 's/"//' | while read js; do
    if [[ $js == http* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$js")" "$js"
        sed -i "s|$js|assets/$(basename "$js")|g" index.html
    elif [[ $js == /* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$js")" "${URL%/*}$js"
        sed -i "s|$js|assets/$(basename "$js")|g" index.html
    else
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$js")" "${URL%/*}/$js"
        sed -i "s|$js|assets/$(basename "$js")|g" index.html
    fi
done

# Find and download images
grep -o 'src="[^"]*\.\(png\|jpg\|jpeg\|gif\|svg\|ico\)"' index.html | sed 's/src="//' | sed 's/"//' | while read img; do
    if [[ $img == http* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$img")" "$img"
        sed -i "s|$img|assets/$(basename "$img")|g" index.html
    elif [[ $img == /* ]]; then
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$img")" "${URL%/*}$img"
        sed -i "s|$img|assets/$(basename "$img")|g" index.html
    else
        curl -s -L -A "Mozilla/5.0" -o "assets/$(basename "$img")" "${URL%/*}/$img"
        sed -i "s|$img|assets/$(basename "$img")|g" index.html
    fi
done

# Create ZIP
cd ..
zip -r "${ZIP_FILE}" "${OUTPUT_DIR}"

# Cleanup
rm -rf "${OUTPUT_DIR}"

echo "Scraping complete! Download: ${ZIP_FILE}"
```

## OpenClaw Integration

### Skill Configuration File
Create `/app/skills/web-scraper/config.json`:
```json
{
  "name": "web-scraper",
  "version": "1.0.0",
  "description": "Scrape websites and bundle assets into ZIP files",
  "entrypoint": "scrape.js",
  "dependencies": {
    "system": ["curl", "wget", "unzip", "zip", "python3", "python3-pip"],
    "python": ["beautifulsoup4", "requests", "html5lib"],
    "node": ["puppeteer", "cheerio", "axios", "fs-extra", "archiver"]
  }
}
```

### Main Skill Script (`scrape.js`)
```javascript
const { exec } = require('child_process');
const fs = require('fs');
const path = require('path');
const axios = require('axios');
const cheerio = require('cheerio');
const archiver = require('archiver');

module.exports = async function scrapeWebsite(url) {
  try {
    // Validate URL
    if (!url || !url.startsWith('http')) {
      throw new Error('Invalid URL. Must start with http:// or https://');
    }
    
    // Create unique directory name
    const domain = new URL(url).hostname.replace(/[^a-zA-Z0-9]/g, '_');
    const timestamp = Date.now();
    const outputDir = `scraped_${domain}_${timestamp}`;
    const assetsDir = path.join(outputDir, 'assets');
    
    // Create directories
    fs.mkdirSync(outputDir, { recursive: true });
    fs.mkdirSync(assetsDir, { recursive: true });
    
    // Fetch main page
    console.log(`Fetching ${url}...`);
    const response = await axios.get(url, {
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
      }
    });
    
    // Parse HTML
    const $ = cheerio.load(response.data);
    
    // Download assets and rewrite URLs
    await downloadAssets($, url, assetsDir);
    
    // Save index.html
    fs.writeFileSync(path.join(outputDir, 'index.html'), $.html());
    
    // Create ZIP
    const zipPath = await createZip(outputDir);
    
    // Cleanup
    fs.rmSync(outputDir, { recursive: true, force: true });
    
    return {
      success: true,
      zipPath: zipPath,
      message: `Website scraped successfully. Download: ${zipPath}`
    };
    
  } catch (error) {
    return {
      success: false,
      error: error.message
    };
  }
};

async function downloadAssets($, baseUrl, assetsDir) {
  const assets = [];
  
  // Find all asset tags
  $('link[href], script[src], img[src], source[src], video[src], audio[src]').each((i, elem) => {
    const tag = $(elem);
    const src = tag.attr('src') || tag.attr('href');
    
    if (src && !src.startsWith('data:') && !src.startsWith('javascript:')) {
      assets.push({
        tag: elem.name,
        attr: tag.attr('src') ? 'src' : 'href',
        url: src,
        element: tag
      });
    }
  });
  
  // Download each asset
  for (const asset of assets) {
    try {
      const assetUrl = new URL(asset.url, baseUrl).href;
      const filename = path.basename(assetUrl.split('?')[0]) || `asset_${Date.now()}`;
      const localPath = path.join(assetsDir, filename);
      
      const response = await axios.get(assetUrl, {
        responseType: 'stream',
        headers: {
          'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
      });
      
      const writer = fs.createWriteStream(localPath);
      response.data.pipe(writer);
      
      await new Promise((resolve, reject) => {
        writer.on('finish', resolve);
        writer.on('error', reject);
      });
      
      // Update HTML to use local path
      asset.element.attr(asset.attr, `assets/${filename}`);
      
    } catch (error) {
      console.warn(`Failed to download ${asset.url}: ${error.message}`);
    }
  }
}

async function createZip(directory) {
  return new Promise((resolve, reject) => {
    const zipPath = `${directory}.zip`;
    const output = fs.createWriteStream(zipPath);
    const archive = archiver('zip', { zlib: { level: 9 } });
    
    output.on('close', () => resolve(zipPath));
    archive.on('error', reject);
    
    archive.pipe(output);
    archive.directory(directory, false);
    archive.finalize();
  });
}
```

## Usage Examples

### Basic Usage:
```bash
# Using Python version
python3 web_scraper.py https://example.com

# Using Bash version
./web-scraper.sh https://example.com

# Using Node.js version
node scrape.js https://example.com
```

### OpenClaw Integration:
```javascript
// In your OpenClaw agent
const scraper = require('./skills/web-scraper/scrape.js');

async function handleScrapeRequest(url) {
  const result = await scraper(url);
  if (result.success) {
    // Provide download link to user
    return `Website scraped successfully! Download: ${result.zipPath}`;
  } else {
    return `Error: ${result.error}`;
  }
}
```

## Required Permissions
- Network access to fetch websites
- File system access to create directories and ZIP files
- Python/Node.js runtime environment
- Sufficient disk space for downloaded assets

## Limitations
- Cannot scrape JavaScript-heavy sites (SPAs) without headless browser
- May not handle dynamically loaded content
- Some sites may block scraping via robots.txt or rate limiting
- Large sites may exceed time/memory limits

## Best Practices
1. Respect robots.txt
2. Add delays between requests
3. Set appropriate User-Agent headers
4. Handle rate limiting
5. Clean up temporary files
6. Provide progress feedback to users