import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve('content/docs');
const baseUrl = (process.env.DOCS_BASE_URL ?? 'http://localhost:3100').replace(/\/$/, '');
const report = process.env.DOCS_ROUTE_REPORT ?? 'evidence/rendered-route-check.json';

function walk(directory) {
  return fs.readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const file = path.join(directory, entry.name);
    return entry.isDirectory() ? walk(file) : [file];
  });
}

// Each language has a landing page in app/[lang]/(home), outside the MDX tree.
const slugs = walk(root)
  .filter((file) => file.endsWith('.mdx'))
  .map((file) => path.relative(root, file).replaceAll('\\', '/').replace(/\.mdx$/, '').replace(/\/index$/, ''));
const pages = [...new Set(['ar', 'en', ...slugs])].sort();
const known = new Set(pages.map((slug) => '/docs/' + slug));
known.add('/docs');

async function checkPage(slug) {
  const response = await fetch(baseUrl + '/docs/' + slug);
  const html = await response.text();
  const links = Array.from(html.matchAll(/href="(\/docs\/(?:en|ar)[^"?#]*)/g), (match) => match[1]);
  const brokenLinks = [...new Set(links.filter((link) => !known.has(link)))];
  return { slug, status: response.status, brokenLinks };
}

const results = [];
let cursor = 0;
await Promise.all(Array.from({ length: 4 }, async () => {
  while (cursor < pages.length) {
    const index = cursor++;
    results[index] = await checkPage(pages[index]);
  }
}));

fs.writeFileSync(report, JSON.stringify(results, null, 2) + '\n');
const failed = results.filter((row) => row.status !== 200 || row.brokenLinks.length);
console.log(JSON.stringify({ pages: results.length, failed }, null, 2));
if (failed.length) process.exitCode = 1;
