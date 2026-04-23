# Web Scraper Skill for OpenClaw

A comprehensive website scraping skill that downloads entire websites, including all assets, and bundles them into ZIP files for easy download.

## Features

- ✅ **Full website scraping** - Downloads main page as `index.html`
- ✅ **Asset downloading** - CSS, JavaScript, images, fonts, videos
- ✅ **Path rewriting** - Updates HTML to use local asset paths
- ✅ **ZIP bundling** - Creates single ZIP file for easy distribution
- ✅ **Multiple implementations** - Python (recommended) and Bash versions
- ✅ **OpenClaw integration** - Ready-to-use skill with configuration
- ✅ **Error handling** - Robust error recovery and cleanup
- ✅ **Progress reporting** - Real-time status updates

## Installation

### Prerequisites

1. **Python 3.6+** (required)
2. **pip3** (Python package manager)
3. **System tools**: `curl`, `wget`, `zip`, `unzip`

### Quick Install

```bash
# Navigate to skill directory
cd /app/skills/web-scraper

# Install Python dependencies
pip3 install beautifulsoup4 requests html5lib

# Make scripts executable
chmod +x web_scraper.py web_scraper.sh scrape.js
```

### OpenClaw Integration

1. Copy the entire `web-scraper-skill` directory to `/app/skills/`
2. Update OpenClaw skills registry if needed
3. The skill will be available in the OpenClaw interface

## Usage

### Command Line

```bash
# Using Python version (recommended)
python3 web_scraper.py https://example.com

# Using Bash version
./web_scraper.sh https://example.com

# With custom output name
python3 web_scraper.py https://example.com -o my_website_backup
```

### OpenClaw Integration

```javascript
// In your OpenClaw agent
const scraper = require('./skills/web-scraper/scrape.js');

async function handleScrapeRequest(url) {
  const result = await scraper(url);
  
  if (result.success) {
    // Provide download link to user
    return {
      message: `Website scraped successfully!`,
      files: [{
        path: result.zipPath,
        name: 'website_backup.zip',
        description: 'Complete website backup'
      }]
    };
  } else {
    return {
      error: result.error,
      message: 'Failed to scrape website'
    };
  }
}
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `url` | string | Yes | - | Website URL to scrape |
| `output_name` | string | No | auto-generated | Custom name for output files |
| `include_assets` | boolean | No | `true` | Download linked assets |

## Output

The skill produces:

1. **ZIP file** - Contains entire website structure
2. **index.html** - Main page with rewritten asset paths
3. **assets/** - Directory with all downloaded assets
4. **Log output** - Progress and status information

Example output structure:
```
scraped_example_com_1234567890.zip
├── index.html
└── assets/
    ├── style.css
    ├── script.js
    ├── logo.png
    ├── background.jpg
    └── font.woff2
```

## Examples

### Basic Scraping
```bash
# Scrape a simple website
python3 web_scraper.py https://getbootstrap.com

# Output: scraped_getbootstrap_com_1234567890.zip
```

### Custom Output
```bash
# Scrape with custom name
python3 web_scraper.py https://tailwindcss.com -o tailwind_docs

# Output: tailwind_docs.zip
```

### Integration Example
```javascript
// Scrape website and send result to user
const scraper = require('./skills/web-scraper/scrape.js');

app.post('/scrape', async (req, res) => {
  const { url } = req.body;
  
  try {
    const result = await scraper(url);
    
    if (result.success) {
      res.json({
        success: true,
        downloadUrl: `/download/${path.basename(result.zipPath)}`,
        fileSize: result.fileSize
      });
    } else {
      res.status(500).json({
        success: false,
        error: result.error
      });
    }
  } catch (error) {
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});
```

## Limitations

1. **JavaScript-heavy sites** - May not work with SPAs (Single Page Applications)
2. **Dynamic content** - Content loaded via JavaScript may not be captured
3. **Rate limiting** - Some sites may block frequent requests
4. **Large sites** - May exceed time or memory limits
5. **Authentication** - Cannot access password-protected sites

## Best Practices

1. **Respect robots.txt** - Check if scraping is allowed
2. **Add delays** - Avoid overwhelming target servers
3. **Set User-Agent** - Identify your scraper properly
4. **Handle errors** - Implement retry logic for failed downloads
5. **Clean up** - Remove temporary files after completion
6. **Check file sizes** - Avoid downloading excessively large files

## Troubleshooting

### Common Issues

1. **Python dependencies missing**
   ```bash
   pip3 install beautifulsoup4 requests html5lib --user
   ```

2. **Permission denied**
   ```bash
   chmod +x web_scraper.py web_scraper.sh
   ```

3. **Network errors**
   - Check internet connection
   - Verify URL is accessible
   - Try with `curl` first

4. **Memory errors**
   - Site may be too large
   - Try with smaller sites first
   - Increase buffer size in script

### Debug Mode

```bash
# Run with verbose output
python3 web_scraper.py https://example.com 2>&1 | tee scrape.log

# Check Python script directly
python3 -c "import bs4; import requests; print('Dependencies OK')"
```

## License

MIT License - See LICENSE file for details.

## Support

For issues and feature requests, please:
1. Check the troubleshooting section
2. Review the skill documentation
3. Contact OpenClaw support if needed

## Changelog

### v1.0.0
- Initial release
- Python and Bash implementations
- OpenClaw integration
- ZIP file output
- Asset downloading and path rewriting