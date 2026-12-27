import defaultMdxComponents from 'fumadocs-ui/mdx';
import { Mermaid } from '@/components/mdx/mermaid';
import { SystemTour, type SystemTourProps } from '@/components/system-tour';
import { SystemScreenshot, type SystemScreenshotProps } from '@/components/system-screenshot';
import { source } from '@/lib/source';
import topics from '@/content/guide-topics.json';
import { FeatureLibrary } from '@/components/feature-library';
import { MdxImage } from '@/components/app-image';
import { guideTour, screenshotSize } from '@/lib/guide-media';
import type { GuideLanguage } from '@/lib/guide-language';
import type { MDXComponents } from 'mdx/types';

export function getMDXComponents(components?: MDXComponents, lang: GuideLanguage = 'en') {
  return {
    ...defaultMdxComponents,
    img: MdxImage,
    Mermaid,
    SystemTour: (props: SystemTourProps) => {
      const data = guideTour(props.tour, lang);
      return data && <SystemTour {...props} data={data} lang={lang} />;
    },
    SystemScreenshot: (props: SystemScreenshotProps) => (
      <SystemScreenshot {...props} lang={lang} dimensions={screenshotSize(props.src)} />
    ),
    FeatureLibrary: () => <FeatureLibrary lang={lang} topics={topics.map(topic => ({
      id: topic.features[0],
      title: topic.title[lang],
      features: topic.features.map(id => {
        const page = source.getPage([lang, 'features', id]);
        if (!page) throw new Error('Unknown guide ' + lang + '/features/' + id);
        const { title, roles, description } = page.data;
        return { id, roles: roles ?? [], title, description: description ?? '' };
      }),
    }))} />,
    ...components,
  } satisfies MDXComponents;
}

export const useMDXComponents = getMDXComponents;

declare global {
  type MDXProvidedComponents = ReturnType<typeof getMDXComponents>;
}
