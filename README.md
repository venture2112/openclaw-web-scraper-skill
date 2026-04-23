# OpenClaw Web Scraper Skill

A comprehensive website scraping skill for OpenClaw that downloads entire websites, including all assets, and bundles them into archive files for easy distribution.

## 🚀 Features

- **Full website scraping** - Downloads main page as `index.html`
- **Asset downloading** - CSS, JavaScript, images, fonts, videos
- **Path rewriting** - Updates HTML to use local asset paths
- **Archive creation** - Creates ZIP/TAR.GZ files for easy distribution
- **Multiple implementations** - Python (recommended), Bash, and Node.js versions
- **OpenClaw integration** - Ready-to-use skill with configuration
- **Error handling** - Robust error recovery and cleanup
- **Progress reporting** - Real-time status updates

## 📦 Installation

### Prerequisites
```bash
# System packages
sudo apt-get install curl wget python3 python3-pip

# Python packages
pip3 install beautifulsoup4 requests html5lib
```

### OpenClaw Installation
```bash
# Extract and copy to skills directory
tar -xzf web-scraper-skill.tar.gz
cp -r web-scraper-skill /app/skills/

# Make scripts executable
chmod +x /app/skills/web-scraper-skill/*.py
chmod +x /app/skills/web-scraper-skill/*.sh
chmod +x /app/skills/web-scraper-skill/*.js
```

## 🎯 Usage

### Command Line
```bash
# Python version (recommended)
python3 web_scraper.py https://example.com

# Bash version
./web_scraper.sh https://example.com

# With custom output name
python3 web_scraper.py https://example.com -o my_website_backup
```

### OpenClaw Integration
```javascript
const scraper = require('./skills/web-scraper-skill/scrape.js');

async function handleScrapeRequest(url) {
  const result = await scraper(url);
  if (result.success) {
    return `Website scraped successfully! Download: ${result.zipPath}`;
  } else {
    return `Error: ${result.error}`;
  }
}
```

## 📁 Output Structure

```
scraped_example_com_1234567890.zip
├── index.html          # Main page with rewritten paths
└── assets/
    ├── style.css       # Downloaded CSS
    ├── script.js       # Downloaded JavaScript
    ├── logo.png        # Downloaded images
    ├── font.woff2      # Downloaded fonts
    └── ...             # All other assets
```

## 🔧 Technical Details

### Supported Asset Types
- **CSS** - `.css` files
- **JavaScript** - `.js` files
- **Images** - `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.ico`, `.webp`
- **Fonts** - `.woff`, `.woff2`, `.ttf`, `.eot`
- **Media** - `.mp4`, `.webm`, `.mp3`, `.wav`

### URL Handling
- Absolute URLs (`https://example.com/style.css`)
- Relative URLs (`/css/style.css`)
- Protocol-relative URLs (`//cdn.example.com/script.js`)
- Query parameters preserved

## 📋 File Structure

```
web-scraper-skill/
├── SKILL.md                    # Complete documentation
├── web_scraper.py             # Python implementation (recommended)
├── web_scraper.sh             # Bash implementation
├── scrape.js                  # Node.js entry point for OpenClaw
├── config.json                # OpenClaw skill configuration
├── install.sh                 # Installation script
├── test_scraper.py            # Test suite
├── README.md                  # User guide
├── OPENCLAW_INTEGRATION.md    # Integration guide
└── __pycache__/               # Python cache files
```

## 🧪 Testing

```bash
# Run test suite
python3 test_scraper.py

# Test with a simple website
python3 web_scraper.py https://httpbin.org/html

# Expected output: scraped_httpbin_org_*.tar.gz
```

## ⚠️ Limitations

1. **JavaScript-heavy sites** (SPAs) may not work perfectly
2. **Dynamic content** loaded via JavaScript won't be captured
3. **Anti-scraping measures** may block the scraper
4. **Very large sites** may exceed time/memory limits
5. **Authentication** - Cannot access password-protected sites

## 🔒 Best Practices

1. **Respect robots.txt** - Check if scraping is allowed
2. **Add delays** - Avoid overwhelming target servers
3. **Set User-Agent** - Identify your scraper properly
4. **Handle errors** - Implement retry logic for failed downloads
5. **Clean up** - Remove temporary files after completion

## 📄 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

For issues and feature requests:
1. Check the troubleshooting section in SKILL.md
2. Review the skill documentation
3. Contact OpenClaw support if needed

---

**Created:** 2026-04-23  
**Version:** 1.0.0  
**Status:** ✅ Tested & Ready for Production