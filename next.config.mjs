import { createMDX } from 'fumadocs-mdx/next';
const withMDX = createMDX();

// Older guides linked these short names before captures were shared across tours.
const screenshotAliases = {
  'admin-dashboard': 'admin-screen-dashboards',
  'admin-orders': 'admin-screen-orders',
  'admin-tenants': 'admin-screen-tenants',
  'customer-account-overview': 'customer-screen-dashboards',
  'customer-invoice-detail': 'customer-screen-invoices',
  'tenant-attributes': 'tenant-screen-attributes',
  'tenant-coupons': 'tenant-screen-coupons',
  'tenant-dashboard': 'tenant-screen-dashboards',
  'tenant-pricing': 'tenant-screen-pricing',
  'tenant-products': 'tenant-screen-products',
  'tenant-promotions': 'tenant-screen-promotions',
  'tenant-returns': 'tenant-screen-returns',
  'vendor-dashboard': 'vendor-screen-dashboards',
  'vendor-profile': 'vendor-screen-vendor-profile',
  'vendor-settings': 'vendor-screen-settings',
  'vendor-staff': 'vendor-screen-team',
  'customer-account': 'customer-screen-dashboards',
  'customer-marketing-consent-en': 'customer-review-feedback-en-allowed',
  'customer-marketing-consent-enabled-en': 'customer-review-feedback-en-allowed',
  'customer-marketing-consent-ar': 'customer-review-feedback-ar-allowed',
  'customer-marketing-consent-enabled-ar': 'customer-review-feedback-ar-allowed',
};

export default withMDX({
  reactStrictMode:true, basePath:'/docs', output:'standalone', env:{NEXT_PUBLIC_BASE_PATH:'/docs'},
  images: { qualities: [86] },
  async redirects() {
    return [
      { source: '/', destination: '/en', permanent: true },

      ...Object.entries(screenshotAliases).map(([from, to]) => ({
        source: '/screenshots/' + from + '.webp',
        destination: '/screenshots/' + to + '.webp',
        permanent: true,
      })),
      // Existing links to retired clips resolve to the maintained localized edition.
      ...['checkout', 'coupons', 'flash-sales', 'promotions'].flatMap(slug =>
        ['poster.webp', 'tour.mp4'].map(file => ({
          source: '/videos/feature-' + slug + '-' + file,
          destination: '/videos/feature-' + slug + '-en-' + file,
          permanent: true,
        }))),
      ...['en', 'ar'].flatMap(lang => ['-tour.mp4', '.vtt'].map(file => ({
        source: '/videos/customer-marketing-consent-' + lang + file,
        destination: '/videos/customer-review-feedback-' + lang + file,
        permanent: true,
      }))),
      ...['commerce', 'money', 'onboarding'].map((slug) => ({
        source: `/:lang(en|ar)/${slug}`,
        destination: `/:lang/workflows/${slug}`,
        permanent: true,
      })),
    ];
  },
});
