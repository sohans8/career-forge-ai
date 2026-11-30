import React, { useEffect } from 'react';
import { createPortal } from 'react-dom';
import { Bot, X } from 'lucide-react';
import { useLang } from '../i18n/LanguageContext';
import { useMentor } from '../context/MentorContext';

/** Side-by-side view of 2-3 matched careers. */
export default function CompareModal({ careers, whyText, onClose }) {
  const { t } = useLang();
  const { setDraft, setWidgetOpen } = useMentor();

  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  const rows = [
    { key: 'cmp.match', render: (c) => <span className="text-lg font-black text-indigo-600">{c.match}%</span> },
    { key: 'cmp.field', render: (c) => c.domain || '—' },
    { key: 'cmp.why', render: (c) => whyText(c) },
    { key: 'cmp.route', render: (c) => c.route || '—' },
    { key: 'cmp.pay', render: (c) => c.salary || '—' },
    {
      key: 'cmp.skills',
      render: (c) => (
        <div className="flex flex-wrap gap-1.5">
          {(c.skills || []).map((s) => <span key={s} className="px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 text-[11px] font-bold">{s}</span>)}
        </div>
      ),
    },
  ];

  const ask = () => {
    setDraft(t('cmp.askText', { list: careers.map((c) => c.title).join(', ') }));
    setWidgetOpen(true);
    onClose();
  };

  // Rendered into <body>: the main panel uses backdrop-filter, which would otherwise trap a fixed overlay inside it.
  return createPortal(
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 bg-slate-950/60 backdrop-blur-sm" role="dialog" aria-modal="true"
      aria-label={t('cmp.title')} onClick={onClose}>
      <div className="w-full max-w-4xl max-h-[92vh] overflow-hidden bg-white rounded-[28px] shadow-2xl flex flex-col animate-scale-in" onClick={(e) => e.stopPropagation()}>
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h3 className="text-lg font-black text-slate-900">{t('cmp.title')}</h3>
          <button onClick={onClose} aria-label={t('cmp.close')} className="w-8 h-8 rounded-lg bg-slate-100 hover:bg-slate-200 flex items-center justify-center">
            <X className="w-4 h-4 text-slate-500" />
          </button>
        </div>
        <div className="overflow-auto p-4">
          <table className="w-full text-sm border-separate border-spacing-0">
            <thead>
              <tr>
                <th className="w-32" />
                {careers.map((c) => (
                  <th key={c.id || c.soc} className="text-left align-bottom p-3 font-black text-slate-900">
                    {c.title}
                    {c.is_goal && <span className="ml-2 px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 text-[10px] font-black uppercase">{t('dash.goalTag')}</span>}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.key}>
                  <td className="p-3 text-[11px] font-black text-slate-400 uppercase tracking-wider align-top border-t border-slate-100">{t(r.key)}</td>
                  {careers.map((c) => (
                    <td key={c.id || c.soc} className="p-3 text-slate-700 align-top border-t border-slate-100">{r.render(c)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="px-6 py-4 border-t border-slate-100">
          <button onClick={ask} className="flex items-center gap-2 px-5 py-2.5 rounded-2xl text-sm font-bold text-white"
            style={{ background: 'linear-gradient(135deg, #f97316, #ef4444)' }}>
            <Bot className="w-4 h-4" /> {t('cmp.ask')}
          </button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
