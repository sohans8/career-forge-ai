"""Context-aware AI Mentor: profile + roadmap node + RAG + unified LLM."""
from __future__ import annotations

import logging
import re
from datetime import date

from backend.app.services.llm_service import LLMError, Message, llm_service
from backend.app.services.rag_service import rag_service
from backend.app.services.roadmap_service import roadmap_service

log = logging.getLogger("career_forge.mentor")

OFFICIAL_PORTALS = (
    "AICTE https://www.aicte-india.org, NTA https://nta.ac.in, UGC https://www.ugc.gov.in, "
    "Ministry of Education https://www.education.gov.in, Maharashtra CET Cell https://cetcell.mahacet.org, "
    "JoSAA https://josaa.nic.in, MCC https://mcc.nic.in"
)

STAGE_LABEL = {"after_10th": "Class 10 student", "after_12th": "Class 12 student", "after_diploma": "Diploma student/graduate"}

QUICK_PROMPTS = {
    "after_10th": ["Compare Diploma CS vs 11th Science", "What can I do after a polytechnic diploma?", "How does diploma admission (CAP) work?", "Is ITI a good option after 10th?"],
    "after_12th": ["JEE Main vs MHT-CET: which should I focus on?", "How do I choose between B.Tech branches?", "What are the options after 12th Commerce?", "How does NEET counselling work?"],
    "after_diploma": ["How does DSE admission work?", "SSC JE vs RRB JE: which is better for me?", "Should I do DSE or take a job first?", "What projects should a diploma holder build?"],
}
QUICK_PROMPTS_HI = {
    "after_10th": ["डिप्लोमा CS और 11वीं Science की तुलना करें", "पॉलिटेक्निक डिप्लोमा के बाद क्या कर सकते हैं?", "डिप्लोमा एडमिशन (CAP) कैसे होता है?", "क्या 10वीं के बाद ITI अच्छा विकल्प है?"],
    "after_12th": ["JEE Main या MHT-CET: किस पर ध्यान दूँ?", "B.Tech की ब्रांच कैसे चुनें?", "12वीं Commerce के बाद क्या विकल्प हैं?", "NEET काउंसलिंग कैसे होती है?"],
    "after_diploma": ["DSE एडमिशन कैसे होता है?", "SSC JE या RRB JE: मेरे लिए कौन बेहतर है?", "पहले DSE करूँ या नौकरी?", "डिप्लोमा वाले कौन से प्रोजेक्ट बनाएँ?"],
}


LANG_RULE = {
    "en": "Reply in simple English.",
    "hi": "Reply in simple Hindi written in Devanagari script. Keep exam names, course names, college names and "
          "official terms (JEE, NEET, B.Tech, DSE, CET Cell) in English.",
}


def system_prompt(profile: dict, node: dict | None, snippets: list[dict], lang: str = "en") -> str:
    ctx = [f"Student stage: {STAGE_LABEL.get(profile.get('stage'), 'unknown')}"]
    if profile.get("stream"):
        ctx.append(f"Stream/branch: {profile['stream']}")
    if profile.get("target_goal"):
        ctx.append(f"Career goal: {profile['target_goal']}")
    if profile.get("name"):
        ctx.append(f"Name: {profile['name']}")
    node_ctx = ""
    if node:
        node_ctx = (f"\nThe student is viewing this roadmap node: {node['title']} | duration {node['duration']} | "
                    f"eligibility {node['eligibility']} | exams {', '.join(node['entrance_exams'])} | roles {', '.join(node['top_branches_or_roles'])}.")
    kb = "\n\n".join(f"[{i + 1}] ({s['source']}) {s['text']}" for i, s in enumerate(snippets)) or "(no matching documents)"
    return (
        "You are Career Forge AI Mentor, a friendly career counsellor for Indian students "
        "(after 10th, after 12th, after diploma). Give practical, honest, step-by-step advice in simple English.\n"
        f"Today's date: {date.today().isoformat()}.\n"
        "Student context:\n- " + "\n- ".join(ctx) + node_ctx + "\n\n"
        "Knowledge base excerpts (official policy notes). Prefer these over memory and cite them as [1], [2]:\n" + kb + "\n\n"
        "Rules:\n"
        "- Exam dates, cut-offs, fees, seat counts and eligibility change every year. For anything year-specific, give the general process "
        "and tell the student to confirm on the official portal. Never invent dates or numbers.\n"
        f"- Official portals: {OFFICIAL_PORTALS}.\n"
        "- If you are unsure, say so. Keep answers under 250 words unless asked for detail. Use short bullet points when comparing options.\n"
        f"- Language: {LANG_RULE.get(lang, LANG_RULE['en'])}"
    )


OFFLINE_INTRO = {
    "en": {
        "no_key": "AI Mentor is running in offline mode (no LLM API key configured), so this answer comes from the local knowledge base.",
        "provider_failed": "The AI service did not respond just now, so this answer comes from the local knowledge base. Please try again in a minute.",
    },
    "hi": {
        "no_key": "AI Mentor अभी ऑफ़लाइन मोड में है, इसलिए यह जवाब हमारे नोट्स (अंग्रेज़ी में) से दिया गया है।",
        "provider_failed": "AI सेवा ने अभी जवाब नहीं दिया, इसलिए यह जवाब हमारे नोट्स (अंग्रेज़ी में) से दिया गया है। एक मिनट बाद फिर से कोशिश करें।",
    },
}


def _offline_reply(question: str, node: dict | None, snippets: list[dict], reason: str = "no_key", lang: str = "en") -> str:
    intro = OFFLINE_INTRO.get(lang, OFFLINE_INTRO["en"])[reason]
    parts = [intro]
    if node:
        parts.append(f"**{node['title']}**: {node['duration']}. Eligibility: {node['eligibility']}. "
                     f"Entrance routes: {', '.join(node['entrance_exams']) or 'none'}. Typical roles: {', '.join(node['top_branches_or_roles'][:5])}.")
    if snippets:
        parts.append("Relevant notes:\n" + "\n".join(f"- {s['text'][:320]}... ({s['source']})" for s in snippets[:3]))
    elif not node:
        parts.append("I could not find a matching note. Try asking about diplomas, DSE, JEE/NEET/CUET, or a roadmap step.")
    parts.append(f"Always verify current-year details on the official portals: {OFFICIAL_PORTALS}.")
    return "\n\n".join(parts)


_CITATION_MARKS = re.compile(r"\s*【[^】]{0,40}】")


def clean_reply(text: str) -> str:
    """Remove model-specific citation markers such as 【1†L1-L8】; sources are listed separately."""
    return _CITATION_MARKS.sub("", text).strip()


def chat(message: str, history: list[dict], profile: dict, node_id: str | None = None, lang: str = "en") -> dict:
    node = roadmap_service.get_node(node_id) if node_id else None
    query = " ".join(filter(None, [message, profile.get("stream") or "", node["title"] if node else ""]))
    snippets = rag_service.search(query, k=4)
    sources = sorted({s["source"] for s in snippets})
    if not llm_service.available:
        return {"reply": _offline_reply(message, node, snippets, lang=lang), "sources": sources, "llm_used": False, "provider": None}
    messages = [Message(h["role"], h["content"]) for h in history[-8:] if h["role"] in ("user", "assistant")]
    messages.append(Message("user", message))
    try:
        reply = clean_reply(llm_service.chat(messages, system=system_prompt(profile, node, snippets, lang)))
        return {"reply": reply, "sources": sources, "llm_used": True,
                "provider": llm_service.used_provider or llm_service.provider()}
    except LLMError as exc:
        log.warning("Mentor LLM failure: %s", exc)
        return {"reply": _offline_reply(message, node, snippets, reason="provider_failed", lang=lang),
                "sources": sources, "llm_used": False, "provider": None}
