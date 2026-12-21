# Graph Report - simula  (2026-12-21)

## Corpus Check
- 199 files · ~162,315 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 5, .cmd 2, .woff2 2)

## Summary
- 975 nodes · 1879 edges · 103 communities (42 shown, 61 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.88)
- Token cost: 240,202 input · 0 output

## Graph Freshness
- Built from commit: `a87305e6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- quiz_service.py
- certificate_service.py
- types.ts
- user_service.py
- Quiz Page
- test_demo_integration.py
- content.py
- MateriView.tsx
- admin_service.py
- get
- LoginScreen.tsx
- api
- report_service.py
- RightPanel.tsx
- AI Chatbot RAG & Guardrail
- daftar/page.tsx
- SoalEditView.tsx
- materi/page.tsx
- conftest.py
- chunk_and_embed.py
- Integrasi admin terbaru — desain dari admin(1).zip
- Root Package
- pdf_bytes
- TieredViews.tsx
- administration.py
- test_certificate_approval.py
- admin/page.tsx
- import_modules.py
- layout.tsx
- api.ts
- v1/test_workflows.py
- quiz.py
- setup-lokal.ps1
- test_admin_tools.py
- SoalView.tsx
- SchoolsView
- demo
- tests/test_workflows.py
- schools.py
- test_school_admin.py
- mockData.ts
- module_levels.py
- Akun siap pakai (database lokal `simula`)
- DashboardView.tsx
- decide_certificate

## God Nodes (most connected - your core abstractions)
1. `api()` - 45 edges
2. `errorMessage()` - 44 edges
3. `RightPanel()` - 17 edges
4. `AdminPage()` - 16 edges
5. `StudentsView()` - 15 edges
6. `CertificatesView()` - 14 edges
7. `get()` - 13 edges
8. `assetUrl()` - 13 edges
9. `useApiData()` - 13 edges
10. `SchoolsView()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `RootLayout()` --calls--> `AuthGate()`  [EXTRACTED]
  frontend/app/layout.tsx → frontend/components/AuthGate.tsx
- `test_self_registration_needs_approval_by_default()` --uses--> `Settings`  [INFERRED]
  backend/tests/test_demo_integration.py → backend/app/config.py
- `submit()` --calls--> `errorMessage()`  [EXTRACTED]
  frontend/components/LoginScreen.tsx → frontend/lib/api.ts
- `lock()` --calls--> `api()`  [EXTRACTED]
  frontend/app/admin/components/TieredViews.tsx → frontend/lib/api.ts
- `uploadImage()` --calls--> `errorMessage()`  [EXTRACTED]
  frontend/app/admin/components/SoalEditView.tsx → frontend/lib/api.ts

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]

## Communities (103 total, 61 thin omitted)

### Community 3 - "quiz_service.py"
Cohesion: 0.07
Nodes (46): issue(), cover_url(), edit_profile(), learning_path(), library(), material_create(), material_delete(), material_detail() (+38 more)

### Community 4 - "certificate_service.py"
Cohesion: 0.19
Nodes (8): certificates(), approve_many(), certificates(), decide(), downloadable(), owned(), queue(), _review()

### Community 5 - "types.ts"
Cohesion: 0.18
Nodes (16): avatar(), fullTopics, mapWorkspace(), Workspace, Account, AdminTab, BankQuestion, Lesson (+8 more)

### Community 6 - "user_service.py"
Cohesion: 0.13
Nodes (11): login(), register(), token_out(), username_from_email(), change_password(), create_user(), reset_password(), set_instructor_schools() (+3 more)

### Community 8 - "Quiz Page"
Cohesion: 0.07
Nodes (36): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+28 more)

### Community 9 - "test_demo_integration.py"
Cohesion: 0.15
Nodes (14): settings(), Settings, login(), staff_headers(), test_admin_draft_publish_and_student_visibility(), test_admin_image_question_snapshot(), test_admin_permissions_and_real_catalogue(), test_admin_question_edit_archive_and_upload() (+6 more)

### Community 10 - "content.py"
Cohesion: 0.09
Nodes (23): bank(), catalogue(), certificates(), check_answer(), completed(), detail(), download(), material_create() (+15 more)

### Community 12 - "MateriView.tsx"
Cohesion: 0.15
Nodes (10): validateMaterial(), CATEGORIES, categoryName(), MaterialTabFilter, MateriView(), MateriViewProps, tabOf(), TYPE_LABEL (+2 more)

### Community 13 - "admin_service.py"
Cohesion: 0.26
Nodes (11): account_out(), create_material(), delete_material(), delete_module(), edit_material(), editable_admin_module(), publish_module(), registration() (+3 more)

### Community 14 - "get"
Cohesion: 0.15
Nodes (16): certificate_template_info(), content(), materials(), members(), overview(), registrations(), workspace(), public_schools() (+8 more)

### Community 15 - "LoginScreen.tsx"
Cohesion: 0.13
Nodes (16): AdminLoginPage(), LoginPage(), AuthGate(), GateShell(), Cloud(), COPY, EyeIcon(), HeroPanel() (+8 more)

### Community 19 - "api"
Cohesion: 0.16
Nodes (33): MaterialContentFields(), pageChange(), upload(), uploadVideo(), CertificatesView(), act(), approve(), reapprove() (+25 more)

### Community 22 - "report_service.py"
Cohesion: 0.29
Nodes (8): collect(), export_xlsx(), _local(), _mean(), _school_filter(), _scores(), _sheet(), summary()

### Community 23 - "RightPanel.tsx"
Cohesion: 0.09
Nodes (20): Account, Bounds, clamp(), getInitials(), handleLogout(), MobileAccountMenu(), PIKO_TIPS, ProfileChip() (+12 more)

### Community 25 - "AI Chatbot RAG & Guardrail"
Cohesion: 0.28
Nodes (8): Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed), SIMULA Main README, Docker Compose setup (db pgvector, migrate, api), Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY), knowledge_base.json (1,287 chunks, 768-dim gemini-embedding-001), seed_pgvector.py (document_chunks table), AI Chatbot RAG & Guardrail, SIMULA - Sistem Pembelajaran PMR Mula

### Community 35 - "daftar/page.tsx"
Cohesion: 0.33
Nodes (6): Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), Sparkle(), School

### Community 36 - "SoalEditView.tsx"
Cohesion: 0.18
Nodes (9): ContentTree, codeOf(), QUESTION_TYPES, SoalEditView(), uploadImage(), SoalEditViewProps, TOPIC_OPTIONS, QuestionOption (+1 more)

### Community 42 - "materi/page.tsx"
Cohesion: 0.06
Nodes (27): kindStyle, ModulePage(), complete(), Quiz, QuizCard(), Step(), embed(), MaterialPage() (+19 more)

### Community 45 - "conftest.py"
Cohesion: 0.13
Nodes (3): gemini_api_key(), auth(), client()

### Community 46 - "chunk_and_embed.py"
Cohesion: 0.06
Nodes (30): main(), _dir(), image_path(), info(), _pdf_to_png(), _ratio_warning(), remove(), save_image() (+22 more)

### Community 48 - "Integrasi admin terbaru — desain dari admin(1).zip"
Cohesion: 0.18
Nodes (10): Akun dan jaringan, Data dan tindakan yang sudah terhubung, Desain yang dipertahankan, Endpoint tambahan pembaruan ini, Instalasi pembaruan, Integrasi admin terbaru — desain dari admin(1).zip, Merevisi materi yang sudah terbit, Penyimpanan upload gambar (+2 more)

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

### Community 54 - "pdf_bytes"
Cohesion: 0.22
Nodes (5): certificate_pdf(), certificate_template_preview(), approver_name(), pdf_bytes(), review_pdf()

### Community 64 - "TieredViews.tsx"
Cohesion: 0.11
Nodes (12): Credential, Credentials(), NEW_INSTRUCTOR, QueueItem, exportExcel(), SchoolSummary, STATUS_LABEL, STATUS_STYLE (+4 more)

### Community 66 - "administration.py"
Cohesion: 0.14
Nodes (13): approve_certificates(), certificate_template_delete(), certificate_template_settings(), certificate_template_upload(), create_material(), delete_material(), delete_module(), edit_material() (+5 more)

### Community 68 - "test_certificate_approval.py"
Cohesion: 0.36
Nodes (6): passed_post_test(), test_only_central_admin_can_decide(), test_pdf_uses_account_name_and_only_admin_issues_or_revokes(), test_pending_certificate_is_not_valid_yet(), test_queue_filters_and_bulk_approve(), test_rejection_needs_reason_and_repass_requeues()

### Community 74 - "admin/page.tsx"
Cohesion: 0.12
Nodes (4): INSTRUCTOR_TABS, AdminTab, RegistrationStatus, StaffRole

### Community 75 - "import_modules.py"
Cohesion: 0.10
Nodes (15): clean_text(), ensure_level(), ensure_quizzes(), import_all(), import_book(), import_topic(), imported(), lesson_intro() (+7 more)

### Community 76 - "layout.tsx"
Cohesion: 0.20
Nodes (5): body, display, metadata, RootLayout(), viewport

### Community 77 - "api.ts"
Cohesion: 0.09
Nodes (19): Level, Status, API_URL, ApiError, CertificateStatus, downloadCertificate(), downloadFile(), FIELD_ERRORS (+11 more)

### Community 78 - "v1/test_workflows.py"
Cohesion: 0.50
Nodes (6): create_module(), make_student(), publish(), test_auth_and_role_boundaries(), test_learning_quiz_badge_and_reports(), test_level_lock_and_chat_ownership()

### Community 80 - "quiz.py"
Cohesion: 0.08
Nodes (29): Login, Register, TokenOut, LessonCreate, LessonOut, ModuleCreate, ModuleDetail, ModuleOut (+21 more)

### Community 82 - "test_admin_tools.py"
Cohesion: 0.43
Nodes (4): _module(), test_delete_level_only_when_draft_and_unused(), test_material_with_student_progress_cannot_be_deleted(), test_workspace_lists_archived_questions_and_admins()

### Community 83 - "SoalView.tsx"
Cohesion: 0.14
Nodes (4): SoalViewProps, TOPIC_FILTER_OPTIONS, TYPE_FILTER_OPTIONS, QuizQuestion

### Community 85 - "SchoolsView"
Cohesion: 0.36
Nodes (8): save(), placeInstructor(), schoolIdsOf(), SchoolsView(), addSchool(), lock(), place(), release()

### Community 87 - "tests/test_workflows.py"
Cohesion: 0.50
Nodes (6): create_module(), make_student(), publish(), test_auth_and_role_boundaries(), test_learning_quiz_badge_and_reports(), test_level_lock_and_chat_ownership()

### Community 91 - "test_school_admin.py"
Cohesion: 0.11
Nodes (19): png(), test_template_upload_settings_preview_and_reset(), pass_post_test(), setup(), test_export_has_three_sheets_and_safe_cells(), test_summary_is_scoped_by_role(), make_instructor(), make_school() (+11 more)

### Community 93 - "mockData.ts"
Cohesion: 0.33
Nodes (5): INITIAL_MATERIALS, INITIAL_MEMBERS, INITIAL_QUESTIONS, INITIAL_REGISTRATIONS, AccountRegistration

### Community 95 - "module_levels.py"
Cohesion: 0.22
Nodes (4): img(), match(), order(), tf()

### Community 96 - "Akun siap pakai (database lokal `simula`)"
Cohesion: 0.50
Nodes (3): Akun siap pakai (database lokal `simula`), Lupa password akun demo?, Password

### Community 97 - "DashboardView.tsx"
Cohesion: 0.24
Nodes (5): DashboardView(), DashboardViewProps, downloadCsv(), TOPIC_COLUMNS, MemberProgress

### Community 101 - "decide_certificate"
Cohesion: 0.29
Nodes (3): decide_certificate(), decision(), school_update()

## Knowledge Gaps
- **3 isolated node(s):** `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 336 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **61 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `api()` connect `api` to `TieredViews.tsx`, `daftar/page.tsx`, `SoalEditView.tsx`, `Quiz Page`, `admin/page.tsx`, `materi/page.tsx`, `MateriView.tsx`, `api.ts`, `LoginScreen.tsx`, `SchoolsView`, `RightPanel.tsx`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **What connects `Docker Compose setup (db pgvector, migrate, api)`, `Backend .env configuration (JWT_SECRET, ADMIN_PASSWORD, GEMINI_API_KEY)`, `SIMULA - Sistem Pembelajaran PMR Mula` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `quiz_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._
- **Why does `errorMessage()` connect `api` to `TieredViews.tsx`, `daftar/page.tsx`, `SoalEditView.tsx`, `Quiz Page`, `admin/page.tsx`, `materi/page.tsx`, `MateriView.tsx`, `api.ts`, `LoginScreen.tsx`, `SchoolsView`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `user_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
- **Why does `assetUrl()` connect `materi/page.tsx` to `TieredViews.tsx`, `SoalEditView.tsx`, `Quiz Page`, `api.ts`, `api`?**
  _High betweenness centrality (0.005) - this node is a cross-community bridge._
- **Should `Quiz Page` be split into smaller, more focused modules?**
  _Cohesion score 0.06826241134751773 - nodes in this community are weakly interconnected._