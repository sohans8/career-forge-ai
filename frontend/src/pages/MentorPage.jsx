import React from 'react';
import MentorChat from '../components/MentorChat';
import { useProfile } from '../context/ProfileContext';
import { useLang } from '../i18n/LanguageContext';

export default function MentorPage() {
  const { profile } = useProfile();
  const { t } = useLang();
  return (
    <div className="pt-4 h-[calc(100vh-190px)] min-h-[480px] flex flex-col gap-3">
      {profile && (
        <div className="flex flex-wrap gap-2 text-xs font-bold">
          <span className="px-3 py-1 rounded-full bg-indigo-50 text-indigo-700">{t(`stage.${profile.stage}`)}</span>
          {profile.stream && <span className="px-3 py-1 rounded-full bg-indigo-50 text-indigo-700">{t(`stream.${profile.stream}`)}</span>}
          {profile.career_goal && <span className="px-3 py-1 rounded-full bg-orange-50 text-orange-700">{t('dash.goal', { goal: profile.career_goal })}</span>}
          <span className="text-slate-400 font-medium self-center">{t('mentor.personal')}</span>
        </div>
      )}
      <div className="flex-1 min-h-0 rounded-3xl border border-slate-200 bg-white overflow-hidden"><MentorChat /></div>
      <p className="text-[11px] text-slate-400">{t('mentor.disclaimer')}</p>
    </div>
  );
}
