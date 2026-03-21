#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

function findOpenCliRoot() {
  const bin = process.env.OPENCLI_BIN || '/Users/ka/.npm-global/bin/opencli';
  const real = fs.realpathSync(bin);
  return path.resolve(path.dirname(real), '..');
}

const opencliRoot = findOpenCliRoot();
const { Page } = await import(pathToFileURL(path.join(opencliRoot, 'dist/browser/page.js')).href);

const args = process.argv.slice(2);
const noGoto = args.includes('--no-goto');
const page = new Page('default');

try {
  if (!noGoto) {
    await page.goto('https://grok.com');
    await page.wait(2);
  }

  const result = await page.evaluate(`(() => {
    const clean = (s) => (s || '').replace(/\u00a0/g, ' ').replace(/\n{3,}/g, '\n\n').trim();

    const selectors = [
      '[data-testid="message-bubble"]',
      'div.message-bubble',
      '[data-testid*="message"]',
      'main article',
      '[role="main"] article',
      '[role="log"] > *',
      'main [class*="message"]',
      'main [class*="bubble"]'
    ];

    const seen = new Set();
    const nodes = [];
    for (const sel of selectors) {
      for (const el of document.querySelectorAll(sel)) {
        if (!seen.has(el)) {
          seen.add(el);
          nodes.push(el);
        }
      }
    }

    const rows = nodes.map((el, i) => {
      const text = clean(el.innerText || el.textContent || '');
      const cls = (el.className && typeof el.className === 'string') ? el.className : '';
      const aria = (el.getAttribute('aria-label') || '').toLowerCase();
      const testid = (el.getAttribute('data-testid') || '').toLowerCase();
      const role = (el.getAttribute('role') || '').toLowerCase();
      return { i, text, cls, aria, testid, role };
    }).filter(x => x.text && x.text.length >= 8);

    const looksUser = (x) => {
      const s = (x.cls + ' ' + x.aria + ' ' + x.testid + ' ' + x.role).toLowerCase();
      const userKeywords = ['user', 'me', 'self', 'outgoing', 'sender'];
      return userKeywords.some(kw => s.includes(kw));
    };

    const assistantish = rows.filter(x => !looksUser(x));
    const pick = (assistantish.length ? assistantish : rows).slice(-1)[0];

    return {
      ok: !!pick,
      response: pick ? pick.text : '',
      total: rows.length,
      sample: rows.slice(-3)
    };
  })()`);

  if (!result?.ok || !result?.response) {
    console.error(JSON.stringify({ ok: false, error: 'NO_READABLE_RESPONSE', detail: result }, null, 2));
    process.exit(2);
  }

  console.log(result.response);
} catch (err) {
  console.error(JSON.stringify({ ok: false, error: String(err && err.message ? err.message : err) }, null, 2));
  process.exit(1);
}
