'use client';

import { useState } from 'react';
import Link from '@/components/guide-link';
import { Icon } from '@/components/icon';
import type { GuideLanguage } from '@/lib/guide-language';
import { roles, roleName } from '@/lib/roles';
import { useGuideRole } from '@/components/role-picker';

type Feature = { id: string; roles: string[]; title: string; description: string };

type Topic = { id: string; title: string; features: Feature[] };

export function FeatureLibrary({ topics, lang }: { topics: Topic[]; lang: GuideLanguage }) {
  const ar = lang === 'ar';
  const { role, setRole } = useGuideRole();
  const [query, setQuery] = useState('');
  const search = query.trim().toLocaleLowerCase();
  const visible = topics.map(topic => ({
    ...topic,
    features: topic.features.filter(feature =>
      (!role || !feature.roles.length || feature.roles.includes(role)) &&
      (!search || (feature.title + ' ' + feature.description).toLocaleLowerCase().includes(search))),
  }));
  const count = visible.reduce((sum, topic) => sum + topic.features.length, 0);
  return <div className="feature-library not-prose">
    <div className="library-filter">
      <label className="library-search"><Icon name="search" size={20} /><span className="sr-only">{ar ? 'ابحث في الأدلة' : 'Search guides'}</span><input type="search" name="q" autoComplete="off" spellCheck={false} value={query} onChange={(event) => setQuery(event.target.value)} placeholder={ar ? 'ابحث عن مهمة، مثل: استرداد طلب…' : 'Search a task, e.g. refund an order…'} /></label>
      <div className="library-roles" role="group" aria-label={ar ? 'اختر دورك' : 'Choose your role'}>
        <button type="button" className="guide-choice" aria-pressed={!role} onClick={() => setRole(null)}>{ar ? 'كل الأدوار' : 'All roles'}</button>
        {roles.map((item) => <button key={item.code} type="button" className="guide-choice" aria-pressed={role === item.code} onClick={() => setRole(item.code)}>{roleName(item.code, lang)}</button>)}
      </div>
      <p className="library-count" aria-live="polite">{ar ? `عدد الأدلة: ${count}` : `${count} guides`}</p>
    </div>
    {visible.map(topic => topic.features.length > 0 && (
      <section id={'topic-' + topic.id} key={topic.id} className="library-topic">
        <h2>{topic.title}</h2>
        <div className="library-grid">
          {topic.features.map(feature => (
            <Link key={feature.id} href={'/' + lang + '/features/' + feature.id} className="guide-card">
              <span className="guide-card-title">{feature.title}<Icon name="arrow-right" /></span>
              <p>{feature.description}</p>
              <span className="guide-card-meta">{ar ? 'الشاشات والفيديو' : 'Screens and video'}</span>
            </Link>
          ))}
        </div>
      </section>
    ))}
    {count === 0 && <div className="library-empty"><h2>{ar ? 'لا توجد أدلة تطابق بحثك' : 'No matching guides'}</h2><p>{ar ? 'جرّب كلمات بحث أخرى أو اعرض أدلة كل الأدوار.' : 'Try different search terms or show guides for all roles.'}</p><button type="button" className="guide-button" onClick={() => { setQuery(''); setRole(null); }}>{ar ? 'عرض كل الأدلة' : 'Show all guides'}</button></div>}
  </div>;
}
