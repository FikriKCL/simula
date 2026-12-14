# Graph Report - simula  (2026-12-14)

## Corpus Check
- 199 files · ~147,705 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .example 1, .toml 1)

## Summary
- 724 nodes · 1282 edges · 95 communities (28 shown, 67 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 3 edges (avg confidence: 0.85)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `3be37f69`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- certificate_service.py
- MateriView.tsx
- create_material
- Quiz Page
- decide_certificate
- content.py
- administration.py
- pdf_bytes
- LoginScreen.tsx
- TieredViews.tsx
- admin/page.tsx
- RightPanel.tsx
- AI Chatbot RAG & Guardrail
- belajar/[id]/page.tsx
- chunk_and_embed.py
- Root Package
- get
- test_certificate_approval.py
- materi/page.tsx
- import_modules.py
- profil/page.tsx
- api.ts
- certificate_template.py
- auth.py
- certificates
- test_admin_tools.py
- ApiState
- types.ts
- test_school_admin.py
- AuthGate.tsx
- LevelPath.tsx
- test_certificate_template.py

## God Nodes (most connected - your core abstractions)
1. `api()` - 40 edges
2. `errorMessage()` - 30 edges
3. `AdminPage()` - 16 edges
4. `StudentsView()` - 15 edges
5. `RightPanel()` - 15 edges
6. `CertificatesView()` - 14 edges
7. `useApiData()` - 13 edges
8. `SchoolsView()` - 12 edges
9. `QuizPage()` - 12 edges
10. `ApiState()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `submit()` --calls--> `errorMessage()`  [EXTRACTED]
  frontend/components/LoginScreen.tsx → frontend/lib/api.ts
- `StaffCreate` --inherits--> `Register`  [EXTRACTED]
  backend/app/schemas/user.py → backend/app/schemas/auth.py
- `lock()` --calls--> `api()`  [EXTRACTED]
  frontend/app/admin/components/TieredViews.tsx → frontend/lib/api.ts
- `CertificateTemplate()` --calls--> `assetUrl()`  [EXTRACTED]
  frontend/app/admin/components/TieredViews.tsx → frontend/lib/api.ts
- `AdminPage()` --calls--> `MateriView()`  [EXTRACTED]
  frontend/app/admin/page.tsx → frontend/app/admin/components/MateriView.tsx

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (95 total, 67 thin omitted)

### Community 4 - "certificate_service.py"
Cohesion: 0.18
Nodes (6): approve_many(), certificates(), decide(), downloadable(), owned(), _review()

### Community 5 - "MateriView.tsx"
Cohesion: 0.07
Nodes (7): CATEGORIES, categoryName(), MaterialTabFilter, MateriView(), MateriViewProps, tabOf(), TYPE_LABEL

### Community 6 - "create_material"
Cohesion: 0.29
Nodes (4): certificate_template_settings(), create_material(), edit_material(), edit_material()

### Community 8 - "Quiz Page"
Cohesion: 0.09
Nodes (28): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+20 more)

### Community 10 - "content.py"
Cohesion: 0.08
Nodes (24): bank(), catalogue(), certificates(), check_answer(), completed(), detail(), download(), material_create() (+16 more)

### Community 13 - "administration.py"
Cohesion: 0.15
Nodes (7): approve_certificates(), certificate_template_upload(), publish_module(), unpublish_module(), upload_image(), publish_module(), unpublish_module()

### Community 14 - "pdf_bytes"
Cohesion: 0.22
Nodes (5): certificate_pdf(), certificate_template_preview(), approver_name(), pdf_bytes(), review_pdf()

### Community 15 - "LoginScreen.tsx"
Cohesion: 0.13
Nodes (16): AdminLoginPage(), Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle(), LoginPage(), Cloud() (+8 more)

### Community 19 - "TieredViews.tsx"
Cohesion: 0.09
Nodes (49): CertificatesView(), act(), approve(), reapprove(), reject(), CertificateTemplate(), act(), remove() (+41 more)

### Community 23 - "RightPanel.tsx"
Cohesion: 0.09
Nodes (18): Account, Bounds, clamp(), getInitials(), MobileAccountMenu(), PIKO_TIPS, ProfileChip(), readStoredHeight() (+10 more)

### Community 25 - "AI Chatbot RAG & Guardrail"
Cohesion: 0.28
Nodes (8): Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed), SIMULA Main README, Docker Compose setup (db pgvector, migrate, api), Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY), knowledge_base.json (1,287 chunks, 768-dim gemini-embedding-001), seed_pgvector.py (document_chunks table), AI Chatbot RAG & Guardrail, SIMULA - Sistem Pembelajaran PMR Mula

### Community 42 - "belajar/[id]/page.tsx"
Cohesion: 0.13
Nodes (9): kindStyle, ModulePage(), Quiz, QuizCard(), Step(), assetUrl(), Material, MaterialCard (+1 more)

### Community 46 - "chunk_and_embed.py"
Cohesion: 0.08
Nodes (20): unique_username(), build_chunks(), clean_heading(), embed_hash(), embedding_text(), heuristic_level(), is_front_matter(), is_garbage() (+12 more)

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
Cohesion: 0.05
Nodes (36): certificate_template_delete(), delete_material(), delete_module(), clean_text(), ensure_level(), ensure_quizzes(), import_all(), import_book() (+28 more)

### Community 76 - "profil/page.tsx"
Cohesion: 0.15
Nodes (3): CertificateStatus, downloadCertificate(), Profile

### Community 77 - "api.ts"
Cohesion: 0.16
Nodes (14): API_URL, ApiError, FIELD_ERRORS, fieldMessage(), GENERIC_MESSAGE, Kind, QuizResult, QuizRun (+6 more)

### Community 78 - "certificate_template.py"
Cohesion: 0.23
Nodes (8): _dir(), image_path(), info(), _pdf_to_png(), remove(), save_image(), save_settings(), settings()

### Community 80 - "auth.py"
Cohesion: 0.19
Nodes (9): Login, Register, TokenOut, SchoolAssign, SchoolsAssign, StaffCreate, StudentCreate, UserOut (+1 more)

### Community 82 - "test_admin_tools.py"
Cohesion: 0.43
Nodes (4): _module(), test_delete_level_only_when_draft_and_unused(), test_material_with_student_progress_cannot_be_deleted(), test_workspace_lists_archived_questions_and_admins()

### Community 86 - "ApiState"
Cohesion: 0.18
Nodes (9): embed(), MaterialPage(), PageReader(), MateriPage(), toItem(), ProfilPage(), ApiState(), useApiData() (+1 more)

### Community 87 - "types.ts"
Cohesion: 0.11
Nodes (22): Account, AdminTab, BankQuestion, ContentTree, Lesson, Material, Member, Module (+14 more)

### Community 91 - "test_school_admin.py"
Cohesion: 0.23
Nodes (13): make_instructor(), make_school(), setup(), test_central_admin_assigns_many_schools(), test_central_admin_must_pick_school(), test_import_is_all_or_nothing(), test_instructor_created_first_then_placed(), test_instructor_has_no_central_access() (+5 more)

### Community 92 - "AuthGate.tsx"
Cohesion: 0.26
Nodes (7): AuthGate(), GateShell(), PasswordForm(), handleLogout(), isStaff(), loginPath(), logout()

### Community 93 - "LevelPath.tsx"
Cohesion: 0.18
Nodes (4): Level, Status, PathTopic, nextConfig

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 293 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **67 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `api()` connect `TieredViews.tsx` to `Quiz Page`, `belajar/[id]/page.tsx`, `profil/page.tsx`, `api.ts`, `LoginScreen.tsx`, `admin/page.tsx`, `RightPanel.tsx`, `AuthGate.tsx`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `MateriView.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07389162561576355 - nodes in this community are weakly interconnected._
- **Why does `errorMessage()` connect `TieredViews.tsx` to `MateriView.tsx`, `Quiz Page`, `belajar/[id]/page.tsx`, `profil/page.tsx`, `api.ts`, `LoginScreen.tsx`, `admin/page.tsx`, `AuthGate.tsx`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.08819345661450925 - nodes in this community are weakly interconnected._
- **Why does `RightPanel()` connect `RightPanel.tsx` to `TieredViews.tsx`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Should `content.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07564102564102564 - nodes in this community are weakly interconnected._