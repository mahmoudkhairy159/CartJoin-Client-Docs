'use client';

import { Dialog } from '@base-ui/react/dialog';
import { Icon } from '@/components/icon';
import { AppImage } from '@/components/app-image';
import { ScreenshotDialog } from '@/components/screenshot-dialog';
import type { GuideLanguage } from '@/lib/guide-language';

export type SystemScreenshotProps = { src: string; alt: string };

export function SystemScreenshot({ src, alt, lang, dimensions }: SystemScreenshotProps & {
  lang: GuideLanguage; dimensions?: { width: number; height: number };
}) {
  const arabic = lang === 'ar';
  return (
    <Dialog.Root>
      <figure className="system-screenshot not-prose">
        <Dialog.Trigger className="screenshot-trigger" aria-label={`${arabic ? 'تكبير' : 'Enlarge'}: ${alt}`}>
          <AppImage src={src} alt={alt} width={dimensions?.width} height={dimensions?.height} sizes="(max-width: 768px) 100vw, 800px" />
          <span className="guide-button screenshot-enlarge" aria-hidden><Icon name="fullscreen" />{arabic ? 'تكبير' : 'Enlarge'}</span>
        </Dialog.Trigger>
        <figcaption>{alt}</figcaption>
      </figure>
      <ScreenshotDialog lang={lang} title={alt}
        description={arabic ? 'صورة من النظام التجريبي. يمكنك التمرير لفحص التفاصيل' : 'Captured from the demo system. Scroll to inspect the details'}>
        <AppImage className="screenshot-full" src={src} alt={alt} width={dimensions?.width} height={dimensions?.height} sizes={dimensions ? `${dimensions.width}px` : '100vw'} priority />
      </ScreenshotDialog>
    </Dialog.Root>
  );
}
