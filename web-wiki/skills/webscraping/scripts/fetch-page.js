const { load } = require('cheerio');
const { chromium } = require('playwright');

async function fetchPage(url, selector) {
  let html;

  try {
    const response = await fetch(url);
    html = await response.text();
  } catch {
    const browser = await chromium.launch();
    const page = await browser.newPage();
    await page.goto(url);
    html = await page.content();
    await browser.close();
  }

  const $ = load(html);

  if (selector) {
    const elements = $(selector);
    const results = [];
    elements.each((_, el) => {
      results.push($(el).text().trim());
    });
    console.log(JSON.stringify(results, null, 2));
  } else {
    $('script, style, nav, footer, header').remove();
    console.log($('body').text().trim());
  }
}

const [url, selector] = process.argv.slice(2);
if (!url) {
  console.error('Usage: node fetch-page.js <url> [selector]');
  process.exit(1);
}

fetchPage(url, selector);
