import { afterEach, expect, it, vi } from 'vitest';

const publicUrl = 'https://www.policyengine.org/us/child-tax-credit-2024-election-calculator';
const has = [{
  type: 'header',
  key: 'x-forwarded-host',
  value: 'vance-harris-ctc-comparison\\.vercel\\.app',
}];

afterEach(() => {
  vi.unstubAllEnvs();
});

it.each([
  { setting: 'unset', basePath: undefined },
  { setting: 'empty', basePath: '' },
])('defines canonical redirects with NEXT_PUBLIC_BASE_PATH $setting', async ({ basePath }) => {
  vi.stubEnv('NEXT_PUBLIC_BASE_PATH', basePath);
  vi.resetModules();
  const { default: nextConfig } = await import('../../next.config');

  expect(await nextConfig.redirects?.()).toEqual([
    { source: '/', basePath: false, has, destination: publicUrl, permanent: true },
    { source: '/', has, destination: publicUrl, permanent: true },
    { source: '/:path*', has, destination: `${publicUrl}/:path*`, permanent: true },
  ]);
});
