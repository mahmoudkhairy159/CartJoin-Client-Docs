import { Dialog } from '@base-ui/react/dialog';
import type { ReactNode } from 'react';
import { Icon } from '@/components/icon';
import type { GuideLanguage } from '@/lib/guide-language';

type ScreenshotDialogProps = {
  lang: GuideLanguage;
  title: string;
  description: string;
  children: ReactNode;
  controls?: ReactNode;
};

export function ScreenshotDialog({ lang, title, description, children, controls }: ScreenshotDialogProps) {
  const arabic = lang === 'ar';
  return (
    <Dialog.Portal>
      <Dialog.Backdrop className="tour-modal-backdrop" />
      <Dialog.Popup className="tour-modal" lang={lang} dir={arabic ? 'rtl' : 'ltr'}>
        <div className="tour-modal-heading">
          <Dialog.Title>{title}</Dialog.Title>
          <Dialog.Close className="guide-button is-icon" aria-label={arabic ? 'إغلاق الصورة' : 'Close screenshot'}>
            <Icon name="close" size={20} />
          </Dialog.Close>
        </div>
        <Dialog.Description className="tour-modal-description" aria-live="polite">{description}</Dialog.Description>
        <div className="tour-modal-image-scroll" dir="ltr" tabIndex={0} role="region" aria-label={title}>
          {children}
        </div>
        {controls}
      </Dialog.Popup>
    </Dialog.Portal>
  );
}
