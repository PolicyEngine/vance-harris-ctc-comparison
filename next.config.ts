import type { NextConfig } from 'next';

const basePath = process.env.NEXT_PUBLIC_BASE_PATH !== undefined
  ? process.env.NEXT_PUBLIC_BASE_PATH
  : '/us/child-tax-credit-2024-election-calculator';

const PUBLIC_URL = 'https://www.policyengine.org/us/child-tax-credit-2024-election-calculator';
const directVisit = [{
  type: 'header' as const,
  key: 'x-forwarded-host',
  value: 'vance-harris-ctc-comparison\\.vercel\\.app',
}];

const nextConfig: NextConfig = {
  ...(basePath ? { basePath } : {}),
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
  async redirects() {
    return [
      // The host root is outside the basePath.
      { source: '/', basePath: false, has: directVisit, destination: PUBLIC_URL, permanent: true },
      // Match the bare basePath without adding a trailing-slash hop.
      { source: '/', has: directVisit, destination: PUBLIC_URL, permanent: true },
      { source: '/:path*', has: directVisit, destination: `${PUBLIC_URL}/:path*`, permanent: true },
    ];
  },
  // Mantine ships CJS interop and relies on browser globals.
  // Transpile so Next can render its components without ESM/CJS mismatch.
  transpilePackages: ['@mantine/core', '@mantine/hooks'],
  // Pin the workspace root so Turbopack does not silently pick up a stray
  // lockfile from a parent directory during local development or CI.
  turbopack: {
    root: process.cwd(),
  },
};

export default nextConfig;
