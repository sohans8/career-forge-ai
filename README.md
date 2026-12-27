<div align="center">

<img src="frontend/src/assets/logo.png" alt="Career Forge AI" width="110" />

# Career Forge AI

### Your career path after 10th, 12th or Diploma, on one map, with an AI mentor.

Explore every route, find AICTE colleges, ask questions and get your resume ATS-ready.

<br />

<a href="https://career-forge-ai-yprq.netlify.app/"><img src="https://img.shields.io/badge/Open_the_app-4f46e5?style=for-the-badge&logo=netlify&logoColor=white" alt="Open the app" /></a>
&nbsp;
<a href="https://career-copilot-api-lw76.onrender.com/docs"><img src="https://img.shields.io/badge/API_docs-0f172a?style=for-the-badge&logo=swagger&logoColor=white" alt="API docs" /></a>
&nbsp;
<a href="docs/ARCHITECTURE.md"><img src="https://img.shields.io/badge/Architecture-f97316?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Architecture" /></a>

<br /><br />

[![CI](https://github.com/sohans8/career-forge-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/sohans8/career-forge-ai/actions/workflows/ci.yml)
![Tests](https://img.shields.io/badge/tests-69_passing-22c55e)
![React](https://img.shields.io/badge/React_18-20232a?logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite_6-646CFF?logo=vite&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind_CSS-0ea5e9?logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.11-3776AB?logo=python&logoColor=white)
![AI](https://img.shields.io/badge/AI-Gemini_%7C_Groq-8b5cf6)
![License](https://img.shields.io/badge/license-MIT-blue)

<br />

<img src="docs/screenshots/dashboard.png" alt="Student dashboard" width="900" />

</div>

<br />

## 📑 Contents

1. [About the project](#-about-the-project)
2. [How a student uses it](#-how-a-student-uses-it)
3. [Features](#-features)
4. [Screenshots](#-screenshots)
5. [Live links](#-live-links)
6. [Architecture](#-architecture)
7. [How the intelligence works](#-how-the-intelligence-works)
8. [Datasets](#-datasets)
9. [Tech stack](#-tech-stack)
10. [Project structure](#-project-structure)
11. [Run it locally](#-run-it-locally)
12. [Configuration](#-configuration)
13. [API reference](#-api-reference)
14. [Testing and CI](#-testing-and-ci)
15. [Automation](#-automation)
16. [Deployment](#-deployment)
17. [Limitations and future scope](#-limitations-and-future-scope)
18. [Data sources, license and author](#-data-sources)

---

## 🎯 About the project

### The problem

After Class 10, an Indian student has to choose between 11th Science, Commerce or Arts, a polytechnic diploma, ITI or a vocational track. After Class 12 or a diploma, the choices multiply again: engineering, medicine, law, design, CA, Direct Second Year (DSE) lateral entry, government Junior Engineer jobs and apprenticeships.

The information needed for these decisions is spread across AICTE, NTA, UGC, state CET cells, the Ministry of Education and hundreds of college websites. Most students decide based on what friends or relatives did, without seeing the full picture.

### The solution

Career Forge AI puts every path on one interactive map and helps the student act on it:

- **See every route** after 10th, 12th or a diploma, with eligibility, entrance exams, duration, salary and official links.
- **Find real colleges** for each route from the AICTE list.
- **Ask an AI mentor** that knows the student's profile and the step they are looking at, and cites official policy notes.
- **Get matched careers** from a short interest and strengths quiz.
- **Make the resume job-ready** with an ATS score and a free learning plan.

### Who it is for

- **Students** in Class 10, Class 12 or a diploma who want to plan their next step.
- **Parents and teachers** who guide them.
- **Counsellors** who need one place with verified paths and official sources.

---

## 🧭 How a student uses it

```mermaid
flowchart LR
  A[1. Enter name] --> B[2. Five-step quiz]
  B --> C[3. Personal dashboard]
  C --> D[4. Explore the roadmap]
  D --> E[5. Ask the AI Mentor]
  C --> F[6. Upload resume]
  F --> G[7. Learning checklist]
```

1. **Start:** the student enters their name on the landing page.
2. **Quiz:** five quick steps covering stage (after 10th, after 12th or after diploma), stream, interests (RIASEC types such as Hands-on or Investigative), strengths (such as Maths or Programming) and a career goal.
3. **Dashboard:** shows the top matching careers with match % and an AI explanation, the next three roadmap steps, skills to build and next actions. The student can compare careers side by side and download a PDF report.
4. **Roadmap Explorer:** an interactive graph of every route for their stage. Clicking a step opens its details and matching colleges. The **College Finder** page searches all listed colleges directly.
5. **AI Mentor:** "Ask AI Mentor about this path" opens a chat already filled in with a question about that step.
6. **Resume Studio:** upload a resume, pick a target role and get a score with improvements.
7. **Progress:** explored steps, the checklist and the resume score are saved in the browser, so the student can come back later.

---

## ✨ Features

### 🗺️ Roadmap Explorer
- **37 steps** across three stages: after 10th (Science PCM/PCB, Commerce, Arts, 8 diploma branches, ITI, vocational), after 12th (B.Tech, emerging-tech degrees, MBBS, pharmacy, B.Com, BBA, CA, CS, law, design, BA/B.Sc, defence) and after diploma (DSE, SSC JE, RRB JE, state JE/PSU jobs, private sector, apprenticeships, higher studies).
- **Stream filter:** shows only the steps that fit the student's stream, for example Diploma Computer Engineering.
- **Step details:** duration, eligibility, entrance exams, top branches or roles, indicative salary, official links and the last update date.
- **Matching colleges:** AICTE institutions for that step, filterable by state.
- **Cross-stage links:** dashed nodes show where a path continues into the next stage, and clicking them jumps there.
- **Progress:** each step can be marked as explored.

### 🤖 AI Mentor
- Available as a full page and as a floating chat button on every page.
- Uses the student's stage, stream, goal and the roadmap step being discussed.
- Answers are built from official policy notes (NEP 2020, diploma and DSE rules, entrance exams), and each answer lists its sources.
- Suggested questions for each stage, for example "How does DSE admission work?".
- Powered by Gemini and Groq. The live site has both keys set; Groq is the one answering at the moment.
- If no AI provider is reachable, the mentor still answers from its built-in knowledge base (see [How the AI Mentor answers](#ai-mentor)).

### 📄 Resume Studio
- Upload a **PDF or DOCX** (up to 5 MB). The file is analysed in memory and not stored.
- Choose one of **22 target roles**: Software Developer, Full Stack Developer, AI/ML Engineer, Data Scientist, Data Analyst, Information Technology, Mechanical, Civil, Electrical and Electronics Engineer, Diploma Engineer (Fresher), Graphic / UI Designer, Content Writer / Journalist, Digital Marketing, Teacher / Trainer, Healthcare / Nursing, Legal Associate, Finance, Finance / Accounting, Sales, Business Development and HR.
- **ATS score out of 100** with four parts: keywords, impact, formatting and completeness.
- **Matched and missing skills** for the role.
- **Section feedback** and **bullet rewrites** with a strong action verb and a measurable result.
- **Learning checklist:** each missing skill comes with free resources (roadmap.sh, SWAYAM/NPTEL, Coursera audit, YouTube) and a mini-project idea.

### 🎯 Career matching
- Ranks **107 curated Indian careers**, from software developer and CA to fashion designer, electrician, IAS officer and pilot, using interests, strengths, goal and stream. Interest profiles come from the U.S. O*NET database.
- Only careers the student's stream can actually lead to are shown.
- Each career shows the match %, why it fits, the Indian route (exams and courses) and typical pay in INR.
- **AI explanation:** a short paragraph that explains, in plain words, why the top careers suit the student. It uses the AI model when a key is set and a template otherwise.
- **Compare careers:** pick 2 or 3 careers and see match, field, route, pay, skills and roadmap side by side.
- **PDF career report:** one click builds a printable report (profile, careers, roadmap, skills, next actions) that the browser saves as a PDF.

### 🌐 English and Hindi
- A toggle in the header switches the whole interface between English and Hindi. The choice is saved in the browser.
- The AI Mentor answers in the chosen language. Career names, courses and exam names stay in English, as on official portals.

### 🏫 College Finder
- A dedicated **College Finder** page in the sidebar, in English and Hindi.
- Searches about **7,900 AICTE-listed institutions**: 3,585 diploma, 2,959 engineering and 3,465 management.
- Filter by college name, programme type, state, district, ownership and branch, with paging.
- Each result shows ownership, university, programmes, branches and intake, and flags women-only and minority institutions.
- Clear messages and a retry button when the free server is waking up.
- The same search also powers the college list inside each roadmap step.

### 📊 Class 10 stream recommender
- The original assessment: pick favourite subjects, skills and interests, and get the best of 12 Class 11 streams with a confidence level and follow-up questions.
- Understands everyday words such as "maths", "accounts", "coding" or "banking", and gives finance and commerce interests the right weight, so a finance-minded student is pointed to Commerce with Maths rather than Science.
- Also includes a stream catalogue and a career explorer.

### 🔄 Self-updating education data
- Every Monday, a GitHub Actions job checks AICTE, UGC, NTA, Maharashtra CET Cell and Ministry of Education pages for changes.
- New official PDFs are added to the mentor's library, and proposed data changes are opened as a pull request for a human to approve.

### 📱 Works everywhere
- Responsive on phones, tablets and desktops. No sign-up needed; progress is saved in the browser.

---

## 📸 Screenshots

<table>
  <tr>
    <td width="50%" align="center"><b>Student dashboard</b><br /><br /><img src="docs/screenshots/dashboard.png" alt="Student dashboard" /></td>
    <td width="50%" align="center"><b>College Finder</b><br /><br /><img src="docs/screenshots/college_finder.png" alt="College Finder" /></td>
  </tr>
  <tr>
    <td width="50%" align="center"><b>Roadmap Explorer</b><br /><br /><img src="docs/screenshots/roadmap.png" alt="Roadmap Explorer" /></td>
    <td width="50%" align="center"><b>AI Mentor on a roadmap step</b><br /><br /><img src="docs/screenshots/mentor.png" alt="AI Mentor" /></td>
  </tr>
  <tr>
    <td width="50%" align="center"><b>Resume Studio</b><br /><br /><img src="docs/screenshots/resume.png" alt="Resume Studio" /></td>
    <td width="50%" align="center"><b>Stream recommender results</b><br /><br /><img src="docs/screenshots/stream_results.png" alt="Stream recommender results" /></td>
  </tr>
</table>

<table>
  <tr>
    <td width="30%" align="center"><img src="docs/screenshots/mobile.png" alt="Mobile view" width="240" /></td>
    <td width="70%" valign="middle">
      <h3>📱 Works on phones</h3>
      <p>Every page adapts to small screens. Progress is saved in the browser, so students can close the app and continue later.</p>
    </td>
  </tr>
</table>

---

## 🔗 Live links

| | Link |
|---|---|
| 🌐 **App (Netlify)** | https://career-forge-ai-yprq.netlify.app/ |
| 🌐 **App (GitHub Pages)** | https://sohans8.github.io/career-forge-ai/ |
| ⚙️ **API** | https://career-copilot-api-lw76.onrender.com |
| 📘 **API docs (Swagger)** | https://career-copilot-api-lw76.onrender.com/docs |
| ❤️ **Health check** | https://career-copilot-api-lw76.onrender.com/api/v1/health |

> [!NOTE]
> The API runs on Render's free plan. It sleeps after about 15 minutes without visitors, so the first visit after that can take up to a minute. After that it is fast.

---

## 🏗️ Architecture

```mermaid
flowchart TB
  subgraph FE["Frontend: React 18 + Vite + Tailwind (Netlify / GitHub Pages)"]
    P1[Onboarding wizard] --> P2[Student dashboard]
    P3[Roadmap Explorer]
    P4[AI Mentor page and widget]
    P5[Resume Studio]
    P6[Stream assessment, catalogue, careers]
  end
  subgraph BE["Backend: FastAPI (Render)"]
    R1["/api/guidance"] --> S1[guidance_service]
    R2["/api/roadmaps"] --> S2[roadmap_service]
    R3["/api/colleges"] --> S3[college_service]
    R4["/api/mentor"] --> S4[mentor_service]
    R5["/api/resume"] --> S5[resume_service]
    R6["/api/v1/recommend"] --> S6[recommendation_service]
    S4 --> RAG[rag_service: TF-IDF search]
    S4 --> LLM[llm_service: Gemini, Groq backup]
    S5 --> LLM
  end
  subgraph DATA["Data files (backend/data)"]
    D1[(roadmaps_india.json)]
    D2[(aicte_colleges.json)]
    D3[(india_careers.json + onet_skills.json)]
    D4[(job_skills_ats.csv)]
    D5[(rag_policies/)]
    D6[(raw/ v1 CSVs + ML model)]
  end
  FE -->|HTTPS JSON| BE
  S1 --> D3
  S2 --> D1
  S3 --> D2
  S5 --> D4
  RAG --> D5
  S6 --> D6
```

| Layer | What it does |
|---|---|
| **Frontend** | A single-page React app. `ProfileContext` keeps the profile, dashboard, resume score, checklist and explored steps in `localStorage`. `MentorContext` holds the chat and the roadmap step being asked about. All calls go through `services/api.js` (Axios, 60-second timeout for Render wake-ups). |
| **Backend** | FastAPI with one router per area and one service per job. There is no database: data files load into memory on first use, which keeps responses fast and hosting free. Input is validated with Pydantic, for example message length, upload size and allowed stages. |
| **Data** | Five compact datasets built from public sources by `fetch_datasets.py` and checked by `validate_data.py`. |
| **AI** | `llm_service` calls Gemini, Groq or OpenAI over HTTPS with automatic fallback. No AI SDKs are needed. |
| **Automation** | GitHub Actions runs the tests on every push and the education-data watcher every Monday. |

More detail: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## 🧠 How the intelligence works

### Career matching (dashboard)

Careers come from a curated catalogue of **107 Indian careers** (`india_careers.json`). Each one lists the streams that can lead to it, the roadmap steps it uses, the Indian entry route, typical pay, practical skills and goal keywords.

1. **Stream filter.** Only careers the student's stream can reach are considered. For example, Doctor (MBBS) needs PCB and is never shown to Commerce students.
2. **Score from 0 to 100%:**

   | Part | Weight | How it is measured |
   |---|---|---|
   | Interests | 50% | The career's RIASEC profile from O*NET (1–7 scale mapped to 0–1), weighted 1.0 / 0.8 / 0.6 for the 1st, 2nd and 3rd interest, plus a bonus when the career's two strongest types are ones the student picked |
   | Strengths | 25% | Share of the student's strengths that the career uses |
   | Goal | 25% | Whether the goal names the career or one of its keywords ("CA", "full stack", "IAS"); generic words like "engineer" alone do not count |

   With very little input the score is capped, so picking one interest alone cannot give 100%. Short skill courses (ITI / NSQF level) rank slightly lower for students who already have 12th or a diploma.
3. **Selection.** A career the student named as their goal always comes first, marked "Your goal". Matches under 30% or under 60% of the best one are dropped, so the list can be shorter than 6 instead of being padded. At most 3 careers come from one field.
4. **Explanation.** Each career shows why it fits ("Fits your Creative interest, uses your Drawing & Design strength, open to Arts students"), its route and its typical pay.

The roadmap steps, skills to build, resume role and next actions are then taken from these careers.

### Roadmap

The roadmap is a JSON graph. Every step lists its `next_nodes`, so the app draws the arrows from data. A JSON Schema plus integrity checks (unique IDs, valid links, one starting point per stage) run in CI. The stream filter keeps only the steps tagged for that stream, and steps in another stage appear as dashed links.

### AI Mentor

```mermaid
flowchart LR
  Q[Question + profile + roadmap step] --> S[Search policy notes: TF-IDF, top 4 passages]
  S --> P[Build prompt with last 8 chat turns]
  P --> G{Gemini}
  G -- busy or down --> R{Groq}
  G -- answer --> A[Answer + sources]
  R -- answer --> A
  R -- down --> O[Offline answer from the knowledge base]
```

- **Retrieval:** policy notes and PDFs in `backend/data/rag_policies/` are split into overlapping chunks and indexed with scikit-learn TF-IDF. The index rebuilds automatically when files change.
- **Prompt:** the system prompt contains the student's stage, stream and goal, the selected roadmap step and the retrieved passages, and tells the model to point to official portals.
- **Reliability:** if a provider fails, the next one is tried. If a provider has retired a model, the app asks the provider for its current models, switches to a suitable one and remembers it. If no AI is reachable, the student still gets an answer built from the roadmap step and the notes.
- **Language:** the mentor answers in English or Hindi, following the toggle in the header.

**When does it use AI, and when the knowledge base?**

- The knowledge base is used for **every** question. With a working key, the retrieved passages are sent to the AI, which writes the answer. Without one, the app writes the answer itself from the same passages, says it is in offline mode and lists its sources.
- There is **no fixed number of questions** before a switch. The app moves to the next option only when a call fails: Gemini first, then Groq, then the offline answer. A call fails when a key is wrong, the provider's daily free limit is used up, the provider is down or the model was retired.
- **Free-tier limits** are set by Google and Groq, not by this app, and they change. At the time of writing, Groq's free Llama 70B model allows about 30 requests a minute and about 100,000 tokens a day. Each mentor question uses roughly 2,000–3,000 tokens, which works out to very roughly 30–50 AI answers a day. Gemini's free Flash models allow about 10 requests a minute and a few hundred a day. Each dashboard visit also uses one request for the AI explanation. Limits reset daily; until then students get knowledge-base answers. Current values: [Gemini](https://ai.google.dev/gemini-api/docs/rate-limits), [Groq](https://console.groq.com/docs/rate-limits).
- **Checking it:** `GET /api/status` shows which provider is active and the last AI error (with keys removed). Each mentor answer includes `llm_used` and `provider`.

### Resume ATS score

| Part | Weight | What is checked |
|---|---|---|
| Keywords | 40% | Weighted share of the target role's skills found in the resume (whole-word match with synonyms) |
| Impact | 25% | Share of bullet points that start with a strong action verb and contain a number or measurable result |
| Formatting | 20% | Email, phone, LinkedIn/GitHub links, length of 250–900 words, at least 4 bullets, clear sections |
| Completeness | 15% | Education, skills, projects, experience, summary, certifications and achievements sections |

The score is rule-based and explainable, so it gives the same result every time. AI only improves the bullet rewrites and adds a short summary.

### Class 10 stream recommender

- **Rule engine:** scores each of 12 streams with 40% skills, 40% interests and 20% subjects.
- **ML model:** a calibrated Logistic Regression on 240 binary features (105 subjects, 76 skills, 59 interests), trained on 600 synthetic student profiles.
- **Domain weights:** specific skills and interests (for example Financial Analysis, Banking or Biotechnology) carry their own weight for each stream instead of a broad category weight, and common short forms are mapped to the right subject, skill or interest.
- **Hybrid:** combines both. Sparse inputs lean on the rules (85% rules, 15% model). Complete inputs use 50/50, or 70/30 when the top streams are close. If the model's favourite clearly disagrees with the student's subjects and interests, the rules get 80%. Without the model file, the rules alone are used.
- **Confidence:** each result is labelled high confidence, moderate confidence, conflicting evidence or needs more information. The uncertainty score combines the gap between the top streams, how much the student filled in and how well the top stream fits, so the label and the score agree. Unclear cases come with follow-up questions, for example "finance, banking and economics, or engineering and technology?".
- **Held-out test (120 profiles):** rule engine 91.67% top-1; model and hybrid 100% top-1. The data is synthetic, so real-world accuracy will be lower. Details are in [backend/ml/README.md](backend/ml/README.md).

---

## 📊 Datasets

| File | What it holds | Source |
|---|---|---|
| `roadmaps_india.json` | 37 steps with exams, eligibility, durations, salaries, streams, college types and official links | Curated (`seed_roadmaps.py`), updated through reviewed patches |
| `aicte_colleges.json` | About 7,900 institutions with state, district, ownership, programme types, branches and intake | AICTE institutions-with-programmes list |
| `india_careers.json` | 107 Indian careers with eligible streams, roadmap steps, entry route, typical pay, skills, goal keywords and resume role | Curated (`seed_careers.py`) |
| `onet_skills.json` | 923 occupations with RIASEC interest profiles, used for the curated careers' interest scores | O*NET database (U.S. Department of Labor) |
| `job_skills_ats.csv` | Weighted skills for 22 resume roles | Hugging Face `batuhanmtl/job-skill-set` plus curated lists |
| `rag_policies/` | Notes on NEP 2020, diploma and DSE, and entrance exams, plus PDFs collected by the watcher | Curated and official portals |
| `raw/career_copilot_expanded_dataset/` | Class 10 recommender catalogue: 12 streams, 105 subjects, 76 skills, 59 interests, 104 courses, 200 careers, 1,250 rules | Curated |

The large raw source files are not stored in the repo (see `.gitignore`). Only the compact derived files are. To rebuild and check:

```bash
python -m backend.scripts.fetch_datasets            # build what is missing
python -m backend.scripts.fetch_datasets --force    # rebuild everything
python -m backend.scripts.fetch_datasets --audit    # show what is present
python -m backend.scripts.seed_careers              # rebuild the curated career catalogue
python -m backend.scripts.validate_data             # schema and integrity checks
```

Each builder uses local raw files first, then a public online source, then a small built-in sample, so the app always starts. Pharmacy colleges are approved by the Pharmacy Council of India rather than AICTE, so the pharmacy steps link to pci.nic.in instead of listing colleges.

---

## 🛠️ Tech stack

| Area | Technology |
|---|---|
| Frontend | React 18, Vite 6, Tailwind CSS 3, React Flow (graph), Axios, Lucide icons |
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic 2, httpx |
| Machine learning and search | scikit-learn (Logistic Regression, TF-IDF), pandas, NumPy, joblib |
| Documents | pypdf, python-docx |
| AI providers | Google Gemini, Groq (OpenAI also supported) |
| Data checks | jsonschema |
| Testing and CI | pytest, GitHub Actions |
| Hosting | Netlify and GitHub Pages (frontend), Render (backend) |

---

## 📁 Project structure

```
career-forge-ai/
├── backend/
│   ├── app/
│   │   ├── main.py                 FastAPI app, CORS, error handlers, routers
│   │   ├── config.py               settings from environment variables
│   │   ├── routes/
│   │   │   ├── platform.py         roadmaps, colleges, mentor, resume, guidance, status
│   │   │   └── recommendation.py   Class 10 stream recommender
│   │   ├── services/
│   │   │   ├── roadmap_service.py  graph loading and stream filtering
│   │   │   ├── college_service.py  AICTE college search
│   │   │   ├── guidance_service.py quiz and career matching
│   │   │   ├── mentor_service.py   AI Mentor prompt, answer and offline fallback
│   │   │   ├── rag_service.py      TF-IDF search over policy notes
│   │   │   ├── llm_service.py      Gemini / Groq / OpenAI with fallback
│   │   │   ├── resume_service.py   resume parsing, ATS score, learning plan
│   │   │   └── recommendation_service.py  hybrid rule + ML stream recommender
│   │   └── models/schemas.py       request and response models
│   ├── data/                       the datasets, JSON schema and policy notes
│   ├── scripts/
│   │   ├── fetch_datasets.py       builds the datasets
│   │   ├── seed_roadmaps.py        builds the roadmap graph
│   │   ├── seed_careers.py         builds the Indian career catalogue
│   │   ├── validate_data.py        checks every dataset
│   │   └── update_education_data.py  weekly education-notice watcher
│   ├── ml/                         training, evaluation and robustness study
│   └── tests/                      69 pytest tests
├── frontend/
│   └── src/
│       ├── pages/                  StudentDashboard, RoadmapPage, CollegeFinderPage, MentorPage, ResumePage
│       ├── components/             OnboardingWizard, CompareModal, MentorChat, MentorWidget, Sidebar, Header
│       ├── context/                ProfileContext, MentorContext
│       ├── i18n/                   English and Hindi text, language toggle
│       ├── utils/report.js         printable PDF career report
│       ├── views/                  Class 10 assessment, results, streams, careers
│       ├── data/                   quiz fallback and option lists
│       └── services/api.js         API client
├── docs/                           ARCHITECTURE.md, project report, screenshots
├── .github/workflows/              ci.yml, auto_sync_education.yml
├── render.yaml                     Render backend settings
├── netlify.toml                    Netlify frontend settings
├── requirements.txt                points to backend/requirements.txt
├── .env.example                    list of settings
└── LICENSE
```

---

## 🚀 Run it locally

You need **Python 3.11** and **Node.js 20**.

```bash
git clone https://github.com/sohans8/career-forge-ai.git
cd career-forge-ai

# 1. Start the backend (http://127.0.0.1:8000)
python -m pip install -r backend/requirements-dev.txt
python -m uvicorn backend.app.main:app --reload --port 8000

# 2. Start the frontend in a second terminal (http://localhost:5173)
cd frontend
npm install
npm run dev
```

All data is already in the repo, so nothing else needs downloading.

- **Which backend the frontend uses:** without a setting, the frontend calls the live Render API. To use your local backend, create `frontend/.env.local` with `VITE_API_BASE_URL=http://127.0.0.1:8000` (see `frontend/.env.example`). Real `.env` files are ignored by git.
- **AI locally:** copy `.env.example` to `backend/.env` and add a key. Without a key the mentor works in offline mode from the knowledge base.

---

## ⚙️ Configuration

Set these on the host (for example Render → Environment) or in `backend/.env` for local use.

> **Where are the keys?** For security, API keys are never stored in this repository, so the code itself has none ("Default" below means the value in the code). The live backend's Gemini and Groq keys are saved privately in Render → Environment, and that is where they are changed.

| Name | Default in code | Live site (Render) | What it does |
|---|---|---|---|
| `GEMINI_API_KEY` | empty | set | Google Gemini key ([get one](https://aistudio.google.com/apikey), free tier) |
| `GROQ_API_KEY` | empty | set | Groq key ([get one](https://console.groq.com/keys), free tier) |
| `OPENAI_API_KEY` | empty | not used | OpenAI key ([get one](https://platform.openai.com/api-keys), paid) |
| `LLM_PROVIDER` | `auto` | default | `auto` uses the first key it finds. Set `gemini`, `groq` or `openai` to choose one |
| `GEMINI_MODEL` | `gemini-2.0-flash` | default | Starting Gemini model. If the provider retires it, the app switches to a current one automatically |
| `GROQ_MODEL` | `llama-3.3-70b-versatile` | default | Starting Groq model, switched the same way |
| `OPENAI_MODEL` | `gpt-4o-mini` | not used | Starting OpenAI model |
| `LLM_TIMEOUT_SECONDS` | `45` | default | How long to wait for the AI |
| `CORS_ORIGINS` | `*` | default | Websites allowed to call the API |
| `MAX_UPLOAD_MB` | `5` | default | Largest resume upload |
| `DATA_DIR` | `backend/data` | default | Alternative data folder |
| `VITE_API_BASE_URL` | Render API address | default | Frontend: which API to call |

---

## 🔌 API reference

Try every endpoint in the browser at [/docs](https://career-copilot-api-lw76.onrender.com/docs).

| Method | Path | What it does |
|---|---|---|
| GET | `/api/v1/health` | Health check, returns `{"status": "ok"}` |
| GET | `/api/status` | Dataset counts, search index size and AI status (never keys) |
| GET | `/api/guidance/quiz` | Onboarding quiz: stages, streams, interests, strengths |
| POST | `/api/guidance/recommend` | Dashboard: top careers, roadmap steps, skills to build, next actions |
| POST | `/api/guidance/explain` | Plain-language explanation of the top careers (`lang`: `en` or `hi`) |
| GET | `/api/roadmaps?stage=&stream=` | Roadmap graph for `after_10th`, `after_12th` or `after_diploma` |
| GET | `/api/roadmaps/meta` | Version, last update and stage list |
| GET | `/api/roadmaps/nodes/{id}` | One roadmap step |
| GET | `/api/colleges` | College search: `state`, `type`, `branch`, `district`, `ownership`, `q`, `limit` (1–100), `offset` |
| GET | `/api/colleges/states` | States with listed colleges |
| POST | `/api/mentor/chat` | Ask the AI Mentor (optional `lang`: `en` or `hi`) |
| GET | `/api/mentor/prompts?stage=&lang=` | Suggested questions for a stage |
| GET | `/api/resume/roles` | The 22 target roles |
| POST | `/api/resume/analyze` | Upload a PDF/DOCX `file` with a `target_role` |
| POST | `/api/v1/recommend` | Class 10 stream recommendation |

**Example: ask the AI Mentor**

```bash
curl -X POST https://career-copilot-api-lw76.onrender.com/api/mentor/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How does DSE admission work?", "node_id": "ad_dse",
       "profile": {"stage": "after_diploma", "stream": "dip_cs"}}'
```

```json
{
  "reply": "Direct Second Year (DSE) lets diploma holders join the second year of B.E./B.Tech ...",
  "sources": ["02_diploma_and_dse_guide.md"],
  "llm_used": true,
  "provider": "gemini"
}
```

**Example: personal dashboard**

```bash
curl -X POST https://career-copilot-api-lw76.onrender.com/api/guidance/recommend \
  -H "Content-Type: application/json" \
  -d '{"stage": "after_diploma", "stream": "dip_cs", "interests": ["I", "R"],
       "strengths": ["programming"], "career_goal": "Full stack developer"}'
```

Returns `top_careers` (title, match %, why it fits, route, typical pay, skills, `is_goal`), `recommended_roadmap`, `skill_gap_summary`, `next_actions` and `suggested_resume_role`.

---

## 🧪 Testing and CI

```bash
python -m pytest backend/tests -q        # 69 tests, no internet or keys needed
python -m backend.scripts.validate_data  # dataset checks
cd frontend && npm run build             # production build
```

| Test file | What it covers |
|---|---|
| `test_roadmaps_colleges.py` | Every stage returns a valid graph, stream filters, required fields, invalid input, college search and paging, every step with a college list matches real colleges |
| `test_guidance_mentor.py` | Quiz, career matching (every stage / stream / interest combination: only stream-eligible careers, valid steps and roles, scores 0–100%, goal career first, weak matches dropped), the mentor with and without AI, provider fallback, retired-model switching, citation clean-up, status and health |
| `test_resume.py` | PDF and DOCX reading, skill matching, bullet rewrites, upload limits and wrong file types |
| `test_stream_recommendation.py` | Class 10 stream recommender: finance, engineering, medical, commerce, mixed and sparse profiles, the careers shown under each stream, results without the ML model, and consistent confidence labels |
| `test_data_pipeline.py` | Dataset validation and the watcher's safety rules: allowed domains, field filtering and approval before apply |

**GitHub Actions (`ci.yml`)** runs on every push and pull request. It installs the backend, validates the data, runs all tests, starts the server and calls the main endpoints, then builds the frontend. The badge at the top shows the latest result.

---

## 🔄 Automation

| What | When | File |
|---|---|---|
| Tests, data checks and build | Every push and pull request | `.github/workflows/ci.yml` |
| Education notice watcher | Every Monday 09:00 IST, or manually | `.github/workflows/auto_sync_education.yml` |
| Backend deploy | Every push (Render auto-deploy) | `render.yaml` |
| Frontend deploy | Every push (Netlify) | `netlify.toml` |

**How the weekly watcher works** (`backend/scripts/update_education_data.py`):

1. **Watch:** fetch AICTE, UGC, NTA, CET Cell and Ministry of Education pages and keep only those whose content changed.
2. **Collect:** download up to 5 new PDFs per run (25 MB each), only over HTTPS from official government domains.
3. **Extract:** an AI model turns changed notices into proposed data changes. Fetched text is treated as untrusted: changes may only update existing steps and a fixed list of fields, and must keep the graph valid.
4. **Stage:** proposed changes are saved as `pending`, and the mentor's search index is rebuilt.
5. **Review:** the workflow opens a pull request. Nothing reaches the live data until a person approves it:

```bash
python -m backend.scripts.update_education_data --apply backend/data/staged_patches/<file>.json
```

---

## ☁️ Deployment

| Part | Host | Build | Start |
|---|---|---|---|
| Backend | Render (free plan) | `pip install -r requirements.txt` | `python -m uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT` |
| Frontend | Netlify | `npm run build` in `frontend/` | static files from `frontend/dist` |
| Frontend mirror | GitHub Pages (`gh-pages` branch) | `npx vite build --base=/career-forge-ai/` | static files |

- **Render:** `render.yaml` holds the full service definition, including the health check at `/api/v1/health` and Python 3.11 from `.python-version`. AI keys are added in the Render dashboard under Environment.
- **Netlify:** `netlify.toml` sets the build folder, Node 20 and the rule that sends every route to `index.html`.
- **Data:** all derived data is in the repo, so no download step runs at deploy time.

---

## 🧩 Limitations and future scope

**Current limitations**
- Exam rules, cut-offs and salaries change every year. Values are indicative, and each step links to its official source.
- College search covers AICTE-approved institutions only. Medical, pharmacy, law and many university colleges are approved by other bodies.
- The Class 10 stream model was trained on synthetic profiles.
- Progress is stored in the browser. There are no user accounts yet.
- The interface is in English and Hindi. Career names, routes and exam names stay in English, and the Hindi text has not yet been reviewed by a native speaker.

**Ideas for future work**
- User accounts so progress syncs across devices.
- A Marathi version.
- More states' admission rules and NIRF rankings in college search.
- Real, anonymised student outcomes to retrain the stream model.

---

## 🙏 Data sources

AICTE · O*NET (U.S. Department of Labor, CC BY 4.0) · Hugging Face `batuhanmtl/job-skill-set` · roadmap.sh · official portals of NTA, UGC, Ministry of Education, Maharashtra CET Cell, PCI and DGT.

## 📄 License

Released under the [MIT License](LICENSE).


