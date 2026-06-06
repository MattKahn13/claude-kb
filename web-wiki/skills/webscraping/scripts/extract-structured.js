const { load } = require('cheerio');
const { chromium } = require('playwright');

async function extractStructured(url, selector) {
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
  const $elements = $(selector);
  const results = [];

  $elements.each((_, el) => {
    const $el = $(el);

    if ($el.is('table')) {
      const rows = [];
      $el.find('tr').each((i, row) => {
        if (i === 0) return;
        const cells = [];
        $(row).find('td, th').each((_, cell) => {
          cells.push($(cell).text().trim());
        });
        rows.push(cells);
      });
      results.push({ type: 'table', data: rows });
    } else if ($el.is('ul, ol')) {
      const items = [];
      $el.find('li').each((_, li) => {
        items.push($(li).text().trim());
      });
      results.push({ type: 'list', data: items });
    } else {
      const children = {};
      $el.children().each((_, child) => {
        const tag = $(child).prop('tagName').toLowerCase();
        const text = $(child).text().trim();
        if (text) children[tag] = text;
      });
      if (Object.keys(children).length > 1) {
        results.push(children);
      } else {
        results.push($el.text().trim());
      }
    }
  });

  console.log(JSON.stringify(results, null, 2));
}

const [url, selector] = process.argv.slice(2);
if (!url || !selector) {
  console.error('Usage: node extract-structured.js <url> <selector>');
  process.exit(1);
}

extractStructured(url, selector);
