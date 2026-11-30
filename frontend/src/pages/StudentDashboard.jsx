import React, { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowRight, Bot, Check, Download, FileText, GitCompare, Loader2, Map, Sparkles, Wand2 } from 'lucide-react';
import { ScoreGauge } from './ResumePage';
import { useProfile } from '../context/ProfileContext';
import { useMentor } from '../context/MentorContext';
import { useLang } from '../i18n/LanguageContext';
import { getExplanation, getGuidance } from '../services/api';
import CompareModal from '../components/CompareModal';
import { buildReportHtml, printReport } from '../utils/report';

const MAX_COMPARE = 3;

// Hindi versions of the backend's next actions (English comes straight from the API).
const STREAM_ACTIONS_HI = {
  'after_10th|science_pcm': '11वीं Science (PCM) के लिए जूनियर कॉलेज चुनें और 11वीं से JEE / MHT-CET की तैयारी शुरू करें।',
  'after_10th|science_pcb': '11वीं Science (PCB) के लिए जूनियर कॉलेज चुनें और 11वीं से NEET की तैयारी शुरू करें।',
  'after_10th|commerce': 'हो सके तो 11वीं Commerce गणित के साथ लें; इससे CA, अर्थशास्त्र और एनालिटिक्स के रास्ते खुले रहते हैं।',
  'after_10th|arts': 'अपने लक्ष्य के हिसाब से 11वीं Arts के विषय चुनें (जैसे Psychology, Economics, Fine Arts) और डिज़ाइन पसंद हो तो पोर्टफ़ोलियो बनाना शुरू करें।',
  'after_10th|diploma': 'अपने पास के पॉलिटेक्निक में आपकी पसंद की ब्रांच देखें और डिप्लोमा CAP एडमिशन की तारीख़ें नोट करें।',
  'after_10th|iti': 'पास का सरकारी ITI खोजें और NCVT MIS पोर्टल पर ट्रेड (Electrician, Fitter, COPA) की तुलना करें।',
  'after_10th|vocational': 'Skill India Digital पोर्टल पर अपने क्षेत्र के छोटे NSQF कोर्स देखें।',
  'after_12th|science_pcm': 'अपने कोर्स के लिए JEE Main, MHT-CET और दूसरी प्रवेश परीक्षाओं की तारीख़ें नोट करें और हर हफ़्ते मॉक टेस्ट दें।',
  'after_12th|science_pcb': 'NEET-UG के लिए रजिस्टर करें और B.Pharm, B.Sc Nursing, Biotech जैसे दूसरे विकल्प भी तैयार रखें।',
  'after_12th|commerce': 'CA / CS रजिस्ट्रेशन या CUET-UG से B.Com / BBA में से चुनें और आख़िरी तारीख़ से पहले रजिस्टर करें।',
  'after_12th|arts': 'अपनी पसंद के करियर के लिए CUET-UG, CLAT और डिज़ाइन प्रवेश परीक्षा (NID, NIFT, UCEED) की तारीख़ें देखें।',
};
const STAGE_ACTIONS_HI = {
  after_10th: 'रोडमैप एक्सप्लोरर में 11वीं-12वीं की स्ट्रीम और डिप्लोमा विकल्पों की तुलना करें।',
  after_12th: 'कॉलेज फ़ाइंडर से अपने कोर्स के लिए 5 कॉलेज चुनें।',
  after_diploma: 'रोडमैप एक्सप्लोरर में अपनी ब्रांच के लिए DSE और SSC JE / RRB JE की तुलना करें।',
};

function nextActionsFor(lang, g, profile) {
  if (lang !== 'hi') return g.next_actions || [];
  const out = [];
  const first = g.top_careers?.[0];
  if (first?.route) out.push(`${first.title} बनने का रास्ता: ${first.route.replace(/\.$/, '')}।`);
  out.push(STREAM_ACTIONS_HI[`${profile.stage}|${profile.stream}`] || STAGE_ACTIONS_HI[profile.stage] || '');
  const second = g.top_careers?.[1];
  if (g.suggested_resume_role) out.push(`Resume Studio में ${g.suggested_resume_role} रोल के लिए अपना रिज़्यूमे अपलोड करें और सीखने की चेकलिस्ट पूरी करें।`);
  else if (first && second) out.push(`AI मेंटर से अपनी प्रोफ़ाइल के लिए ${first.title} और ${second.title} की तुलना पूछें।`);
  return out.filter(Boolean);
}

function Card({ title, icon: Icon, children, action, onAction, className = '' }) {
  return (
    <section className={`rounded-3xl border border-slate-200 bg-white p-5 flex flex-col ${className}`}>
      <div className="flex items-center justify-between mb-3 gap-2">
        <h3 className="flex items-center gap-2 font-black text-slate-900"><Icon className="w-4 h-4 text-indigo-500" />{title}</h3>
        {action && <button onClick={onAction} className="flex items-center gap-1 text-xs font-bold text-indigo-600 hover:underline shrink-0">{action}<ArrowRight className="w-3 h-3" /></button>}
      </div>
      {children}
    </section>
  );
}

export default function StudentDashboard({ go, openWizard }) {
  const { name, profile, guidance, resume, roadmapDone, checklist, patch } = useProfile();
  const { setWidgetOpen } = useMentor();
  const { lang, t } = useLang();
  const [retrying, setRetrying] = useState(false);
  const [explain, setExplain] = useState({ key: '', text: '', ai: false, loading: false, failed: false });
  const [selected, setSelected] = useState([]);
  const [comparing, setComparing] = useState(false);

  // Fetch recommendations if the profile was saved while the server was unreachable, or if the
  // saved ones come from an older version (no route / why fields).
  const outdated = guidance?.top_careers?.length > 0 && guidance.top_careers[0].route === undefined;
  const refreshed = useRef(false);
  useEffect(() => {
    if (profile && (!guidance || (outdated && !refreshed.current)) && !retrying) {
      refreshed.current = true;
      setRetrying(true);
      getGuidance({ ...profile, name }).then((g) => patch({ guidance: g })).catch(() => {}).finally(() => setRetrying(false));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [profile, guidance, outdated]);

  // Personal explanation, once per profile and language. If the server cannot provide it
  // (old backend, offline), the card simply stays hidden.
  const explainKey = profile && guidance && !outdated ? `${lang}|${JSON.stringify(profile)}` : '';
  useEffect(() => {
    if (!explainKey || explain.key === explainKey) return;
    let live = true;
    setExplain({ key: explainKey, text: '', ai: false, loading: true, failed: false });
    getExplanation({ ...profile, name, lang })
      .then((r) => live && setExplain({ key: explainKey, text: r.explanation || '', ai: !!r.llm_used, loading: false, failed: !r.explanation }))
      .catch(() => live && setExplain({ key: explainKey, text: '', ai: false, loading: false, failed: true }));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [explainKey]);

  // Clear the comparison when the careers change.
  useEffect(() => { setSelected([]); }, [guidance]);

  /** "Why it fits" in the current language, built from the structured reasons when available. */
  const whyText = useCallback((c) => {
    const w = c.why_parts;
    if (!w || lang === 'en') return c.why || '';
    const parts = [];
    const joinWord = ` ${t('why.and')} `;
    if (w.interests?.length) {
      parts.push(t(w.interests.length > 1 ? 'why.interests' : 'why.interest', { list: w.interests.map((i) => t(`interest.${i}`)).join(joinWord) }));
    }
    if (w.strengths?.length) {
      const list = w.strengths.slice(0, 2).map((s) => t(`strength.${s}`)).join(', ');
      parts.push(t(w.strengths.length > 1 ? 'why.strengths' : 'why.strength', { list }));
    }
    if (w.goal) parts.push(t('why.goal'));
    if (w.stream) parts.push(t('why.stream', { stream: t(`stream.${w.stream}`) }));
    return (parts.length ? parts.join(', ') : t('why.default')) + '।';
  }, [lang, t]);

  if (!profile) {
    return (
      <div className="pt-10 text-center">
        <Sparkles className="w-10 h-10 text-indigo-400 mx-auto mb-3" />
        <h3 className="text-xl font-black text-slate-900">{t('dash.emptyTitle')}</h3>
        <p className="text-sm text-slate-500 mt-1 mb-5">{t('dash.emptyText')}</p>
        <button onClick={openWizard} className="px-6 py-3 rounded-2xl text-sm font-bold text-white bg-indigo-600">{t('dash.startQuiz')}</button>
      </div>
    );
  }

  const g = guidance;
  const doneNodes = Object.values(roadmapDone).filter(Boolean).length;
  const doneTasks = Object.values(checklist).filter(Boolean).length;
  const careers = g?.top_careers || [];
  const keyOf = (c) => c.id || c.soc;
  const toggleCompare = (c) => setSelected((s) => (s.includes(keyOf(c)) ? s.filter((k) => k !== keyOf(c)) : s.length >= MAX_COMPARE ? s : [...s, keyOf(c)]));
  const compareList = careers.filter((c) => selected.includes(keyOf(c)));
  const streamLabel = profile.stream ? (t(`stream.${profile.stream}`) === `stream.${profile.stream}` ? profile.stream.replace(/_/g, ' ') : t(`stream.${profile.stream}`)) : '';

  const downloadReport = () => {
    const reportGuidance = { ...g, next_actions: nextActionsFor(lang, g, profile) };
    printReport(buildReportHtml({ t, lang, name, profile, guidance: reportGuidance, explanation: explain.text, whyText }));
  };

  return (
    <div className="pt-4 space-y-4">
      <div className="rounded-3xl p-6 text-white flex flex-wrap items-center justify-between gap-4" style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)' }}>
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-indigo-200">{t(`stage.${profile.stage}`)}{streamLabel ? ` · ${streamLabel}` : ''}</p>
          <h3 className="text-2xl font-black mt-1">{t('dash.goal', { goal: profile.career_goal })}</h3>
          <p className="text-sm text-indigo-100 mt-1">
            {t('dash.progress', {
              nodes: doneNodes, nodeWord: t(doneNodes === 1 ? 'dash.step' : 'dash.steps'),
              tasks: doneTasks, taskWord: t(doneTasks === 1 ? 'dash.task' : 'dash.tasks'),
            })}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {g && careers.length > 0 && (
            <button onClick={downloadReport} className="flex items-center gap-1.5 px-4 py-2 rounded-xl bg-white text-indigo-700 hover:bg-indigo-50 text-xs font-bold">
              <Download className="w-3.5 h-3.5" /> {t('dash.pdf')}
            </button>
          )}
          <button onClick={openWizard} className="px-4 py-2 rounded-xl bg-white/15 hover:bg-white/25 text-xs font-bold">{t('dash.edit')}</button>
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title={t('dash.roadmap')} icon={Map} action={t('dash.openExplorer')} onAction={() => go('roadmap')}>
          {g?.recommended_roadmap.paths.length ? (
            <ul className="space-y-2">
              {g.recommended_roadmap.paths.map((p) => (
                <li key={p.id} className="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <p className="text-sm font-bold text-slate-800">{roadmapDone[p.id] ? '✓ ' : ''}{p.title}</p>
                  <p className="text-xs text-slate-500">
                    {[p.duration && p.duration !== '-' ? p.duration : null, p.entrance_exams.slice(0, 2).join(', ') || null].filter(Boolean).join(' · ')}
                  </p>
                </li>
              ))}
            </ul>
          ) : <p className="text-sm text-slate-400">{retrying ? t('dash.loading') : t('dash.browse')}</p>}
        </Card>

        <Card title={t('dash.mentor')} icon={Bot} action={t('dash.openChat')} onAction={() => go('mentor')}>
          <p className="text-sm text-slate-600 mb-3">{t('dash.mentorText')}</p>
          <button onClick={() => setWidgetOpen(true)} className="mt-auto py-2.5 rounded-xl bg-orange-50 text-orange-700 text-sm font-bold hover:bg-orange-100">{t('dash.quick')}</button>
        </Card>

        <Card title={t('dash.resume')} icon={FileText} action={t('dash.resumeStudio')} onAction={() => go('resume')}>
          {resume ? (
            <div className="flex items-center gap-4"><ScoreGauge score={resume.score} size={110} /><p className="text-xs text-slate-500">{t('dash.resumeFor', { role: resume.role })}<br />{new Date(resume.at).toLocaleDateString()}</p></div>
          ) : (
            <p className="text-sm text-slate-500">{t('dash.resumeEmpty', { role: g?.suggested_resume_role ? t('dash.resumeEmptyRole', { role: g.suggested_resume_role }) : '' })}</p>
          )}
        </Card>
      </div>

      {g && (explain.loading || explain.text) && (
        <section className="rounded-3xl border border-indigo-100 p-5" style={{ background: 'linear-gradient(135deg, #eef2ff, #faf5ff)' }} aria-live="polite">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <h3 className="flex items-center gap-2 font-black text-slate-900"><Wand2 className="w-4 h-4 text-indigo-500" />{t('dash.why')}</h3>
            {!explain.loading && <span className="text-[11px] font-bold text-indigo-500">{explain.ai ? t('dash.whyAi') : t('dash.whySummary')}</span>}
          </div>
          {explain.loading
            ? <p className="flex items-center gap-2 text-sm text-slate-500"><Loader2 className="w-4 h-4 animate-spin" />{t('dash.whyLoading')}</p>
            : <p className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">{explain.text}</p>}
        </section>
      )}

      {g && (
        <div className="grid lg:grid-cols-2 gap-4">
          <Card title={t('dash.top')} icon={Sparkles}>
            {careers.length > 1 && (
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3 -mt-1">
                <p className="text-xs text-slate-500">{t('dash.compareHint')}</p>
                <button onClick={() => setComparing(true)} disabled={compareList.length < 2}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-600 text-white text-xs font-bold disabled:opacity-40">
                  <GitCompare className="w-3.5 h-3.5" /> {t('dash.compareN', { n: compareList.length || '' }).replace('  ', ' ')}
                </button>
              </div>
            )}
            <ul className="space-y-3">
              {careers.map((c) => {
                const isSel = selected.includes(keyOf(c));
                return (
                  <li key={keyOf(c)} className={`p-3 rounded-2xl border ${isSel ? 'border-indigo-300 bg-indigo-50/60' : 'border-slate-100 bg-slate-50/60'}`}>
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <p className="text-sm font-bold text-slate-800 leading-snug">
                          {c.title}
                          {c.is_goal && <span className="ml-2 align-middle px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 text-[10px] font-black uppercase tracking-wide">{t('dash.goalTag')}</span>}
                        </p>
                        {c.domain && <p className="text-[11px] font-semibold text-indigo-500 uppercase tracking-wide mt-0.5">{c.domain}</p>}
                      </div>
                      <span className="text-sm font-black text-indigo-600 shrink-0">{c.match}%</span>
                    </div>
                    <div className="h-1.5 rounded-full bg-slate-200/70 mt-2"><div className="h-1.5 rounded-full bg-indigo-500" style={{ width: `${c.match}%` }} /></div>
                    {whyText(c) && <p className="text-xs text-slate-600 mt-2">{whyText(c)}</p>}
                    {c.route && <p className="text-xs text-slate-500 mt-1"><span className="font-bold text-slate-600">{t('dash.route')}: </span>{c.route}</p>}
                    {c.salary && <p className="text-xs text-slate-500 mt-0.5"><span className="font-bold text-slate-600">{t('dash.pay')}: </span>{c.salary}</p>}
                    {careers.length > 1 && (
                      <button onClick={() => toggleCompare(c)} aria-pressed={isSel}
                        disabled={!isSel && selected.length >= MAX_COMPARE}
                        className={`mt-2 flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-bold border disabled:opacity-40 ${
                          isSel ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white text-slate-600 border-slate-200 hover:border-indigo-300'}`}>
                        {isSel ? <Check className="w-3 h-3" /> : <GitCompare className="w-3 h-3" />}
                        {isSel ? t('dash.comparing') : t('dash.compare')}
                      </button>
                    )}
                  </li>
                );
              })}
            </ul>
            <p className="text-[11px] text-slate-400 mt-3">{t('dash.topNote')}</p>
          </Card>
          <div className="space-y-4">
            <Card title={t('dash.skills')} icon={Sparkles}>
              <div className="flex flex-wrap gap-2">
                {g.skill_gap_summary.skills_to_build.map((s) => <span key={s} className="px-3 py-1 rounded-full bg-amber-50 text-amber-800 text-xs font-bold">{s}</span>)}
              </div>
            </Card>
            <Card title={t('dash.next')} icon={ArrowRight}>
              <ol className="list-decimal pl-5 space-y-1.5 text-sm text-slate-700">{nextActionsFor(lang, g, profile).map((a) => <li key={a}>{a}</li>)}</ol>
            </Card>
          </div>
        </div>
      )}

      {comparing && compareList.length >= 2 && <CompareModal careers={compareList} whyText={whyText} onClose={() => setComparing(false)} />}
    </div>
  );
}
