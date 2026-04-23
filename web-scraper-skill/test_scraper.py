#!/usr/bin/env python3
"""
Test script for Web Scraper skill
Tests basic functionality without actually downloading websites
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all required imports work"""
    print("Testing imports...")
    
    try:
        import requests
        print("  ✓ requests imported")
    except ImportError as e:
        print(f"  ✗ requests import failed: {e}")
        return False
        
    try:
        from bs4 import BeautifulSoup
        print("  ✓ BeautifulSoup imported")
    except ImportError as e:
        print(f"  ✗ BeautifulSoup import failed: {e}")
        return False
        
    try:
        from urllib.parse import urljoin, urlparse
        print("  ✓ urllib.parse imported")
    except ImportError as e:
        print(f"  ✗ urllib.parse import failed: {e}")
        return False
        
    return True

def test_class_structure():
    """Test that the WebsiteScraper class can be instantiated"""
    print("\nTesting class structure...")
    
    try:
        # Import the class
        from web_scraper import WebsiteScraper
        
        # Try to create an instance
        scraper = WebsiteScraper("https://example.com")
        
        # Check required methods exist
        required_methods = ['scrape', 'download_page', 'rewrite_assets', 
                          'download_asset', 'create_zip']
        
        for method in required_methods:
            if hasattr(scraper, method) and callable(getattr(scraper, method)):
                print(f"  ✓ Method '{method}' exists")
            else:
                print(f"  ✗ Method '{method}' missing or not callable")
                return False
                
        print("  ✓ WebsiteScraper class instantiated successfully")
        return True
        
    except Exception as e:
        print(f"  ✗ Class test failed: {e}")
        return False

def test_url_parsing():
    """Test URL parsing functionality"""
    print("\nTesting URL parsing...")
    
    try:
        from urllib.parse import urljoin, urlparse
        
        # Test basic URL parsing
        test_url = "https://example.com/path/to/page"
        parsed = urlparse(test_url)
        
        if parsed.scheme == "https" and parsed.netloc == "example.com":
            print("  ✓ URL parsing works")
        else:
            print("  ✗ URL parsing failed")
            return False
            
        # Test URL joining
        base = "https://example.com/base/"
        relative = "path/to/resource"
        joined = urljoin(base, relative)
        
        if joined == "https://example.com/base/path/to/resource":
            print("  ✓ URL joining works")
        else:
            print(f"  ✗ URL joining failed: got {joined}")
            return False
            
        return True
        
    except Exception as e:
        print(f"  ✗ URL parsing test failed: {e}")
        return False

def test_html_parsing():
    """Test HTML parsing with BeautifulSoup"""
    print("\nTesting HTML parsing...")
    
    try:
        from bs4 import BeautifulSoup
        
        # Create a simple HTML document
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Page</title>
            <link rel="stylesheet" href="/style.css">
            <script src="/script.js"></script>
        </head>
        <body>
            <h1>Hello World</h1>
            <img src="/image.jpg" alt="Test Image">
            <a href="/page.html">Link</a>
        </body>
        </html>
        """
        
        # Parse it
        soup = BeautifulSoup(html, 'html.parser')
        
        # Check that we can find elements
        title = soup.find('title')
        if title and title.text == "Test Page":
            print("  ✓ HTML parsing works")
        else:
            print("  ✗ HTML parsing failed")
            return False
            
        # Check that we can find assets
        stylesheet = soup.find('link', rel='stylesheet')
        script = soup.find('script')
        image = soup.find('img')
        
        if stylesheet and script and image:
            print("  ✓ Asset detection works")
        else:
            print("  ✗ Asset detection failed")
            return False
            
        return True
        
    except Exception as e:
        print(f"  ✗ HTML parsing test failed: {e}")
        return False

def test_requests():
    """Test that requests module can make HTTP requests"""
    print("\nTesting HTTP requests...")
    
    try:
        import requests
        
        # Test a simple GET request (to a known working site)
        response = requests.get("https://httpbin.org/get", timeout=5)
        
        if response.status_code == 200:
            print("  ✓ HTTP requests work")
            return True
        else:
            print(f"  ✗ HTTP request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print(f"  ✗ HTTP request test failed: {e}")
        print("  Note: This may be a network issue, not a code issue")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("Web Scraper Skill Test Suite")
    print("=" * 60)
    
    tests = [
        ("Import tests", test_imports),
        ("Class structure", test_class_structure),
        ("URL parsing", test_url_parsing),
        ("HTML parsing", test_html_parsing),
        ("HTTP requests", test_requests),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"  {test_name} FAILED")
        except Exception as e:
            print(f"  {test_name} ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All tests passed! The skill should work correctly.")
        return 0
    elif passed >= total * 0.7:
        print("⚠️  Most tests passed. The skill may work with some limitations.")
        return 1
    else:
        print("❌ Many tests failed. The skill may not work correctly.")
        return 2

if __name__ == "__main__":
    sys.exit(main())