# Graph Report - simula  (2026-12-14)

## Corpus Check
- 197 files · ~145,796 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .toml 1)

## Summary
- 511 nodes · 792 edges · 82 communities (18 shown, 64 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.85)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `a24ed186`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- MateriView.tsx
- Quiz Page
- AdminPage
- admin/page.tsx
- TieredViews.tsx
- AI Chatbot RAG & Guardrail
- belajar/[id]/page.tsx
- chunk_and_embed.py
- Root Package
- administration.py
- materi/page.tsx
- import_modules.py
- LevelPath.tsx
- backend-types.ts
- StudentsView
- test_admin_tools.py
- SchoolsView
- ApiState
- CertificateTemplate

## God Nodes (most connected - your core abstractions)
1. `ApiState()` - 13 edges
2. `useApiData()` - 13 edges
3. `StudentsView()` - 13 edges
4. `AdminPage()` - 12 edges
5. `QuizPage()` - 12 edges
6. `SchoolsView()` - 12 edges
7. `import_topic()` - 10 edges
8. `CertificatesView()` - 10 edges
9. `import_book()` - 8 edges
10. `parse_sections()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AdminPage()` --calls--> `MateriView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/MateriView.tsx
- `AdminPage()` --calls--> `remove()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `SchoolsView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `StudentsView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `ApiState()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/components/ApiState.tsx

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (82 total, 64 thin omitted)

### Community 5 - "MateriView.tsx"
Cohesion: 0.06
Nodes (7): CATEGORIES, categoryName(), MaterialTabFilter, MateriView(), MateriViewProps, tabOf(), TYPE_LABEL

### Community 8 - "Quiz Page"
Cohesion: 0.08
Nodes (28): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+20 more)

### Community 19 - "AdminPage"
Cohesion: 0.21
Nodes (12): CertificatesView(), act(), approve(), reject(), Notice(), ReportsView(), exportExcel(), SchoolPicker() (+4 more)

### Community 22 - "admin/page.tsx"
Cohesion: 0.06
Nodes (9): INSTRUCTOR_TABS, Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle(), AuthGate(), GateShell() (+1 more)

### Community 23 - "TieredViews.tsx"
Cohesion: 0.11
Nodes (9): Credential, NEW_INSTRUCTOR, QueueItem, SchoolSummary, STATUS_LABEL, STATUS_STYLE, Summary, TemplateInfo (+1 more)

### Community 25 - "AI Chatbot RAG & Guardrail"
Cohesion: 0.28
Nodes (8): Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed), SIMULA Main README, Docker Compose setup (db pgvector, migrate, api), Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY), knowledge_base.json (1,287 chunks, 768-dim gemini-embedding-001), seed_pgvector.py (document_chunks table), AI Chatbot RAG & Guardrail, SIMULA - Sistem Pembelajaran PMR Mula

### Community 42 - "belajar/[id]/page.tsx"
Cohesion: 0.13
Nodes (5): kindStyle, ModulePage(), Quiz, QuizCard(), Step()

### Community 46 - "chunk_and_embed.py"
Cohesion: 0.07
Nodes (19): build_chunks(), clean_heading(), embed_hash(), embedding_text(), heuristic_level(), is_front_matter(), is_garbage(), is_likely_heading() (+11 more)

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

### Community 66 - "administration.py"
Cohesion: 0.05
Nodes (38): approve_certificates(), certificate_template_delete(), certificate_template_info(), certificate_template_preview(), certificate_template_settings(), certificate_template_upload(), certificates(), content() (+30 more)

### Community 74 - "materi/page.tsx"
Cohesion: 0.08
Nodes (12): actStyle, artByKey, badge, Item, Kind, Sort, sortOptions, Tab (+4 more)

### Community 75 - "import_modules.py"
Cohesion: 0.09
Nodes (15): clean_text(), ensure_level(), ensure_quizzes(), import_all(), import_book(), import_topic(), imported(), lesson_intro() (+7 more)

### Community 77 - "LevelPath.tsx"
Cohesion: 0.17
Nodes (3): Level, Status, nextConfig

### Community 78 - "backend-types.ts"
Cohesion: 0.15
Nodes (12): Account, AdminTab, BankQuestion, ContentTree, Lesson, Material, Member, Module (+4 more)

### Community 81 - "StudentsView"
Cohesion: 0.43
Nodes (8): Credentials(), StudentsView(), act(), addStudent(), decide(), importFile(), reset(), toggle()

### Community 82 - "test_admin_tools.py"
Cohesion: 0.43
Nodes (4): _module(), test_delete_level_only_when_draft_and_unused(), test_material_with_student_progress_cannot_be_deleted(), test_workspace_lists_archived_questions_and_admins()

### Community 86 - "ApiState"
Cohesion: 0.18
Nodes (9): embed(), MaterialPage(), PageReader(), MateriPage(), toItem(), ProfilPage(), ApiState(), useApiData() (+1 more)

### Community 87 - "CertificateTemplate"
Cohesion: 0.83
Nodes (4): CertificateTemplate(), act(), remove(), upload()

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 270 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **64 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ApiState()` connect `ApiState` to `Quiz Page`, `belajar/[id]/page.tsx`, `materi/page.tsx`, `profil/page.tsx`, `LevelPath.tsx`, `AdminPage`, `admin/page.tsx`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MateriView.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.06439393939393939 - nodes in this community are weakly interconnected._
- **Why does `StudentsView()` connect `StudentsView` to `AdminPage`, `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.07926829268292683 - nodes in this community are weakly interconnected._
- **Why does `SchoolsView()` connect `SchoolsView` to `AdminPage`, `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `admin/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.06382978723404255 - nodes in this community are weakly interconnected._