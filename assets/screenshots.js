const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

const BASE = 'https://salgateria.onrender.com';
const OUT = path.join(__dirname, 'screenshots');
const USER = 'admin';
const PASS = 'admin123';

const sizes = [
  { name: 'phone', width: 390, height: 844 },
  { name: 'tablet7', width: 600, height: 960 },
  { name: 'tablet10', width: 800, height: 1280 },
];

const pages = [
  { name: 'login', url: '/login', needsAuth: false },
  { name: 'dashboard', url: '/', needsAuth: true },
  { name: 'pdv', url: '/pdv', needsAuth: true },
  { name: 'vendas', url: '/vendas', needsAuth: true },
  { name: 'despesas', url: '/despesas', needsAuth: true },
  { name: 'estoque', url: '/estoque', needsAuth: true },
];

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({ headless: 'new', args: ['--no-sandbox'] });
  const page = await browser.newPage();

  console.log('Logging in...');
  await page.goto(BASE + '/login', { waitUntil: 'networkidle2', timeout: 30000 });
  await page.type('input[name="usuario"]', USER);
  await page.type('input[name="senha"]', PASS);
  await page.click('button[type="submit"]');
  await page.waitForNavigation({ waitUntil: 'networkidle2', timeout: 30000 });

  for (const size of sizes) {
    await page.setViewport({ width: size.width, height: size.height });
    for (const p of pages) {
      try {
        await page.goto(BASE + p.url, { waitUntil: 'networkidle2', timeout: 30000 });
        await new Promise(r => setTimeout(r, 1500));
        const fn = size.name + '-' + p.name + '.png';
        await page.screenshot({ path: path.join(OUT, fn), fullPage: false });
        console.log('OK ' + fn);
      } catch (e) {
        console.log('FAIL ' + fn + ': ' + e.message);
      }
    }
  }

  await browser.close();
  console.log('All screenshots done in ' + OUT);
}

main().catch(console.error);
