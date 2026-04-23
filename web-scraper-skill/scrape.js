#!/usr/bin/env node

/**
 * OpenClaw Web Scraper Skill
 * Main entry point for website scraping
 */

const { exec } = require('child_process');
const fs = require('fs');
const path = require('path');
const { promisify } = require('util');

const execAsync = promisify(exec);

// Check if Python is available
async function checkPython() {
    try {
        await execAsync('python3 --version');
        return true;
    } catch (error) {
        try {
            await execAsync('python --version');
            return true;
        } catch (error2) {
            return false;
        }
    }
}

// Check Python dependencies
async function checkPythonDeps() {
    try {
        await execAsync('python3 -c "import bs4; import requests"');
        return true;
    } catch (error) {
        return false;
    }
}

// Install Python dependencies
async function installPythonDeps() {
    console.log('Installing Python dependencies...');
    try {
        await execAsync('pip3 install beautifulsoup4 requests html5lib');
        return true;
    } catch (error) {
        console.error('Failed to install Python dependencies:', error.message);
        return false;
    }
}

// Main scraping function
async function scrapeWebsite(url, outputName = null) {
    console.log(`Starting website scrape: ${url}`);
    
    // Validate URL
    if (!url || !url.startsWith('http')) {
        throw new Error('Invalid URL. Must start with http:// or https://');
    }
    
    // Check Python availability
    const hasPython = await checkPython();
    if (!hasPython) {
        throw new Error('Python 3 is required but not found. Please install Python 3.');
    }
    
    // Check Python dependencies
    const hasDeps = await checkPythonDeps();
    if (!hasDeps) {
        console.log('Python dependencies not found. Attempting to install...');
        const installed = await installPythonDeps();
        if (!installed) {
            throw new Error('Failed to install required Python dependencies. Please install manually: pip3 install beautifulsoup4 requests html5lib');
        }
    }
    
    // Generate output directory name
    let outputDir;
    if (outputName) {
        outputDir = outputName;
    } else {
        const domain = new URL(url).hostname.replace(/[^a-zA-Z0-9]/g, '_');
        const timestamp = Date.now();
        outputDir = `scraped_${domain}_${timestamp}`;
    }
    
    // Get the directory of this script
    const scriptDir = __dirname;
    const pythonScript = path.join(scriptDir, 'web_scraper.py');
    
    // Check if Python script exists
    if (!fs.existsSync(pythonScript)) {
        throw new Error(`Python script not found: ${pythonScript}`);
    }
    
    // Run Python scraper
    console.log('Running Python scraper...');
    const command = `python3 "${pythonScript}" "${url}" -o "${outputDir}"`;
    
    try {
        const { stdout, stderr } = await execAsync(command, { maxBuffer: 1024 * 1024 * 10 }); // 10MB buffer
        
        if (stderr) {
            console.error('Python script stderr:', stderr);
        }
        
        // Parse output to find ZIP file
        const lines = stdout.split('\n');
        let zipPath = null;
        
        for (const line of lines) {
            if (line.includes('ZIP file:') || line.includes('DOWNLOAD_PATH:')) {
                const match = line.match(/(scraped_.*\.zip)/);
                if (match) {
                    zipPath = match[1];
                }
            }
        }
        
        if (!zipPath) {
            // Try to find ZIP file in current directory
            const files = fs.readdirSync('.');
            const zipFiles = files.filter(f => f.startsWith('scraped_') && f.endsWith('.zip'));
            if (zipFiles.length > 0) {
                zipPath = zipFiles[0];
            }
        }
        
        if (!zipPath || !fs.existsSync(zipPath)) {
            throw new Error('Failed to create ZIP file');
        }
        
        // Get file stats
        const stats = fs.statSync(zipPath);
        const fileSize = (stats.size / (1024 * 1024)).toFixed(2); // MB
        
        console.log(`✅ Scraping complete!`);
        console.log(`📦 ZIP file: ${zipPath}`);
        console.log(`📊 File size: ${fileSize} MB`);
        
        return {
            success: true,
            zipPath: path.resolve(zipPath),
            fileSize: `${fileSize} MB`,
            message: `Website scraped successfully! Download: ${zipPath}`
        };
        
    } catch (error) {
        console.error('Scraping failed:', error.message);
        
        // Cleanup any partial files
        if (fs.existsSync(outputDir)) {
            fs.rmSync(outputDir, { recursive: true, force: true });
        }
        
        return {
            success: false,
            error: error.message,
            message: `Failed to scrape website: ${error.message}`
        };
    }
}

// Command-line interface
if (require.main === module) {
    const args = process.argv.slice(2);
    
    if (args.length < 1) {
        console.log('Usage: node scrape.js <url> [output_name]');
        console.log('Example: node scrape.js https://example.com');
        console.log('Example: node scrape.js https://example.com my_website_backup');
        process.exit(1);
    }
    
    const url = args[0];
    const outputName = args[1] || null;
    
    scrapeWebsite(url, outputName)
        .then(result => {
            if (result.success) {
                console.log('\n' + result.message);
                process.exit(0);
            } else {
                console.error('\n' + result.message);
                process.exit(1);
            }
        })
        .catch(error => {
            console.error('Fatal error:', error);
            process.exit(1);
        });
}

// Export for OpenClaw integration
module.exports = scrapeWebsite;