const { chromium } = require('playwright');

async function interceptApi(url, apiPattern = '/api/') {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const captured = [];

  page.on('response', async response => {
    if (response.url().includes(apiPattern) && response.status() === 200) {
      try {
        const data = await response.json();
        captured.push({
          url: response.url(),
          status: response.status(),
          data
        });
      } catch (e) {
        captured.push({
          url: response.url(),
          status: response.status(),
          text: await response.text()
        });
      }
    }
  });

  console.log(`Navigating to ${url}...`);
  await page.goto(url, { waitUntil: 'networkidle' });
  
  console.log(`\nCaptured ${captured.length} API responses:\n`);
  console.log(JSON.stringify(captured, null, 2));
  
  await browser.close();
  return captured;
}

const [url, pattern] = process.argv.slice(2);
if (!url) {
  console.error('Usage: node intercept-api.js <url> [api-pattern]');
  console.error('Example: node intercept-api.js https://example.com "/api/v1/"');
  process.exit(1);
}

interceptApi(url, pattern || '/api/');
