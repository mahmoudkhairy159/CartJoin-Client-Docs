import tourData from '@/content/system-tours.json';
import screenshotSizes from '@/content/screenshot-sizes.json';
import type { GuideLanguage } from './guide-language';

type Copy = Record<GuideLanguage, string>;
type Step = { image: string; imageAr?: string; focus: number[]; focusAr?: number[]; title: Copy; body: Copy; guide: string };
type Tour = { title: Copy; intro: Copy; video: boolean; localizedVideo?: boolean; steps: Step[]; secondsPerStep?: number; provenance?: Copy };
const tours: Record<string, Tour> = tourData;
const sizes: Record<string, { width: number; height: number }> = screenshotSizes;

export function screenshotSize(src: string) {
  return sizes[src.split('/screenshots/').at(-1) ?? src];
}

// Called while rendering MDX on the server. A reader only needs this tour in the current language.
export function guideTour(id: string, lang: GuideLanguage) {
  const data = tours[id];
  if (!data) return null;
  return {
    title: data.title[lang],
    intro: data.intro[lang],
    videoName: data.video ? (data.localizedVideo ? id + '-' + lang : id) : null,
    duration: data.steps.length * (data.secondsPerStep ?? 10),
    provenance: data.provenance?.[lang],
    steps: data.steps.map(step => {
      const image = lang === 'ar' && step.imageAr ? step.imageAr : step.image;
      return {
        image,
        dimensions: screenshotSize(image),
        focus: lang === 'ar' && step.focusAr ? step.focusAr : step.focus,
        title: step.title[lang],
        body: step.body[lang],
        guide: step.guide,
      };
    }),
  };
}

export type GuideTour = NonNullable<ReturnType<typeof guideTour>>;
