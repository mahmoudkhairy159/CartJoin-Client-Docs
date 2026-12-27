import Link from 'next/link';
import type { ComponentProps } from 'react';

// A single page can have dozens of sidebar, language and article links in view.
// Keep Next navigation, but don't fetch every destination before a choice is made.
export default function GuideLink({ href, prefetch = false, ...props }: ComponentProps<'a'> & { prefetch?: boolean }) {
  if (!href) return <a {...props} />;
  return <Link href={href} prefetch={prefetch} {...props} />;
}
