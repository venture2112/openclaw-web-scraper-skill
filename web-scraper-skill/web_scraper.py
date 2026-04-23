#!/usr/bin/env python3
"""
Web Scraper for OpenClaw
Scrapes a website, saves main page as index.html, downloads all linked assets,
and bundles everything into a zip file.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import zipfile
import shutil
import sys
import re
import argparse
from pathlib import Path

class WebsiteScraper:
    def __init__(self, url, output_dir=None):
        self.url = url
        parsed_url = urlparse(url)
        self.base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
        self.domain = parsed_url.netloc.replace('.', '_').replace(':', '_')
        
        if output_dir:
            self.output_dir = output_dir
        else:
            timestamp = str(int(time.time()))
            self.output_dir = f"scraped_{self.domain}_{timestamp}"
            
        self.assets_dir = os.path.join(self.output_dir, "assets")
        self.downloaded_urls = set()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def scrape(self):
        """Main scraping function"""
        print(f"Starting scrape of: {self.url}")
        print(f"Output directory: {self.output_dir}")
        
        # Create directories
        os.makedirs(self.assets_dir, exist_ok=True)
        
        try:
            # Download main page
            print("Downloading main page...")
            html_content = self.download_page(self.url)
            
            # Parse and rewrite HTML
            print("Parsing HTML and finding assets...")
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Remove scripts that might interfere with local viewing
            for script in soup.find_all('script'):
                if script.get('src') and 'analytics' in script.get('src', '').lower():
                    script.decompose()
            
            # Rewrite asset URLs
            self.rewrite_assets(soup)
            
            # Save index.html
            index_path = os.path.join(self.output_dir, "index.html")
            with open(index_path, "w", encoding="utf-8") as f:
                f.write(str(soup))
            print(f"Saved main page to: {index_path}")
            
            # Create ZIP
            print("Creating ZIP archive...")
            zip_path = self.create_zip()
            
            # Cleanup
            print("Cleaning up temporary files...")
            shutil.rmtree(self.output_dir)
            
            print(f"\n✅ Scraping complete!")
            print(f"📦 ZIP file: {zip_path}")
            print(f"📊 Assets downloaded: {len(self.downloaded_urls)}")
            
            return zip_path
            
        except Exception as e:
            print(f"❌ Error during scraping: {e}")
            # Cleanup on error
            if os.path.exists(self.output_dir):
                shutil.rmtree(self.output_dir, ignore_errors=True)
            raise
            
    def download_page(self, url):
        """Download HTML content from URL"""
        response = self.session.get(url, timeout=30)
        response.raise_for_status()
        return response.text
        
    def rewrite_assets(self, soup):
        """Find and rewrite all asset links in the HTML"""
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
            ('a', 'href', ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot', '.pdf', '.zip'])
        ]
        
        for tag_name, attr_name, filters in tags_to_process:
            for element in soup.find_all(tag_name):
                if element.has_attr(attr_name):
                    asset_url = element[attr_name]
                    if not asset_url or asset_url.startswith(('data:', 'javascript:', 'mailto:', 'tel:', '#')):
                        continue
                    
                    # Check filters
                    if filters:
                        rel = element.get('rel', [])
                        if isinstance(rel, str):
                            rel = [rel]
                        
                        href = element.get('href', '')
                        if not any(f in str(rel) or f in href for f in filters):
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
        """Download a single asset and return local path"""
        # Convert relative URLs to absolute
        if not asset_url.startswith(('http://', 'https://')):
            asset_url = urljoin(self.base_url, asset_url)
            
        # Skip if already downloaded
        if asset_url in self.downloaded_urls:
            return self.get_local_path(asset_url)
            
        try:
            response = self.session.get(asset_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Generate filename
            parsed_url = urlparse(asset_url)
            path = parsed_url.path
            query = parsed_url.query
            
            # Get filename from path
            filename = os.path.basename(path)
            if not filename or filename == '/':
                # Create filename from URL hash
                import hashlib
                url_hash = hashlib.md5(asset_url.encode()).hexdigest()[:8]
                
                # Determine extension from content type
                content_type = response.headers.get('content-type', '').lower()
                if 'css' in content_type:
                    filename = f"{url_hash}.css"
                elif 'javascript' in content_type:
                    filename = f"{url_hash}.js"
                elif 'image' in content_type:
                    if 'png' in content_type:
                        filename = f"{url_hash}.png"
                    elif 'jpeg' in content_type:
                        filename = f"{url_hash}.jpg"
                    elif 'gif' in content_type:
                        filename = f"{url_hash}.gif"
                    elif 'svg' in content_type:
                        filename = f"{url_hash}.svg"
                    else:
                        filename = f"{url_hash}.img"
                elif 'font' in content_type:
                    if 'woff' in content_type:
                        filename = f"{url_hash}.woff"
                    elif 'woff2' in content_type:
                        filename = f"{url_hash}.woff2"
                    elif 'ttf' in content_type:
                        filename = f"{url_hash}.ttf"
                    else:
                        filename = f"{url_hash}.font"
                else:
                    filename = f"{url_hash}.bin"
            else:
                # Clean filename
                filename = re.sub(r'[^\w\.\-]', '_', filename)
                
            # Save file
            local_path = os.path.join(self.assets_dir, filename)
            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        
            self.downloaded_urls.add(asset_url)
            print(f"  Downloaded: {filename}")
            return f"assets/{filename}"
                
        except Exception as e:
            print(f"  Failed to download {asset_url}: {e}")
            
        return None
        
    def get_local_path(self, asset_url):
        """Get local path for already downloaded asset"""
        # Simple implementation - in real version would track mappings
        for url in self.downloaded_urls:
            if url == asset_url:
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path)
                if filename:
                    return f"assets/{filename}"
        return None
        
    def create_zip(self):
        """Create ZIP archive of scraped site"""
        zip_filename = f"{self.output_dir}.zip"
        
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(self.output_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.output_dir)
                    zipf.write(file_path, arcname)
                    
        return zip_filename

def main():
    """Command-line interface"""
    parser = argparse.ArgumentParser(description='Scrape a website and bundle into ZIP')
    parser.add_argument('url', help='URL to scrape')
    parser.add_argument('-o', '--output', help='Output directory name')
    parser.add_argument('-q', '--quiet', action='store_true', help='Quiet mode')
    
    args = parser.parse_args()
    
    # Import time here to avoid dependency issue
    import time
    
    try:
        scraper = WebsiteScraper(args.url, args.output)
        zip_path = scraper.scrape()
        
        if not args.quiet:
            print(f"\n🎉 Success! Website scraped and saved to: {zip_path}")
            print(f"📁 Total assets: {len(scraper.downloaded_urls)}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()