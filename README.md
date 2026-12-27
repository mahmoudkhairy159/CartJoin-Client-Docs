# CartJoin Client Docs

[![Guide checks](https://github.com/mahmoudkhairy159/CartJoin-Client-Docs/actions/workflows/guides.yml/badge.svg?branch=master)](https://github.com/mahmoudkhairy159/CartJoin-Client-Docs/actions/workflows/guides.yml)

CartJoin guides show customers, vendors, store operators and platform administrators how to use the marketplace in English and Arabic. The site uses **Next.js, React, Fumadocs, MDX and Mermaid** with right-to-left navigation for Arabic.

[Storefront](https://cartjoin.com) · [Merchant platform](https://platform.cartjoin.com/)

[English introduction](content/docs/en/start.mdx) · [ابدأ هنا](content/docs/ar/start.mdx) · [Laravel API](https://github.com/mahmoudkhairy159/CartJoin-Backend) · [Angular storefront](https://github.com/mahmoudkhairy159/CartJoin-Storefront-Frontend)


## Try it live — demo accounts

Every surface is deployed and bilingual (English / Arabic). Log in with these demo accounts:

| Surface | Link | Login (identity) | Password |
| --- | --- | --- | --- |
| Storefront — shop as a customer | [cartjoin.com](https://cartjoin.com) | `demo.user@cartjoin.test` | `Cartjoin@12345` |
| Admin dashboard | [admin.cartjoin.com](https://admin.cartjoin.com) | `demo.admin@cartjoin.test` | `Cartjoin@12345` |
| Tenant dashboard | [tenant.cartjoin.com](https://tenant.cartjoin.com) | `demo.tenant@cartjoin.test` | `Cartjoin@12345` |
| Vendor dashboard | [vendor.cartjoin.com](https://vendor.cartjoin.com) | `demo.vendor@cartjoin.test` | `Cartjoin@12345` |
| API | [app.cartjoin.com](https://app.cartjoin.com) | — | — |
| Merchant onboarding | [platform.cartjoin.com/en](https://platform.cartjoin.com/en) | — | — |
| Client guides | [docs.cartjoin.com/docs/en](https://docs.cartjoin.com/docs/en) | — | — |

The storefront login accepts the demo email or any registered mobile. Data resets with each deployment — create your own test orders freely.


## Follow a checkout in both languages

The customer chooses one delivery option. Vendors can ship their parcels separately, while the customer pays a single invoice.

| [Checkout guide in English](content/docs/en/features/checkout.mdx) | [دليل إتمام الطلب بالعربية](content/docs/ar/features/checkout.mdx) |
| --- | --- |
| ![Delivery and pickup choices in English](public/screenshots/checkout-delivery-quote-en.webp) | ![خيارات التوصيل والاستلام بالعربية](public/screenshots/checkout-delivery-quote-ar.webp) |

Follow the [order split](content/docs/en/features/orders.mdx), [invoice](content/docs/en/features/invoices.mdx) and [payment](content/docs/en/features/payments.mdx), or see how the [checkout service](https://github.com/mahmoudkhairy159/CartJoin-Backend/blob/master/Modules/Invoice/App/Services/CheckoutService.php) records the transaction.

## Coverage

<!-- coverage:start -->
- **260 MDX pages** across English and Arabic, including 59 capability guides per language.
- **108 interactive tours**, 162 video files and 60 Mermaid diagram blocks.
<!-- coverage:end -->

The page total includes role handbooks, indexes, source evidence and planning material. The [roadmap](content/docs/en/roadmap/index.mdx) distinguishes plans from released functionality.

- Localized dashboard captures with interactive explanations and magnification.
- Screenshot tours with captions and transcripts in both languages.
- Marketplace service policies, acceptance, cases, review and appeal, with separate tenant, vendor and platform walkthroughs.
- Product publication review, correction, resubmission, withdrawal and tenant import reports, with three role-specific interactive tours.
- Packing allocations, explicit confirmation/reopen/void, safe empty parcels and read-only platform oversight, with an EN/AR interactive walkthrough. Packing is separate from dispatch, delivery and payment.
- Searchable capabilities, role-based navigation, language switching and light/dark themes.

Coverage includes catalog, inventory, checkout, vendor-split orders, invoices, payments, shipping, returns, refunds, marketing, rewards, settlements, support and platform operations.

## Run locally

Install [Bun](https://bun.sh/) and a Node.js version compatible with the installed Next.js release.

```sh
git clone https://github.com/mahmoudkhairy159/CartJoin-Client-Docs.git
cd CartJoin-Client-Docs
bun install --frozen-lockfile
bun run dev
```

Open [http://localhost:3100/docs](http://localhost:3100/docs).

The docs app runs independently of the CartJoin backend and dashboards. No credentials or environment variables are required to read the included guides and media. Python and FFmpeg are only needed for source extraction or media regeneration.

Public guide URLs use `/docs/en` and `/docs/ar`. Articles declare their canonical URL and published language counterparts and are listed in `/docs/sitemap.xml`. Set `DOCS_PUBLIC_ORIGIN` at build time when releasing to an origin other than the CartJoin platform host.

## Guide entry points

| Role | English | العربية |
| --- | --- | --- |
| Platform admin | `/docs/en/roles/admin` | `/docs/ar/roles/admin` |
| Tenant operator | `/docs/en/roles/tenant` | `/docs/ar/roles/tenant` |
| Vendor | `/docs/en/roles/vendor` | `/docs/ar/roles/vendor` |
| Customer | `/docs/en/roles/customer` | `/docs/ar/roles/customer` |

The capability library lives at `/docs/en/features` and `/docs/ar/features`. The visual learning hub lives at `/docs/en/learn` and `/docs/ar/learn`.

The planning roadmap starts at `/docs/en/roadmap` and `/docs/ar/roadmap`. Central customers use one account across tenants; customer `tenant_id` records first-signup attribution only, while commerce retains tenant ownership. Later roadmap phases remain distinct from implemented features.

## Validate and build

```sh
bun run docs:check
bun run types:check
bun run build
```

With a docs server running on port 3100:

```sh
node scripts/check-rendered-routes.mjs
```

This fetches the English and Arabic homepages and every MDX page, then checks their internal guide links. Set `DOCS_BASE_URL` to the server origin if its port differs. Set `DOCS_ROUTE_REPORT` to a local JSON path to keep the recorded report unchanged.

For changes to the screenshot viewer, run `node --test scripts/check-tour-viewer.cjs` against the running site. The browser checks use the same `DOCS_BASE_URL`. They require Playwright and Chromium in the test environment. To reuse an existing Playwright installation, set `NODE_PATH` to its `node_modules` directory. Set `PLAYWRIGHT_CHANNEL=chrome` to run with installed Chrome. The checks cover English and Arabic callouts, keyboard navigation, focus restoration and small viewports with normal and reduced motion.

The [guide workflow](.github/workflows/guides.yml) runs `node scripts/check-docs.mjs` with Node 24. It checks language parity, guide structure, links, screenshots, captions, tours and route coverage without installing application dependencies. Rendering, playback and application tests run separately.

After adding or removing guides, videos, tours or diagrams, run `node scripts/check-docs.mjs --write-summary` to refresh the coverage figures above.

The library includes every capability once. Add new IDs to `content/guide-topics.json` and keep the two MDX frontmatters aligned. The content check flags missing or duplicate entries. The server selects only the current page’s localized tour steps and screenshot dimensions. Opening a video disclosure loads its poster and captions. Diagrams render as they approach the viewport.

The build includes screenshots, videos, captions and Next.js static assets in `.next/standalone`. Deploy this complete directory and start its server. For example, from the repository root in PowerShell:

```powershell
$env:PORT = '3100'
node .next/standalone/server.js
```

Generate media before starting the production server so its asset inventory includes new files. Stop the development preview before running a production build for verification.

## Repository structure

| Path | Purpose |
| --- | --- |
| `app/` | Routes, layouts, fonts and shared styles |
| `components/` | Navigation, role controls, screenshots, tours and diagrams |
| `content/docs/en/` | English MDX guides |
| `content/docs/ar/` | Arabic MDX guides |
| `content/system-tours.json` | Bilingual tour steps, explanations and media settings |
| `content/guide-topics.json` | Capability groups. Titles, descriptions and audiences come from the localized MDX frontmatter. |
| `public/screenshots/` | Dashboard screenshots used in the guides |
| `public/videos/` | MP4 tours, posters and WebVTT captions |
| `scripts/` | Content checks, source extraction and video generation |
| `evidence/` | Source/capture metadata and verification records |

## Maintain the guides

1. Review changes in the relevant CartJoin source repository and dashboard.
2. Update English and Arabic together. Distinguish observed behavior from planned or unverified behavior.
3. Refresh affected screenshots, explanations and videos. Keep credentials, payment secrets and unrelated personal records out of captures.
4. Update the coverage summary if needed, run the checks and inspect both languages in the browser.

MDX links use canonical language-root paths such as `/en/workflows/commerce`; the app adds `/docs`. Run `python scripts/canonicalize-links.py` to normalize generated guide links.

Role selection filters documentation navigation; it does not implement application authorization. Actual permissions and record states determine the actions available in the dashboards.

### Source evidence

Run `python scripts/source-inventory.py --check` to compare Angular entry routes, customer account routes and child route files with the saved inventory. It checks both languages without writing files. The separate merchant platform has its own onboarding and account guides.

When navigation changes, review the route definitions and feature assignments first. Run `python scripts/source-inventory.py --routes-only` to update the four navigation snapshots and their source commits. This preserves the original backend evidence and authored guides. Update the affected role tables, feature screen maps and coverage counts in both languages. Run `bun run docs:check` to compare these tables with the refreshed inventory, then rerun the source check. A clean checkout of the guide repository alone can run the table checks in CI.

Keep `CartJoin-Admin-Dashboard-Frontend`, `CartJoin-Tenant-Dashboard-Frontend`, `CartJoin-Vendor-Dashboard-Frontend` and `CartJoin-Storefront-Frontend` beside this repository. If the storefront folder is named `CartJoin-Customer-Frontend`, the script uses it when the canonical folder is absent. The inventory always records `CartJoin-Storefront-Frontend`. Running the docs app itself requires no sibling checkouts.

To refresh evidence, also check out `CartJoin-Backend` and `CartJoin-Platform-Frontend` alongside the frontends. Use `python scripts/source-inventory.py --inventory-only` to replace only `evidence/source-inventory.json`. Running the script without flags also rewrites source appendices, route tables and coverage sections. Review the diff and preserve authored additions. Recorded commits identify the source reviewed and do not establish what is deployed.

### Screenshots and videos

Tours live in `content/system-tours.json`. Focus rectangles use percentages of the source image. Update `content/screenshot-sizes.json` when replacing images.

Install Python, Pillow and FFmpeg to regenerate clips. The current builder uses Windows Segoe UI at `C:/Windows/Fonts/segoeui.ttf`.

```sh
python scripts/build-tours.py
# Or regenerate selected tours:
python scripts/build-tours.py customer-discover tenant-orders vendor-earnings
```

Feature and role overviews use 12 seconds per screen; detailed task tours use 10 seconds per step. Videos are silent illustrations assembled from real demo screenshots, not recordings proving that a transaction completed. Captions and transcripts explain each screen in English and Arabic.

Capture dates and verification limits appear in the bilingual coverage pages and [verification record](evidence/verification.md). Demo balances, policies and counts are illustrative. Raw capture-session text and local runtime files are excluded from Git.

## Credits

Adapted from an existing Fumadocs documentation template for CartJoin. UI refinement follows [unslop](https://heydamir.design/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), licensed CC BY 4.0. IBM Plex font files retain their bundled OFL license in `app/fonts/plex/`.

---

دليل استخدام كارت جوين بالعربية والإنجليزية لإدارة المنصة وإدارة المتجر والبائع والعميل، مع صور تفاعلية وجولات فيديو مترجمة وقواعد العمل وتدفق البيانات. ابدأ من `/docs/ar/start` بعد تشغيل التطبيق.

The development billing and application guides include language-matched screenshots and 24/32-second walkthroughs. Test prices are examples; no live payment or deployment is included. Regenerate source evidence with `python scripts/source-inventory.py --inventory-only` to preserve authored business guides.

The customer payment guide adds language-matched local test-payment screens and two 32-second walkthroughs for pending, paid and cancelled invoices. A definitive online decline keeps the order open for a retry on the same invoice until the retry window closes; credit notes show real references and amounts, with refund status remaining authoritative for returned funds.
