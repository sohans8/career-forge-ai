import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { STRINGS } from './strings';

const KEY = 'cf_lang';
const LANGS = ['en', 'hi'];
const Ctx = createContext(null);

function initialLang() {
  try {
    const saved = localStorage.getItem(KEY);
    return LANGS.includes(saved) ? saved : 'en';
  } catch {
    return 'en';
  }
}

/** Replace {name}-style placeholders. Missing keys fall back to English, then to the key itself. */
function format(template, vars) {
  return Object.entries(vars || {}).reduce((s, [k, v]) => s.split(`{${k}}`).join(String(v ?? '')), template);
}

export function LanguageProvider({ children }) {
  const [lang, setLang] = useState(initialLang);

  useEffect(() => {
    try { localStorage.setItem(KEY, lang); } catch { /* private mode: keep in memory */ }
    document.documentElement.lang = lang;
  }, [lang]);

  const t = useCallback((key, vars) => format(STRINGS[lang]?.[key] ?? STRINGS.en[key] ?? key, vars), [lang]);
  const toggle = useCallback(() => setLang((l) => (l === 'en' ? 'hi' : 'en')), []);
  const value = useMemo(() => ({ lang, setLang, toggle, t }), [lang, toggle, t]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export const useLang = () => {
  const v = useContext(Ctx);
  if (!v) throw new Error('useLang must be used inside LanguageProvider');
  return v;
};

/** Small EN / हिं switch used in the header and on the landing screen. */
export function LanguageToggle({ dark = false }) {
  const { lang, setLang, t } = useLang();
  const base = 'px-2.5 py-1 rounded-lg text-xs font-black transition-colors';
  const on = dark ? 'bg-white text-indigo-700' : 'bg-indigo-600 text-white';
  const off = dark ? 'text-white/70 hover:text-white' : 'text-slate-500 hover:text-slate-800';
  return (
    <div role="group" aria-label={t('lang.aria')}
      className={`flex items-center gap-0.5 p-0.5 rounded-xl ${dark ? 'bg-white/10 border border-white/15' : 'bg-slate-100'}`}>
      <button type="button" onClick={() => setLang('en')} aria-pressed={lang === 'en'} className={`${base} ${lang === 'en' ? on : off}`}>EN</button>
      <button type="button" onClick={() => setLang('hi')} aria-pressed={lang === 'hi'} className={`${base} ${lang === 'hi' ? on : off}`}>हिं</button>
    </div>
  );
}
