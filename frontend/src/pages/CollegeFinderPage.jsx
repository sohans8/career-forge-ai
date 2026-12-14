import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  Search, GraduationCap, MapPin, Building2, Users, ChevronLeft,
  ChevronRight, RefreshCw, SlidersHorizontal, BookOpen, AlertCircle, X,
} from 'lucide-react';
import { searchColleges, getStates } from '../services/api';
import { useLang } from '../i18n/LanguageContext';

const PAGE_SIZE = 20;
const DEBOUNCE_MS = 350;

const PROGRAMMES = [
  { value: '', labelKey: 'colleges.prog.all' },
  { value: 'engineering', labelKey: 'colleges.prog.engineering' },
  { value: 'diploma', labelKey: 'colleges.prog.diploma' },
  { value: 'pharmacy', labelKey: 'colleges.prog.pharmacy' },
  { value: 'management', labelKey: 'colleges.prog.management' },
];

// Matches actual ownership values in backend/data/aicte_colleges.json via substring match.
const OWNERSHIPS = [
  { value: '', labelKey: 'colleges.own.all' },
  { value: 'Government', labelKey: 'colleges.own.government' },
  { value: 'Govt aided', labelKey: 'colleges.own.govtAided' },
  { value: 'Private', labelKey: 'colleges.own.private' },
  { value: 'Central University', labelKey: 'colleges.own.centralUniv' },
  { value: 'State Government University', labelKey: 'colleges.own.stateGovtUniv' },
  { value: 'State Private University', labelKey: 'colleges.own.statePvtUniv' },
  { value: 'Deemed to be University(Govt)', labelKey: 'colleges.own.deemedGovt' },
  { value: 'Deemed to be University(Pvt)', labelKey: 'colleges.own.deemedPvt' },
];

const inputClass =
  'w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-700 outline-none transition focus:border-indigo-400 focus:ring-2 focus:ring-indigo-100';

function cleanUniversity(raw) {
  if (!raw) return '';
  const cleaned = raw.replace(/\u00c2?\u00a0+/g, ' ').replace(/\s+/g, ' ').trim();
  if (!cleaned || ['NONE', 'NA', 'N/A', '-'].includes(cleaned.toUpperCase())) return '';
  return cleaned;
}

function isGovernmentOwnership(ownership) {
  if (!ownership) return false;
  const lower = ownership.toLowerCase();
  return (
    lower.startsWith('gov') ||
    lower.includes('government') ||
    lower.includes('central university') ||
    lower.includes('(govt)')
  );
}

function BranchList({ branches, t }) {
  const [expanded, setExpanded] = useState(false);
  const limit = 6;
  const visible = expanded ? branches : branches.slice(0, limit);

  return (
    <div>
      <div className="flex flex-wrap gap-1.5">
        {visible.map((item) => (
          <span
            key={item}
            className="rounded-lg bg-slate-50 px-2 py-1 text-[11px] font-medium text-slate-600 border border-slate-100"
          >
            {item}
          </span>
        ))}
      </div>
      {branches.length > limit && (
        <button
          type="button"
          onClick={() => setExpanded((prev) => !prev)}
          className="mt-2 rounded-lg bg-indigo-50 px-2.5 py-1 text-[11px] font-bold text-indigo-600 transition hover:bg-indigo-100"
        >
          {expanded
            ? t('colleges.showLess')
            : t('colleges.showMore', { count: branches.length })}
        </button>
      )}
    </div>
  );
}

function CollegeCard({ college, programme, t }) {
  const kinds = college.kinds || [];
  const university = cleanUniversity(college.university);
  const programmeLabel = (kind) => {
    const entry = PROGRAMMES.find((item) => item.value === kind);
    return entry ? t(entry.labelKey) : kind;
  };
  const programmeNames = kinds.map(programmeLabel).join(', ');

  // When a programme filter is active, show only that programme's branches.
  // Otherwise, preserve per-programme grouping for multi-programme institutions.
  const branchGroups = useMemo(() => {
    const branchMap = college.branches || {};
    if (programme) {
      const list = branchMap[programme] || [];
      return list.length > 0 ? [{ kind: programme, branches: list }] : [];
    }
    return Object.entries(branchMap)
      .filter(([, list]) => Array.isArray(list) && list.length > 0)
      .map(([kind, list]) => ({ kind, branches: list }));
  }, [college.branches, programme]);

  const totalBranches = branchGroups.reduce((acc, g) => acc + g.branches.length, 0);

  return (
    <article className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md">
      <div>
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0">
            <div className="mb-2 flex flex-wrap items-center gap-1.5">
              <span
                className={`rounded-full px-2.5 py-1 text-[10px] font-bold ${
                  isGovernmentOwnership(college.ownership)
                    ? 'bg-emerald-50 text-emerald-700'
                    : 'bg-indigo-50 text-indigo-700'
                }`}
              >
                {college.ownership || t('colleges.ownUnknown')}
              </span>
              {college.women_only && (
                <span className="rounded-full bg-pink-50 px-2.5 py-1 text-[10px] font-bold text-pink-700">
                  {t('colleges.womenOnly')}
                </span>
              )}
              {college.minority && (
                <span className="rounded-full bg-amber-50 px-2.5 py-1 text-[10px] font-bold text-amber-700">
                  {t('colleges.minority')}
                </span>
              )}
            </div>

            <h3 className="text-base font-extrabold leading-snug text-slate-900">
              {college.name}
            </h3>

            <p className="mt-1 flex items-center gap-1.5 text-xs text-slate-500">
              <MapPin className="h-3.5 w-3.5 shrink-0 text-slate-400" />
              <span>
                {college.district || t('colleges.districtUnknown')}, {college.state}
              </span>
            </p>
          </div>

          <div className="flex shrink-0 items-center gap-2 self-start rounded-xl bg-slate-50 px-3 py-2 border border-slate-100">
            <Users className="h-4 w-4 text-indigo-500" />
            <div>
              <p className="text-sm font-extrabold text-slate-800">
                {typeof college.intake === 'number' && college.intake > 0
                  ? college.intake.toLocaleString()
                  : '—'}
              </p>
              <p className="text-[10px] font-medium text-slate-400">{t('colleges.intake')}</p>
            </div>
          </div>
        </div>

        <div className="mt-4 border-t border-slate-100 pt-3 space-y-2.5">
          <div className="flex flex-wrap items-center gap-1.5 text-xs font-bold text-slate-600">
            <BookOpen className="h-3.5 w-3.5 shrink-0 text-indigo-500" />
            <span>{t('colleges.programmes')}:</span>
            {kinds.length > 0 ? (
              kinds.map((kind) => (
                <span
                  key={kind}
                  className={`rounded-md px-2 py-0.5 text-[11px] font-bold ${
                    programme === kind
                      ? 'bg-indigo-600 text-white'
                      : 'bg-indigo-50 text-indigo-700'
                  }`}
                >
                  {programmeLabel(kind)}
                </span>
              ))
            ) : (
              <span className="font-medium text-slate-400">{programmeNames || t('colleges.notListed')}</span>
            )}
          </div>

          {university && (
            <p className="flex items-start gap-2 text-xs leading-relaxed text-slate-500">
              <Building2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-slate-400" />
              <span>{university}</span>
            </p>
          )}

          {totalBranches > 0 && (
            <div className="pt-1">
              <p className="mb-2 text-[10px] font-bold uppercase tracking-wider text-slate-400">
                {programme
                  ? t('colleges.branchesFor', { programme: programmeLabel(programme) })
                  : t('colleges.listedCourses')}
              </p>

              {branchGroups.length === 1 ? (
                <BranchList branches={branchGroups[0].branches} t={t} />
              ) : (
                <div className="space-y-2.5">
                  {branchGroups.map((group) => (
                    <div key={group.kind} className="rounded-xl bg-slate-50/70 p-2.5 border border-slate-100">
                      <p className="mb-1.5 text-[11px] font-bold text-indigo-700">
                        {programmeLabel(group.kind)} ({group.branches.length})
                      </p>
                      <BranchList branches={group.branches} t={t} />
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </article>
  );
}

export default function CollegeFinderPage() {
  const { t } = useLang();

  const [states, setStates] = useState([]);
  const [programme, setProgramme] = useState('');
  const [state, setState] = useState('');
  const [ownership, setOwnership] = useState('');

  // Controlled text inputs + debounced trimmed values to avoid redundant API calls.
  const [queryInput, setQueryInput] = useState('');
  const [districtInput, setDistrictInput] = useState('');
  const [branchInput, setBranchInput] = useState('');
  const [debouncedText, setDebouncedText] = useState({ q: '', district: '', branch: '' });

  const [page, setPage] = useState(0);
  const [retryToken, setRetryToken] = useState(0);

  const [data, setData] = useState({ results: [], total: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const resultsTopRef = useRef(null);
  const lastCompletedKeyRef = useRef(null);
  const tRef = useRef(t);
  tRef.current = t;

  useEffect(() => {
    let active = true;
    getStates()
      .then((response) => {
        if (active) setStates(response.states || []);
      })
      .catch(() => {
        if (active) setStates([]);
      });
    return () => {
      active = false;
    };
  }, []);

  // Debounce text filters and only commit when trimmed values actually change.
  useEffect(() => {
    const nextQ = queryInput.trim();
    const nextD = districtInput.trim();
    const nextB = branchInput.trim();

    if (
      nextQ === debouncedText.q &&
      nextD === debouncedText.district &&
      nextB === debouncedText.branch
    ) {
      return undefined;
    }

    const timer = setTimeout(() => {
      setDebouncedText((prev) => {
        if (prev.q === nextQ && prev.district === nextD && prev.branch === nextB) {
          return prev;
        }
        return { q: nextQ, district: nextD, branch: nextB };
      });
      setPage(0);
    }, DEBOUNCE_MS);

    return () => clearTimeout(timer);
  }, [queryInput, districtInput, branchInput, debouncedText]);

  const params = useMemo(() => {
    const p = {
      limit: PAGE_SIZE,
      offset: page * PAGE_SIZE,
    };
    if (programme) p.type = programme;
    if (state) p.state = state;
    if (debouncedText.district) p.district = debouncedText.district;
    if (ownership) p.ownership = ownership;
    if (debouncedText.branch) p.branch = debouncedText.branch;
    if (debouncedText.q) p.q = debouncedText.q;
    return p;
  }, [programme, state, ownership, debouncedText, page]);

  const requestKey = useMemo(() => `${retryToken}|${JSON.stringify(params)}`, [retryToken, params]);

  useEffect(() => {
    // Skip duplicate fetch if this exact query key already completed cleanly.
    if (lastCompletedKeyRef.current === requestKey) {
      return undefined;
    }

    let active = true;
    setLoading(true);
    setError('');

    searchColleges(params)
      .then((response) => {
        if (!active) return;
        lastCompletedKeyRef.current = requestKey;
        setData({
          results: Array.isArray(response?.results) ? response.results : [],
          total: typeof response?.total === 'number' ? response.total : 0,
        });
      })
      .catch((err) => {
        if (!active) return;
        setData({ results: [], total: 0 });
        const isTimeout = err?.code === 'ECONNABORTED' || /timeout/i.test(err?.message || '');
        setError(
          err?.response?.data?.detail ||
            (isTimeout ? tRef.current('colleges.errorTimeout') : tRef.current('colleges.errorFallback'))
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [params, requestKey]);

  const totalPages = Math.ceil((data.total || 0) / PAGE_SIZE);

  const hasActiveFilters = Boolean(
    programme ||
      state ||
      ownership ||
      queryInput.trim() ||
      districtInput.trim() ||
      branchInput.trim() ||
      debouncedText.q ||
      debouncedText.district ||
      debouncedText.branch
  );

  const resetFilters = useCallback(() => {
    if (!hasActiveFilters && page === 0 && !error) return;
    setProgramme('');
    setState('');
    setOwnership('');
    setQueryInput('');
    setDistrictInput('');
    setBranchInput('');
    setDebouncedText({ q: '', district: '', branch: '' });
    setPage(0);
    if (error) {
      lastCompletedKeyRef.current = null;
      setRetryToken((c) => c + 1);
    }
  }, [hasActiveFilters, page, error]);

  const commitTextImmediately = (e) => {
    if (e.key !== 'Enter') return;
    e.preventDefault();
    const nextQ = queryInput.trim();
    const nextD = districtInput.trim();
    const nextB = branchInput.trim();
    if (
      nextQ !== debouncedText.q ||
      nextD !== debouncedText.district ||
      nextB !== debouncedText.branch
    ) {
      setDebouncedText({ q: nextQ, district: nextD, branch: nextB });
      setPage(0);
    }
  };

  const handleSelectFilter = (setter, currentValue) => (event) => {
    const next = event.target.value;
    if (next === currentValue) return;
    setter(next);
    setPage(0);
  };

  const handleRetry = () => {
    lastCompletedKeyRef.current = null;
    setRetryToken((c) => c + 1);
  };

  const changePage = (nextPage) => {
    setPage(nextPage);
    resultsTopRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  return (
    <div className="space-y-6 pb-4 pt-4">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-600 via-violet-600 to-purple-600 p-6 text-white sm:p-8">
        <div className="pointer-events-none absolute -right-12 -top-16 h-56 w-56 rounded-full bg-white/10 blur-2xl" />
        <div className="relative z-10 max-w-2xl">
          <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1.5 text-xs font-bold">
            <GraduationCap className="h-4 w-4" />
            {t('colleges.badge')}
          </div>
          <h1 className="text-2xl font-black tracking-tight sm:text-3xl">
            {t('colleges.heroTitle')}
          </h1>
          <p className="mt-2 max-w-xl text-sm leading-relaxed text-indigo-100">
            {t('colleges.heroSub')}
          </p>
        </div>
        <GraduationCap className="pointer-events-none absolute -bottom-8 -right-4 h-40 w-40 text-white/10 sm:h-48 sm:w-48" />
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
        <div className="mb-4 flex items-center gap-2">
          <SlidersHorizontal className="h-4 w-4 text-indigo-600" />
          <h2 className="text-sm font-extrabold text-slate-800">{t('colleges.filtersTitle')}</h2>
        </div>

        <div className="relative mb-4">
          <Search className="absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            value={queryInput}
            onChange={(e) => setQueryInput(e.target.value)}
            onKeyDown={commitTextImmediately}
            placeholder={t('colleges.searchPlaceholder')}
            className={`${inputClass} pl-10 pr-9`}
            aria-label={t('colleges.searchAria')}
          />
          {queryInput && (
            <button
              type="button"
              onClick={() => setQueryInput('')}
              aria-label={t('colleges.clearAll')}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-md p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-600"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <label className="space-y-1.5">
            <span className="text-xs font-bold text-slate-500">{t('colleges.programme')}</span>
            <select
              value={programme}
              onChange={handleSelectFilter(setProgramme, programme)}
              className={inputClass}
            >
              {PROGRAMMES.map((item) => (
                <option key={item.value || 'all'} value={item.value}>
                  {t(item.labelKey)}
                </option>
              ))}
            </select>
          </label>

          <label className="space-y-1.5">
            <span className="text-xs font-bold text-slate-500">{t('colleges.state')}</span>
            <select
              value={state}
              onChange={handleSelectFilter(setState, state)}
              className={inputClass}
            >
              <option value="">{t('colleges.stateAll')}</option>
              {states.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label className="space-y-1.5">
            <span className="text-xs font-bold text-slate-500">{t('colleges.district')}</span>
            <input
              value={districtInput}
              onChange={(e) => setDistrictInput(e.target.value)}
              onKeyDown={commitTextImmediately}
              placeholder={t('colleges.districtPlaceholder')}
              className={inputClass}
            />
          </label>

          <label className="space-y-1.5">
            <span className="text-xs font-bold text-slate-500">{t('colleges.ownership')}</span>
            <select
              value={ownership}
              onChange={handleSelectFilter(setOwnership, ownership)}
              className={inputClass}
            >
              {OWNERSHIPS.map((item) => (
                <option key={item.value || 'all'} value={item.value}>
                  {t(item.labelKey)}
                </option>
              ))}
            </select>
          </label>

          <label className="space-y-1.5 sm:col-span-2 lg:col-span-1">
            <span className="text-xs font-bold text-slate-500">{t('colleges.branch')}</span>
            <input
              value={branchInput}
              onChange={(e) => setBranchInput(e.target.value)}
              onKeyDown={commitTextImmediately}
              placeholder={t('colleges.branchPlaceholder')}
              className={inputClass}
            />
          </label>

          <div className="flex items-end">
            <button
              type="button"
              onClick={resetFilters}
              disabled={!hasActiveFilters && page === 0 && !error}
              className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 px-3 py-2.5 text-sm font-bold text-slate-600 transition hover:border-indigo-200 hover:bg-indigo-50 hover:text-indigo-700 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:border-slate-200 disabled:hover:bg-transparent disabled:hover:text-slate-600"
            >
              <RefreshCw className="h-4 w-4" />
              {t('colleges.reset')}
            </button>
          </div>
        </div>
      </section>

      <section ref={resultsTopRef}>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-black text-slate-900">{t('colleges.results')}</h2>
            <p className="mt-0.5 text-xs text-slate-500">
              {loading
                ? t('colleges.searching')
                : t('colleges.found', { count: data.total.toLocaleString() })}
            </p>
          </div>
          <span className="rounded-full bg-indigo-50 px-3 py-1.5 text-xs font-bold text-indigo-700">
            {totalPages > 0
              ? t('colleges.pageOf', { page: page + 1, total: totalPages })
              : t('colleges.page', { page: page + 1 })}
          </span>
        </div>

        {loading && (
          <div className="flex items-center justify-center gap-3 rounded-2xl border border-slate-200 bg-white py-14 text-sm font-semibold text-slate-500">
            <RefreshCw className="h-5 w-5 animate-spin text-indigo-500" />
            {t('colleges.loading')}
          </div>
        )}

        {!loading && error && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700" role="alert">
            <div className="flex items-center gap-2 font-bold">
              <AlertCircle className="h-4 w-4 shrink-0" />
              {t('colleges.errorTitle')}
            </div>
            <p className="mt-2">{error}</p>
            <button
              type="button"
              onClick={handleRetry}
              className="mt-3 inline-flex items-center gap-1.5 rounded-lg bg-red-100 px-3.5 py-2 text-xs font-bold text-red-800 transition hover:bg-red-200"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              {t('colleges.retry')}
            </button>
          </div>
        )}

        {!loading && !error && data.results.length === 0 && (
          <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-5 py-14 text-center">
            <GraduationCap className="mx-auto h-10 w-10 text-slate-300" />
            <h3 className="mt-3 text-sm font-extrabold text-slate-700">{t('colleges.emptyTitle')}</h3>
            <p className="mt-1 text-xs text-slate-500">{t('colleges.emptySub')}</p>
            {hasActiveFilters && (
              <button
                type="button"
                onClick={resetFilters}
                className="mt-4 rounded-xl bg-indigo-600 px-4 py-2.5 text-xs font-bold text-white transition hover:bg-indigo-700"
              >
                {t('colleges.clearAll')}
              </button>
            )}
          </div>
        )}

        {!loading && !error && data.results.length > 0 && (
          <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
            {data.results.map((college) => (
              <CollegeCard key={college.id} college={college} programme={programme} t={t} />
            ))}
          </div>
        )}

        {!loading && !error && totalPages > 1 && (
          <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
            <button
              type="button"
              disabled={page === 0}
              onClick={() => changePage(Math.max(0, page - 1))}
              className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-600 transition hover:border-indigo-200 hover:text-indigo-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronLeft className="h-4 w-4" />
              {t('colleges.prev')}
            </button>
            <span className="text-xs font-semibold text-slate-500">
              {t('colleges.range', {
                from: (page * PAGE_SIZE + 1).toLocaleString(),
                to: Math.min((page + 1) * PAGE_SIZE, data.total).toLocaleString(),
                total: data.total.toLocaleString(),
              })}
            </span>
            <button
              type="button"
              disabled={page >= totalPages - 1}
              onClick={() => changePage(Math.min(totalPages - 1, page + 1))}
              className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-bold text-slate-600 transition hover:border-indigo-200 hover:text-indigo-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              {t('colleges.next')}
              <ChevronRight className="h-4 w-4" />
            </button>
          </div>
        )}
      </section>

      <p className="text-center text-[11px] leading-relaxed text-slate-400">
        {t('colleges.disclaimer')}
      </p>
    </div>
  );
}
