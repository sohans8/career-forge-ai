import React, { useEffect, useRef, useState } from 'react';
import { ArrowRight, Bot, FileText, Map, Sparkles } from 'lucide-react';
import { ScoreGauge } from './ResumePage';
import { STAGE_LABELS, useProfile } from '../context/ProfileContext';
import { useMentor } from '../context/MentorContext';
import { getGuidance } from '../services/api';

function Card({ title, icon: Icon, children, action, onAction }) {
  return (
    <section className="rounded-3xl border border-slate-200 bg-white p-5 flex flex-col">
      <div className="flex items-center justify-between mb-3">
        <h3 className="flex items-center gap-2 font-black text-slate-900"><Icon className="w-4 h-4 text-indigo-500" />{title}</h3>
        {action && <button onClick={onAction} className="flex items-center gap-1 text-xs font-bold text-indigo-600 hover:underline">{action}<ArrowRight className="w-3 h-3" /></button>}
      </div>
      {children}
    </section>
  );
}

export default function StudentDashboard({ go, openWizard }) {
  const { name, profile, guidance, resume, roadmapDone, checklist, patch } = useProfile();
  const { setWidgetOpen } = useMentor();
  const [retrying, setRetrying] = useState(false);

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

  if (!profile) {
    return (
      <div className="pt-10 text-center">
        <Sparkles className="w-10 h-10 text-indigo-400 mx-auto mb-3" />
        <h3 className="text-xl font-black text-slate-900">Let's personalise your dashboard</h3>
        <p className="text-sm text-slate-500 mt-1 mb-5">Answer 5 quick questions to get a roadmap, careers and next steps.</p>
        <button onClick={openWizard} className="px-6 py-3 rounded-2xl text-sm font-bold text-white bg-indigo-600">Start the quiz</button>
      </div>
    );
  }

  const g = guidance;
  const doneNodes = Object.values(roadmapDone).filter(Boolean).length;
  const doneTasks = Object.values(checklist).filter(Boolean).length;

  return (
    <div className="pt-4 space-y-4">
      <div className="rounded-3xl p-6 text-white flex flex-wrap items-center justify-between gap-4" style={{ background: 'linear-gradient(135deg, #4f46e5, #7c3aed)' }}>
        <div>
          <p className="text-xs font-bold uppercase tracking-wider text-indigo-200">{STAGE_LABELS[profile.stage]}{profile.stream ? ` · ${profile.stream.replace(/_/g, ' ')}` : ''}</p>
          <h3 className="text-2xl font-black mt-1">Goal: {profile.career_goal}</h3>
          <p className="text-sm text-indigo-100 mt-1">{doneNodes} roadmap {doneNodes === 1 ? 'step' : 'steps'} explored · {doneTasks} learning {doneTasks === 1 ? 'task' : 'tasks'} done</p>
        </div>
        <button onClick={openWizard} className="px-4 py-2 rounded-xl bg-white/15 hover:bg-white/25 text-xs font-bold">Edit profile</button>
      </div>

      <div className="grid lg:grid-cols-3 gap-4">
        <Card title="Your roadmap" icon={Map} action="Open explorer" onAction={() => go('roadmap')}>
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
          ) : <p className="text-sm text-slate-400">{retrying ? 'Loading recommendations...' : 'Open the explorer to browse paths.'}</p>}
        </Card>

        <Card title="AI Mentor" icon={Bot} action="Open chat" onAction={() => go('mentor')}>
          <p className="text-sm text-slate-600 mb-3">Ask anything about your path. Answers use your stage, stream and goal.</p>
          <button onClick={() => setWidgetOpen(true)} className="mt-auto py-2.5 rounded-xl bg-orange-50 text-orange-700 text-sm font-bold hover:bg-orange-100">Quick question</button>
        </Card>

        <Card title="Resume score" icon={FileText} action="Resume Studio" onAction={() => go('resume')}>
          {resume ? (
            <div className="flex items-center gap-4"><ScoreGauge score={resume.score} size={110} /><p className="text-xs text-slate-500">For {resume.role}<br />{new Date(resume.at).toLocaleDateString()}</p></div>
          ) : (
            <p className="text-sm text-slate-500">Upload your resume to get an ATS score{g?.suggested_resume_role ? ` for ${g.suggested_resume_role}` : ''} and a learning plan.</p>
          )}
        </Card>
      </div>

      {g && (
        <div className="grid lg:grid-cols-2 gap-4">
          <Card title="Top matching careers" icon={Sparkles}>
            <ul className="space-y-3">
              {g.top_careers.map((c) => (
                <li key={c.id || c.soc} className="p-3 rounded-2xl border border-slate-100 bg-slate-50/60">
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-sm font-bold text-slate-800 leading-snug">
                        {c.title}
                        {c.is_goal && <span className="ml-2 align-middle px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700 text-[10px] font-black uppercase tracking-wide">Your goal</span>}
                      </p>
                      {c.domain && <p className="text-[11px] font-semibold text-indigo-500 uppercase tracking-wide mt-0.5">{c.domain}</p>}
                    </div>
                    <span className="text-sm font-black text-indigo-600 shrink-0">{c.match}%</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-slate-200/70 mt-2"><div className="h-1.5 rounded-full bg-indigo-500" style={{ width: `${c.match}%` }} /></div>
                  {c.why && <p className="text-xs text-slate-600 mt-2">{c.why}</p>}
                  {c.route && <p className="text-xs text-slate-500 mt-1"><span className="font-bold text-slate-600">Route: </span>{c.route}</p>}
                  {c.salary && <p className="text-xs text-slate-500 mt-0.5"><span className="font-bold text-slate-600">Typical pay: </span>{c.salary}</p>}
                </li>
              ))}
            </ul>
            <p className="text-[11px] text-slate-400 mt-3">Matched on your interests, strengths, goal and stream. Routes and pay are indicative; check official portals.</p>
          </Card>
          <div className="space-y-4">
            <Card title="Skills to build" icon={Sparkles}>
              <div className="flex flex-wrap gap-2">
                {g.skill_gap_summary.skills_to_build.map((s) => <span key={s} className="px-3 py-1 rounded-full bg-amber-50 text-amber-800 text-xs font-bold">{s}</span>)}
              </div>
            </Card>
            <Card title="Next actions" icon={ArrowRight}>
              <ol className="list-decimal pl-5 space-y-1.5 text-sm text-slate-700">{g.next_actions.map((a) => <li key={a}>{a}</li>)}</ol>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
