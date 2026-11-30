// Printable career plan. Built as plain HTML and printed from a hidden iframe, so the browser's
// "Save as PDF" handles Hindi text correctly and no pop-up window is needed.

const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function buildReportHtml({ t, lang, name, profile, guidance, explanation, whyText }) {
  const g = guidance || {};
  const label = (key, fallback) => { const s = t(key); return s === key ? fallback : s; };
  const list = (items) => (items || []).map((x) => esc(x)).join(', ') || '—';
  const careers = (g.top_careers || []).map((c) => `
    <div class="career">
      <div class="row"><strong>${esc(c.title)}</strong>${c.is_goal ? ` <span class="tag">${esc(t('dash.goalTag'))}</span>` : ''}<span class="match">${esc(c.match)}%</span></div>
      ${c.domain ? `<div class="muted">${esc(c.domain)}</div>` : ''}
      <div>${esc(whyText(c))}</div>
      ${c.route ? `<div><b>${esc(t('dash.route'))}:</b> ${esc(c.route)}</div>` : ''}
      ${c.salary ? `<div><b>${esc(t('dash.pay'))}:</b> ${esc(c.salary)}</div>` : ''}
    </div>`).join('');
  const steps = (g.recommended_roadmap?.paths || []).map((p) =>
    `<li><b>${esc(p.title)}</b>${p.duration && p.duration !== '-' ? ` · ${esc(p.duration)}` : ''}${p.entrance_exams?.length ? ` · ${esc(p.entrance_exams.slice(0, 3).join(', '))}` : ''}</li>`).join('');
  const actions = (g.next_actions || []).map((a) => `<li>${esc(a)}</li>`).join('');
  const date = new Date().toLocaleDateString(lang === 'hi' ? 'hi-IN' : 'en-IN', { day: 'numeric', month: 'long', year: 'numeric' });

  return `<!doctype html><html lang="${esc(lang)}"><head><meta charset="utf-8">
<title>${esc(t('rep.title'))} - ${esc(name)}</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Noto+Sans+Devanagari:wght@400;600;800&display=swap" rel="stylesheet">
<style>
  @page { size: A4; margin: 14mm; }
  * { box-sizing: border-box; }
  body { font-family: Inter, 'Noto Sans Devanagari', Arial, sans-serif; color: #0f172a; font-size: 12px; line-height: 1.5; margin: 0; }
  h1 { font-size: 22px; margin: 0; color: #4f46e5; }
  h2 { font-size: 14px; margin: 18px 0 6px; padding-bottom: 4px; border-bottom: 2px solid #e0e7ff; color: #312e81; }
  .head { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 3px solid #4f46e5; padding-bottom: 8px; }
  .muted { color: #64748b; font-size: 11px; }
  table { width: 100%; border-collapse: collapse; }
  td { padding: 3px 6px; vertical-align: top; }
  td:first-child { color: #64748b; width: 28%; }
  .career { border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px 10px; margin: 6px 0; page-break-inside: avoid; }
  .row { display: flex; gap: 6px; align-items: center; }
  .match { margin-left: auto; font-weight: 800; color: #4f46e5; }
  .tag { background: #d1fae5; color: #047857; font-size: 9px; font-weight: 800; padding: 1px 6px; border-radius: 99px; text-transform: uppercase; }
  .chips span { display: inline-block; background: #fef3c7; color: #92400e; border-radius: 99px; padding: 2px 8px; margin: 2px 3px 2px 0; font-size: 11px; font-weight: 600; }
  ul, ol { margin: 4px 0; padding-left: 18px; }
  .note { margin-top: 16px; font-size: 10px; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 6px; }
</style></head><body>
<div class="head"><div><h1>Career Forge AI · ${esc(t('rep.title'))}</h1><div>${esc(t('rep.for', { name }))}</div></div>
<div class="muted">${esc(t('rep.date'))}: ${esc(date)}</div></div>

<h2>${esc(t('rep.profile'))}</h2>
<table>
  <tr><td>${esc(t('rep.stage'))}</td><td>${esc(profile?.stage ? t(`stage.${profile.stage}`) : '—')}</td></tr>
  <tr><td>${esc(t('rep.stream'))}</td><td>${esc(profile?.stream ? label(`stream.${profile.stream}`, profile.stream) : '—')}</td></tr>
  <tr><td>${esc(t('rep.interests'))}</td><td>${list((profile?.interests || []).map((i) => label(`interest.${i}`, i)))}</td></tr>
  <tr><td>${esc(t('rep.strengths'))}</td><td>${list((profile?.strengths || []).map((s) => label(`strength.${s}`, s)))}</td></tr>
  <tr><td>${esc(t('rep.goal'))}</td><td>${esc(profile?.career_goal || '—')}</td></tr>
</table>

${explanation ? `<h2>${esc(t('rep.summary'))}</h2><p>${esc(explanation)}</p>` : ''}
<h2>${esc(t('rep.careers'))}</h2>${careers || '<p>—</p>'}
${steps ? `<h2>${esc(t('rep.roadmap'))}</h2><ol>${steps}</ol>` : ''}
${g.skill_gap_summary?.skills_to_build?.length ? `<h2>${esc(t('rep.skills'))}</h2><div class="chips">${g.skill_gap_summary.skills_to_build.map((s) => `<span>${esc(s)}</span>`).join('')}</div>` : ''}
${actions ? `<h2>${esc(t('rep.actions'))}</h2><ol>${actions}</ol>` : ''}
<div class="note">${esc(t('rep.note'))}<br>${esc(t('rep.footer'))} · career-forge-ai-yprq.netlify.app</div>
</body></html>`;
}

/** Print the report from a hidden iframe; the student picks "Save as PDF" in the print dialog. */
export function printReport(html) {
  const frame = document.createElement('iframe');
  frame.setAttribute('aria-hidden', 'true');
  Object.assign(frame.style, { position: 'fixed', right: '0', bottom: '0', width: '0', height: '0', border: '0' });
  document.body.appendChild(frame);
  const doc = frame.contentWindow.document;
  doc.open();
  doc.write(html);
  doc.close();
  const go = () => {
    frame.contentWindow.focus();
    frame.contentWindow.print();
    setTimeout(() => frame.remove(), 60000);
  };
  // Give the web fonts a moment so Hindi text renders before printing.
  const fonts = frame.contentWindow.document.fonts;
  if (fonts?.ready) fonts.ready.then(() => setTimeout(go, 150)); else setTimeout(go, 600);
}
