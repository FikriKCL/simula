# Graph Report - simula  (2026-12-14)

## Corpus Check
- 197 files · ~146,731 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .toml 1)

## Summary
- 595 nodes · 957 edges · 92 communities (27 shown, 65 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.85)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `d21f3a74`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- certificate_service.py
- MateriView.tsx
- transactional
- Quiz Page
- administration.py
- content.py
- post
- pdf_bytes
- daftar/page.tsx
- AdminPage
- admin/page.tsx
- TieredViews.tsx
- AI Chatbot RAG & Guardrail
- belajar/[id]/page.tsx
- chunk_and_embed.py
- Root Package
- get
- test_certificate_approval.py
- materi/page.tsx
- import_modules.py
- AuthGate.tsx
- backend-types.ts
- CertificatesView
- approve_many
- StudentsView
- test_admin_tools.py
- ApiState
- CertificateTemplate
- MateriView

## God Nodes (most connected - your core abstractions)
1. `StudentsView()` - 13 edges
2. `ApiState()` - 13 edges
3. `useApiData()` - 13 edges
4. `SchoolsView()` - 12 edges
5. `AdminPage()` - 12 edges
6. `QuizPage()` - 12 edges
7. `CertificatesView()` - 11 edges
8. `import_topic()` - 10 edges
9. `PasswordForm()` - 8 edges
10. `build_chunks()` - 8 edges

## Surprising Connections (you probably didn't know these)
- `AdminPage()` --calls--> `StudentsView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `remove()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `AdminPage()` --calls--> `CertificatesView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/TieredViews.tsx
- `download()` --calls--> `downloadable()`  [EXTRACTED]
  backend/app/api/v1/content.py → backend/app/services/certificate_service.py
- `decide_certificate()` --calls--> `decide()`  [EXTRACTED]
  backend/app/api/v1/administration.py → backend/app/services/certificate_service.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (92 total, 65 thin omitted)

### Community 4 - "certificate_service.py"
Cohesion: 0.15
Nodes (6): certificates(), decide(), downloadable(), owned(), queue(), _review()

### Community 5 - "MateriView.tsx"
Cohesion: 0.07
Nodes (4): CATEGORIES, MaterialTabFilter, MateriViewProps, TYPE_LABEL

### Community 6 - "transactional"
Cohesion: 0.24
Nodes (7): certificate_template_settings(), create_material(), edit_material(), create_material(), delete_material(), edit_material(), editable_admin_module()

### Community 8 - "Quiz Page"
Cohesion: 0.08
Nodes (28): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+20 more)

### Community 9 - "administration.py"
Cohesion: 0.19
Nodes (6): certificate_template_delete(), decide_certificate(), decision(), delete_material(), delete_module(), delete_module()

### Community 10 - "content.py"
Cohesion: 0.06
Nodes (24): bank(), catalogue(), certificates(), check_answer(), completed(), detail(), material_create(), material_delete() (+16 more)

### Community 13 - "post"
Cohesion: 0.29
Nodes (6): certificate_template_upload(), publish_module(), unpublish_module(), upload_image(), publish_module(), unpublish_module()

### Community 14 - "pdf_bytes"
Cohesion: 0.22
Nodes (6): certificate_pdf(), certificate_template_preview(), download(), approver_name(), pdf_bytes(), review_pdf()

### Community 15 - "daftar/page.tsx"
Cohesion: 0.25
Nodes (5): Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle()

### Community 19 - "AdminPage"
Cohesion: 0.15
Nodes (8): ReportsView(), exportExcel(), SchoolPicker(), SchoolsView(), today(), useApi(), useSchools(), AdminPage()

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
Cohesion: 0.05
Nodes (29): _dir(), image_path(), info(), _pdf_to_png(), remove(), save_image(), save_settings(), settings() (+21 more)

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

### Community 66 - "get"
Cohesion: 0.17
Nodes (13): certificate_template_info(), content(), materials(), members(), overview(), registrations(), workspace(), accounts() (+5 more)

### Community 68 - "test_certificate_approval.py"
Cohesion: 0.36
Nodes (6): passed_post_test(), test_only_central_admin_can_decide(), test_pdf_uses_account_name_and_only_admin_issues_or_revokes(), test_pending_certificate_is_not_valid_yet(), test_queue_filters_and_bulk_approve(), test_rejection_needs_reason_and_repass_requeues()

### Community 74 - "materi/page.tsx"
Cohesion: 0.08
Nodes (12): actStyle, artByKey, badge, Item, Kind, Sort, sortOptions, Tab (+4 more)

### Community 75 - "import_modules.py"
Cohesion: 0.09
Nodes (18): clean_text(), ensure_level(), ensure_quizzes(), import_all(), import_book(), import_topic(), imported(), lesson_intro() (+10 more)

### Community 77 - "AuthGate.tsx"
Cohesion: 0.18
Nodes (4): AuthGate(), GateShell(), PasswordForm(), nextConfig

### Community 78 - "backend-types.ts"
Cohesion: 0.15
Nodes (12): Account, AdminTab, BankQuestion, ContentTree, Lesson, Material, Member, Module (+4 more)

### Community 79 - "CertificatesView"
Cohesion: 0.70
Nodes (5): CertificatesView(), act(), approve(), reapprove(), reject()

### Community 81 - "StudentsView"
Cohesion: 0.43
Nodes (8): Credentials(), StudentsView(), act(), addStudent(), decide(), importFile(), reset(), toggle()

### Community 82 - "test_admin_tools.py"
Cohesion: 0.43
Nodes (4): _module(), test_delete_level_only_when_draft_and_unused(), test_material_with_student_progress_cannot_be_deleted(), test_workspace_lists_archived_questions_and_admins()

### Community 86 - "ApiState"
Cohesion: 0.12
Nodes (11): embed(), MaterialPage(), PageReader(), MateriPage(), toItem(), ProfilPage(), ApiState(), useApiData() (+3 more)

### Community 87 - "CertificateTemplate"
Cohesion: 0.60
Nodes (5): CertificateTemplate(), act(), remove(), upload(), Notice()

### Community 91 - "MateriView"
Cohesion: 0.67
Nodes (3): categoryName(), MateriView(), tabOf()

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 280 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **65 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ApiState()` connect `ApiState` to `Quiz Page`, `belajar/[id]/page.tsx`, `materi/page.tsx`, `profil/page.tsx`, `AdminPage`, `admin/page.tsx`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MateriView.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07142857142857142 - nodes in this community are weakly interconnected._
- **Why does `StudentsView()` connect `StudentsView` to `AdminPage`, `admin/page.tsx`, `CertificateTemplate`, `TieredViews.tsx`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.07926829268292683 - nodes in this community are weakly interconnected._
- **Why does `SchoolsView()` connect `AdminPage` to `admin/page.tsx`, `CertificateTemplate`, `TieredViews.tsx`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `content.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06183574879227053 - nodes in this community are weakly interconnected._