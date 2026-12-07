# Graph Report - simula  (2026-12-07)

## Corpus Check
- 189 files · ~108,225 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .toml 1)

## Summary
- 432 nodes · 638 edges · 90 communities (22 shown, 68 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 2 edges (avg confidence: 0.85)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `266b3389`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- daftar/page.tsx
- MateriView.tsx
- Quiz Page
- AdminPage
- admin/page.tsx
- TieredViews.tsx
- AI Chatbot RAG & Guardrail
- belajar/[id]/page.tsx
- Root Package
- administration.py
- create_material
- materi/page.tsx
- admin_service.py
- LevelPath.tsx
- backend-types.ts
- get
- accounts
- StudentsView
- test_admin_tools.py
- SchoolsView
- post
- decision
- MaterialPage
- CertificateTemplate
- MateriView
- ref_next

## God Nodes (most connected - your core abstractions)
1. `useApiData()` - 13 edges
2. `ApiState()` - 13 edges
3. `StudentsView()` - 13 edges
4. `AdminPage()` - 12 edges
5. `QuizPage()` - 12 edges
6. `SchoolsView()` - 12 edges
7. `CertificatesView()` - 10 edges
8. `AnswerArea()` - 8 edges
9. `PasswordForm()` - 8 edges
10. `CertificateTemplate()` - 7 edges

## Surprising Connections (you probably didn't know these)
- `create_material()` --calls--> `create_material()`  [EXTRACTED]
  backend/app/api/v1/administration.py → backend/app/services/admin_service.py
- `delete_module()` --calls--> `delete_module()`  [EXTRACTED]
  backend/app/api/v1/administration.py → backend/app/services/admin_service.py
- `AdminPage()` --calls--> `MateriView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/MateriView.tsx
- `AdminPage()` --calls--> `remove()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `SchoolsView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (90 total, 68 thin omitted)

### Community 4 - "daftar/page.tsx"
Cohesion: 0.11
Nodes (9): Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle(), ProfilPage(), AuthGate(), GateShell() (+1 more)

### Community 5 - "MateriView.tsx"
Cohesion: 0.07
Nodes (4): CATEGORIES, MaterialTabFilter, MateriViewProps, TYPE_LABEL

### Community 8 - "Quiz Page"
Cohesion: 0.08
Nodes (28): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+20 more)

### Community 19 - "AdminPage"
Cohesion: 0.21
Nodes (12): CertificatesView(), act(), approve(), reject(), Notice(), ReportsView(), exportExcel(), SchoolPicker() (+4 more)

### Community 23 - "TieredViews.tsx"
Cohesion: 0.11
Nodes (9): Credential, NEW_INSTRUCTOR, QueueItem, SchoolSummary, STATUS_LABEL, STATUS_STYLE, Summary, TemplateInfo (+1 more)

### Community 25 - "AI Chatbot RAG & Guardrail"
Cohesion: 0.28
Nodes (8): Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed), SIMULA Main README, Docker Compose setup (db pgvector, migrate, api), Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY), knowledge_base.json (1,287 chunks, 768-dim gemini-embedding-001), seed_pgvector.py (document_chunks table), AI Chatbot RAG & Guardrail, SIMULA - Sistem Pembelajaran PMR Mula

### Community 42 - "belajar/[id]/page.tsx"
Cohesion: 0.14
Nodes (5): kindStyle, ModulePage(), Quiz, QuizCard(), Step()

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

### Community 68 - "create_material"
Cohesion: 0.29
Nodes (4): certificate_template_settings(), create_material(), edit_material(), edit_material()

### Community 74 - "materi/page.tsx"
Cohesion: 0.08
Nodes (12): actStyle, artByKey, badge, Item, Kind, Sort, sortOptions, Tab (+4 more)

### Community 75 - "admin_service.py"
Cohesion: 0.13
Nodes (9): delete_material(), publish_module(), unpublish_module(), create_material(), delete_material(), delete_module(), editable_admin_module(), publish_module() (+1 more)

### Community 77 - "LevelPath.tsx"
Cohesion: 0.18
Nodes (7): MateriPage(), toItem(), ApiState(), useApiData(), Level, LevelPath(), Status

### Community 78 - "backend-types.ts"
Cohesion: 0.15
Nodes (12): Account, AdminTab, BankQuestion, ContentTree, Lesson, Material, Member, Module (+4 more)

### Community 79 - "get"
Cohesion: 0.20
Nodes (9): certificate_template_info(), certificate_template_preview(), certificates(), content(), materials(), overview(), content(), materials() (+1 more)

### Community 80 - "accounts"
Cohesion: 0.24
Nodes (8): members(), registrations(), workspace(), account_out(), accounts(), members(), _staff(), workspace()

### Community 81 - "StudentsView"
Cohesion: 0.43
Nodes (8): Credentials(), StudentsView(), act(), addStudent(), decide(), importFile(), reset(), toggle()

### Community 82 - "test_admin_tools.py"
Cohesion: 0.43
Nodes (4): _module(), test_delete_level_only_when_draft_and_unused(), test_material_with_student_progress_cannot_be_deleted(), test_workspace_lists_archived_questions_and_admins()

### Community 84 - "post"
Cohesion: 0.40
Nodes (3): approve_certificates(), certificate_template_upload(), upload_image()

### Community 85 - "decision"
Cohesion: 0.33
Nodes (3): decide_certificate(), decision(), registration()

### Community 86 - "MaterialPage"
Cohesion: 0.40
Nodes (3): embed(), MaterialPage(), PageReader()

### Community 87 - "CertificateTemplate"
Cohesion: 0.83
Nodes (4): CertificateTemplate(), act(), remove(), upload()

### Community 88 - "MateriView"
Cohesion: 0.67
Nodes (3): categoryName(), MateriView(), tabOf()

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 251 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **68 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ApiState()` connect `LevelPath.tsx` to `daftar/page.tsx`, `Quiz Page`, `belajar/[id]/page.tsx`, `materi/page.tsx`, `profil/page.tsx`, `AdminPage`, `MaterialPage`, `admin/page.tsx`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `daftar/page.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.11462450592885376 - nodes in this community are weakly interconnected._
- **Why does `StudentsView()` connect `StudentsView` to `AdminPage`, `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `MateriView.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07142857142857142 - nodes in this community are weakly interconnected._
- **Why does `SchoolsView()` connect `SchoolsView` to `AdminPage`, `admin/page.tsx`, `TieredViews.tsx`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.07926829268292683 - nodes in this community are weakly interconnected._