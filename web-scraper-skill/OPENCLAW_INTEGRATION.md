# OpenClaw Web Scraper Skill Integration

## Overview
This skill allows OpenClaw agents to scrape websites, download all assets, and create ZIP bundles for download.

## Available Tools Required
The skill uses the following OpenClaw tools:
- `web_fetch` - Fetch HTML content from URLs
- `exec` - Run system commands (curl, wget, zip)
- `read/write/edit` - Process HTML and create files
- File delivery system - Provide download links to users

## Skill Structure
```
web-scraper-skill/
├── SKILL.md              # Main skill documentation
├── config.json          # OpenClaw skill configuration
├── scrape.js            # Main Node.js entry point
├── web_scraper.py       # Python implementation (recommended)
├── web_scraper.sh       # Bash implementation (fallback)
├── install.sh           # Installation script
├── test_scraper.py      # Test script
├── README.md            # User documentation
└── OPENCLAW_INTEGRATION.md  # This file
```

## Integration Steps

### 1. Install Skill
```bash
# Copy to skills directory
cp -r web-scraper-skill /app/skills/

# Run installation
cd /app/skills/web-scraper-skill
./install.sh
```

### 2. Register with OpenClaw
Add to OpenClaw skills registry if needed:
```json
{
  "web-scraper": {
    "name": "Web Scraper",
    "description": "Scrape websites and bundle into ZIP files",
    "path": "/app/skills/web-scraper-skill",
    "entrypoint": "scrape.js",
    "enabled": true
  }
}
```

### 3. Agent Integration
In your OpenClaw agent code:

```javascript
// Import the scraper
const scraper = require('/app/skills/web-scraper-skill/scrape.js');

// Handle scrape requests
async function handleScrapeRequest(url) {
  try {
    const result = await scraper(url);
    
    if (result.success) {
      // Return download information
      return {
        type: 'file_download',
        message: 'Website scraped successfully!',
        file: {
          path: result.zipPath,
          name: 'website_backup.zip',
          size: result.fileSize
        }
      };
    } else {
      return {
        type: 'error',
        message: result.error
      };
    }
  } catch (error) {
    return {
      type: 'error',
      message: `Scraping failed: ${error.message}`
    };
  }
}

// Example usage in agent response
if (userMessage.includes('scrape')) {
  const url = extractUrl(userMessage);
  const result = await handleScrapeRequest(url);
  return result;
}
```

## Usage Examples

### Direct Command
```bash
# Using Python
node /app/skills/web-scraper-skill/scrape.js https://example.com

# Output will be a ZIP file in current directory
```

### OpenClaw Agent Response
```javascript
// When user asks to scrape a site
const response = await handleScrapeRequest('https://example.com');

// Response will include download link
// OpenClaw will handle file delivery to user
```

## File Delivery
OpenClaw handles file delivery through its file system. The skill creates ZIP files in the workspace, and OpenClaw provides download links to users.

Example delivery message:
```
✅ Website scraped successfully!

📦 Download: website_backup.zip
📊 Size: 2.4 MB

The ZIP file contains:
- index.html (main page)
- assets/ (all CSS, JS, images, fonts)
```

## Error Handling
The skill includes comprehensive error handling:
- Invalid URLs
- Network errors
- Permission issues
- Missing dependencies
- Timeout handling

## Dependencies
The skill requires:
1. **Python 3.6+** with:
   - beautifulsoup4
   - requests
   - html5lib
2. **System tools**:
   - curl or wget
   - zip
   - unzip

The installation script (`install.sh`) handles dependency checking and installation.

## Testing
```bash
# Run tests
cd /app/skills/web-scraper-skill
python3 test_scraper.py

# Test with a real site (small)
node scrape.js https://httpbin.org/html
```

## Security Considerations
1. **URL validation** - Only http/https URLs accepted
2. **File size limits** - Implement size checking for large sites
3. **Timeout handling** - Prevent hanging on slow sites
4. **Cleanup** - Remove temporary files after processing
5. **User permissions** - Respect workspace permissions

## Performance
- **Small sites**: < 10 seconds
- **Medium sites**: 10-30 seconds  
- **Large sites**: May timeout or exceed limits
- **Memory**: Uses streaming downloads to minimize memory usage

## Limitations
1. JavaScript-heavy sites (SPAs) may not work correctly
2. Sites with anti-scraping measures may block requests
3. Very large sites may exceed time/memory limits
4. Dynamic content loaded via JavaScript won't be captured

## Support
For issues:
1. Check `README.md` for troubleshooting
2. Run `test_scraper.py` to diagnose problems
3. Check OpenClaw logs for errors
4. Ensure all dependencies are installed

## Updates
To update the skill:
```bash
cd /app/skills/web-scraper-skill
git pull  # if using git
./install.sh  # re-run installation
```

## License
MIT License - Free to use and modify within OpenClaw.