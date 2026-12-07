# Graph Report - simula  (2026-12-07)

## Corpus Check
- 189 files · ~107,970 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .toml 1)

## Summary
- 283 nodes · 374 edges · 74 communities (7 shown, 67 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.85)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `4d2a9eff`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- daftar/page.tsx
- ProfilPage
- Quiz Page
- StudentsView
- admin/page.tsx
- TieredViews.tsx
- AI Chatbot RAG & Guardrail
- profil/page.tsx
- Root Package

## God Nodes (most connected - your core abstractions)
1. `StudentsView()` - 13 edges
2. `SchoolsView()` - 12 edges
3. `CertificatesView()` - 10 edges
4. `QuizPage()` - 10 edges
5. `AdminPage()` - 9 edges
6. `PasswordForm()` - 8 edges
7. `AnswerArea()` - 8 edges
8. `ReportsView()` - 7 edges
9. `useApi()` - 7 edges
10. `CertificateTemplate()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `AdminPage()` --calls--> `PasswordForm()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/components/PasswordForm.tsx
- `ProfilPage()` --calls--> `PasswordForm()`  [EXTRACTED]
  frontend/app/profil/page.tsx → frontend/components/PasswordForm.tsx
- `AdminPage()` --calls--> `CertificatesView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `ReportsView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `useSchools()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (74 total, 67 thin omitted)

### Community 4 - "daftar/page.tsx"
Cohesion: 0.12
Nodes (8): Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle(), AuthGate(), GateShell(), PasswordForm()

### Community 8 - "Quiz Page"
Cohesion: 0.08
Nodes (28): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+20 more)

### Community 19 - "StudentsView"
Cohesion: 0.10
Nodes (25): CertificatesView(), act(), approve(), reject(), CertificateTemplate(), act(), remove(), upload() (+17 more)

### Community 23 - "TieredViews.tsx"
Cohesion: 0.07
Nodes (21): Account, AdminTab, BankQuestion, ContentTree, Lesson, Material, Member, Module (+13 more)

### Community 25 - "AI Chatbot RAG & Guardrail"
Cohesion: 0.28
Nodes (8): Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed), SIMULA Main README, Docker Compose setup (db pgvector, migrate, api), Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY), knowledge_base.json (1,287 chunks, 768-dim gemini-embedding-001), seed_pgvector.py (document_chunks table), AI Chatbot RAG & Guardrail, SIMULA - Sistem Pembelajaran PMR Mula

### Community 42 - "profil/page.tsx"
Cohesion: 0.07
Nodes (8): kindStyle, ModulePage(), Quiz, QuizCard(), Step(), embed(), MaterialPage(), PageReader()

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 172 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **67 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `StudentsView()` connect `StudentsView` to `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `daftar/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11965811965811966 - nodes in this community are weakly interconnected._
- **Why does `SchoolsView()` connect `StudentsView` to `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.07926829268292683 - nodes in this community are weakly interconnected._
- **Why does `PasswordForm()` connect `daftar/page.tsx` to `profil/page.tsx`, `StudentsView`, `ProfilPage`, `admin/page.tsx`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Should `StudentsView` be split into smaller, more focused modules?**
  _Cohesion score 0.10037878787878787 - nodes in this community are weakly interconnected._