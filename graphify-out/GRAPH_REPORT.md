# Graph Report - simula  (2026-11-29)

## Corpus Check
- 178 files · ~95,192 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1387 nodes · 3560 edges · 62 communities (52 shown, 10 thin omitted)
- Extraction: 99% EXTRACTED · 1% INFERRED · 0% AMBIGUOUS · INFERRED: 46 edges (avg confidence: 0.9)
- Token cost: 99,939 input · 0 output

## Community Hubs (Navigation)
- Learning Services Core
- DB Bootstrap & Import
- API Schemas & Assets
- KB Chunk & Embed
- Right Panel & Chat Nav
- Admin Content Setup
- Docker Compose
- Material Reader Page
- Quiz Page
- CI Workflow
- Frontend Package Config
- Admin Data Adapter
- Content Read Endpoints
- Content Edit Endpoints
- Admin Level & Accounts
- Admin API Router
- Root Layout & Theme
- Config & Auth Security
- Auth Endpoints
- Content Setup Forms
- API Router Wiring
- Backend Architecture Docs
- Admin Shared Widgets
- Auth Gate & API Client
- Admin Icons
- Python Requirements
- Module Lesson Page
- Student Icons & Sidebar
- TS Config
- RAG Retrieval Core
- Chat Playground Tests
- Chat Window
- RAG Prompt & Streaming
- Register & Login Pages
- Loading & Level Path
- Follow-up Suggestions
- Prisma Package
- Chat Client Constants
- Admin Layout & Chat Proxy
- Chat API & Rate Limit
- FastAPI App & Errors
- Query Resolution & Emergency
- Student Dashboard Page
- Chat Markdown Renderer
- API Workflow Tests
- Workflow Tests
- Question Editor
- Matching Question UI
- Admin Tools Tests
- Chat Window Props
- Numbered Section Retrieval
- Root Package
- BM25 Index
- Auth & Registration Docs
- Chatbot & Feature Flag Docs
- Admin View Props
- Locking & Rewards Docs
- Frontend Agent Docs
- PostCSS Config

## God Nodes (most connected - your core abstractions)
1. `errorMessage()` - 53 edges
2. `api()` - 52 edges
3. `require()` - 50 edges
4. `transactional()` - 49 edges
5. `record()` - 44 edges
6. `ServiceError` - 38 edges
7. `react` - 35 edges
8. `Base` - 34 edges
9. `RightPanel()` - 33 edges
10. `AdminPage()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `google-genai==2.28.0 (chatbot)` --semantically_similar_to--> `google-genai==2.28.0`  [INFERRED] [semantically similar]
  chatbot/requirements.txt → backend/requirements.txt
- `AI Chatbot RAG & Guardrail` --references--> `google-genai==2.28.0`  [INFERRED]
  README.md → backend/requirements.txt
- `google-genai==2.28.0 (chatbot)` --references--> `Knowledge Base Build Pipeline (extract_text, OCR scanned, chunk_and_embed)`  [INFERRED]
  chatbot/requirements.txt → README.md
- `seed_pgvector.py (document_chunks table)` --references--> `Chatbot pipeline requirements`  [INFERRED]
  README.md → chatbot/requirements.txt
- `Revisi materi terbit dengan penarikan publikasi (withdraw)` --conceptually_related_to--> `Alur modul DRAFT -> PENDING -> PUBLISHED/REJECTED`  [INFERRED]
  README-ADMIN-TERBARU.md → backend/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **RAG knowledge base pipeline** — readme_rag_chatbot, readme_chunk_and_embed_pipeline, readme_knowledge_base, readme_pgvector_seed, readme_guardrail_layers [EXTRACTED 1.00]
- **Siklus publikasi modul dan revisi materi** — backend_readme_module_review_workflow, readme_admin_terbaru_material_withdraw_publication, readme_admin_terbaru_admin_material_endpoints, backend_readme_transactional_decorator [INFERRED 0.85]
- **Integritas penilaian: bank soal, arsip, snapshot sesi, sertifikat** — backend_readme_question_bank, readme_admin_terbaru_question_archive, backend_readme_post_test_session, backend_readme_certificate [INFERRED 0.85]

## Communities (62 total, 10 thin omitted)

### Community 0 - "Learning Services Core"
Cohesion: 0.06
Nodes (98): UserBadge, Material, Progress, Lesson, Attempt, account_out(), accounts(), content() (+90 more)

### Community 1 - "DB Bootstrap & Import"
Cohesion: 0.06
Nodes (47): main(), Base, create_database(), clean_text(), ensure_level(), ensure_quizzes(), import_all(), import_topic() (+39 more)

### Community 2 - "API Schemas & Assets"
Cohesion: 0.06
Nodes (46): user_state(), _asset(), Register, TokenOut, BadgeCreate, BadgeOut, EarnedBadgeOut, ChatHistoryItem (+38 more)

### Community 3 - "KB Chunk & Embed"
Cohesion: 0.08
Nodes (27): build_chunks(), clean_heading(), embed_hash(), embedding_text(), heuristic_level(), is_front_matter(), is_garbage(), is_likely_heading() (+19 more)

### Community 4 - "Right Panel & Chat Nav"
Cohesion: 0.09
Nodes (33): ChatNavButton(), IndonesiaFlagIcon(), MoonIcon(), SunIcon(), LogoutDialog(), Props, PikoAvatar(), PIKO_CARD_COLUMN_MIN (+25 more)

### Community 5 - "Admin Content Setup"
Cohesion: 0.12
Nodes (28): PencilIcon(), PlusIcon(), TrashIcon(), errorRing, FieldError(), FieldErrors, fieldProps(), FormErrorSummary() (+20 more)

### Community 6 - "Docker Compose"
Cohesion: 0.05
Nodes (39): build, depends_on, env_file, environment, ports, volumes, condition, environment (+31 more)

### Community 7 - "Material Reader Page"
Cohesion: 0.10
Nodes (32): embed(), MaterialPage(), complete(), PageReader(), actStyle, artByKey, badge, Item (+24 more)

### Community 8 - "Quiz Page"
Cohesion: 0.10
Nodes (31): Answer, AnswerArea(), AreaProps, backendType, Check, Chip(), correctLabel(), ImageGrid() (+23 more)

### Community 9 - "CI Workflow"
Cohesion: 0.06
Nodes (36): defaults, env, runs-on, services, steps, env, image, options (+28 more)

### Community 10 - "Frontend Package Config"
Cohesion: 0.08
Nodes (32): eslintConfig, dependencies, next@16.3.8, react@19.2.8, react-dom@19.2.8, devDependencies, eslint@^9, eslint-config-next@16.3.8 (+24 more)

### Community 11 - "Admin Data Adapter"
Cohesion: 0.11
Nodes (28): avatar(), fullTopics, mapWorkspace(), Account, AdminTab, BankQuestion, ContentTree, Lesson (+20 more)

### Community 12 - "Content Read Endpoints"
Cohesion: 0.07
Nodes (30): live(), ready(), badges(), bank(), catalogue(), certificates(), detail(), download() (+22 more)

### Community 13 - "Content Edit Endpoints"
Cohesion: 0.14
Nodes (24): material_delete(), material_edit(), profile_edit(), question_archive(), question_update(), topic_edit(), BadgeView, BankQuestionOut (+16 more)

### Community 14 - "Admin Level & Accounts"
Cohesion: 0.13
Nodes (25): AdminAccounts(), submit(), toggle(), ArchivedQuestions(), EMPTY, Run, LevelView(), action() (+17 more)

### Community 15 - "Admin API Router"
Cohesion: 0.08
Nodes (17): content(), create_material(), decision(), delete_material(), delete_module(), edit_material(), materials(), members() (+9 more)

### Community 16 - "Root Layout & Theme"
Cohesion: 0.12
Nodes (23): body, display, metadata, RootLayout(), viewport, InlineScript(), applyTheme(), listeners (+15 more)

### Community 17 - "Config & Auth Security"
Cohesion: 0.14
Nodes (12): register(), settings(), Settings, token_for(), login(), register(), token_out(), username_from_email() (+4 more)

### Community 18 - "Auth Endpoints"
Cohesion: 0.09
Nodes (25): _guarded_login(), login(), refresh(), swagger_login(), badge_create(), check_answer(), completed(), material_create() (+17 more)

### Community 19 - "Content Setup Forms"
Cohesion: 0.12
Nodes (21): ContentSetup(), create(), review(), setForm(), validate(), MaterialEditor(), pageEdit(), save() (+13 more)

### Community 20 - "API Router Wiring"
Cohesion: 0.23
Nodes (6): lesson_delete(), lesson_update(), module_update(), current_user(), get_db(), roles()

### Community 21 - "Backend Architecture Docs"
Cohesion: 0.09
Nodes (20): SIMULA FastAPI backend v3 README, python -m app.bootstrap (admin awal), Sertifikat PDF privat kelulusan POST, CI .github/workflows/ci.yml, Pembukaan level per topik, Migration 20261004020000_frontend_alignment, Post-test berbasis sesi 60 menit dengan snapshot soal, Bank soal admin (maks 50 soal aktif) (+12 more)

### Community 22 - "Admin Shared Widgets"
Cohesion: 0.13
Nodes (19): ChevronDownIcon(), buildPageItems(), button, compareByDate(), DateSort, DropdownOption, FilterDropdown(), input (+11 more)

### Community 23 - "Auth Gate & API Client"
Cohesion: 0.13
Nodes (16): Workspace, AuthGate(), GateShell(), API_URL, ApiError, FIELD_ERRORS, fieldMessage(), GENERIC_MESSAGE (+8 more)

### Community 24 - "Admin Icons"
Cohesion: 0.13
Nodes (10): CheckIcon(), MaterialTypeBadgeIcon(), SearchIcon(), DashboardView(), DashboardViewProps, downloadCsv(), PendaftaranView(), PendaftaranViewProps (+2 more)

### Community 25 - "Python Requirements"
Cohesion: 0.11
Nodes (21): Backend dev requirements, pytest==8.3.5, Backend Python requirements, fastapi==0.115.12, google-genai==2.28.0, pgvector==0.5.0, Pillow>=11.0,<14, rank-bm25==0.2.2 (+13 more)

### Community 26 - "Module Lesson Page"
Cohesion: 0.18
Nodes (19): kindStyle, ModulePage(), complete(), Quiz, QuizCard(), Step(), ProfilPage(), download() (+11 more)

### Community 27 - "Student Icons & Sidebar"
Cohesion: 0.12
Nodes (11): BooksIcon(), CrossProps, DashboardNavIcon(), MateriNavIcon(), PendaftaranNavIcon(), ProfileIcon(), SimulaLogo(), SoalNavIcon() (+3 more)

### Community 28 - "TS Config"
Cohesion: 0.10
Nodes (19): compilerOptions, allowImportingTsExtensions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib (+11 more)

### Community 29 - "RAG Retrieval Core"
Cohesion: 0.19
Nodes (15): cosine_sim(), _create_gemini_client(), _detect_target_tier(), fast_dot(), get_bm25_index(), get_corpus_vocab(), get_gemini_client(), get_gemini_model() (+7 more)

### Community 30 - "Chat Playground Tests"
Cohesion: 0.11
Nodes (9): _compute_local_rerank_bonus(), client(), test_disasters_are_emergencies_only_when_happening_now(), test_followup_query_is_expanded_from_history(), test_forwarded_ip_is_trusted_only_from_local_proxy(), test_greeting_streams_without_calling_gemini(), test_lesson_plans_are_demoted_below_learning_material(), test_not_found_reply_drops_sources() (+1 more)

### Community 31 - "Chat Window"
Cohesion: 0.16
Nodes (13): ChatWindow(), ask(), defaultSuggestions, ExpandIcon(), newId(), OFFLINE_MODES, RestoreIcon(), SavedChat (+5 more)

### Community 32 - "RAG Prompt & Streaming"
Cohesion: 0.18
Nodes (11): _build_grounded_prompt(), check_fast_intent(), _format_sse(), get_query_embedding(), _is_lesson_plan(), _is_not_found_reply(), _is_quiz(), load_knowledge_base() (+3 more)

### Community 33 - "Register & Login Pages"
Cohesion: 0.23
Nodes (13): Cloud(), EyeIcon(), HeroPanel(), RegisterPage(), submit(), Sparkle(), Cloud(), EyeIcon() (+5 more)

### Community 34 - "Loading & Level Path"
Cohesion: 0.21
Nodes (12): Loading(), Level, Status, CardSkeleton(), LevelPathSkeleton(), LoadingBlock(), LoadingScreen(), pathOffsets (+4 more)

### Community 35 - "Follow-up Suggestions"
Cohesion: 0.20
Nodes (7): _defines(), generate_followup_suggestions(), _section_to_question(), _sentence_case(), test_awkward_titles_are_skipped(), test_suggestions_never_use_the_old_generic_template(), test_titles_become_natural_questions()

### Community 36 - "Prisma Package"
Cohesion: 0.16
Nodes (13): dependencies, @prisma/client@6.19.0, devDependencies, prisma@6.19.0, name, private, scripts, db:deploy (+5 more)

### Community 37 - "Chat Client Constants"
Cohesion: 0.21
Nodes (11): ERROR_MODES, HISTORY_TEXT_LIMIT, HISTORY_WINDOW, MAX_INPUT_CHARS, NON_CONTEXT_MODES, ChatMeta, HistoryItem, Conversation (+3 more)

### Community 38 - "Admin Layout & Chat Proxy"
Cohesion: 0.17
Nodes (5): nunito, errorReply(), POST(), nextConfig, next

### Community 39 - "Chat API & Rate Limit"
Cohesion: 0.23
Nodes (8): chat_history(), chat_message(), chat_session(), _client_key(), _history_dicts(), playground_rate_limit(), test_chat(), test_chat_stream()

### Community 40 - "FastAPI App & Errors"
Cohesion: 0.24
Nodes (4): integrity_error(), lifespan(), service_error(), unexpected()

### Community 41 - "Query Resolution & Emergency"
Cohesion: 0.29
Nodes (6): detect_emergency(), _extract_numbered_point_from_bot(), resolve_conversational_query(), test_follow_up_uses_only_the_latest_topic(), test_question_that_points_back_gets_the_previous_topic(), test_question_with_its_own_topic_is_left_alone()

### Community 42 - "Student Dashboard Page"
Cohesion: 0.31
Nodes (8): Cloud(), clouds, Page(), sparkles, LevelPath(), banner, btnOutline, column

### Community 43 - "Chat Markdown Renderer"
Cohesion: 0.38
Nodes (9): cleanMath(), isTableRow(), Markdown(), MATH_SYMBOLS, normalizeMath(), renderInline(), splitRow(), startsBlock() (+1 more)

### Community 44 - "API Workflow Tests"
Cohesion: 0.50
Nodes (6): create_module(), make_student(), publish(), test_auth_and_role_boundaries(), test_learning_quiz_badge_and_reports(), test_level_lock_and_chat_ownership()

### Community 45 - "Workflow Tests"
Cohesion: 0.50
Nodes (6): create_module(), make_student(), publish(), test_auth_and_role_boundaries(), test_learning_quiz_badge_and_reports(), test_level_lock_and_chat_ownership()

### Community 46 - "Question Editor"
Cohesion: 0.32
Nodes (5): SoalEditView(), handleOptionImageAttach(), handleSubmit(), uploadImage(), validate()

### Community 47 - "Matching Question UI"
Cohesion: 0.39
Nodes (7): MatchOptions(), leftState(), owner(), pickRight(), rightState(), verdict(), PairBadge()

### Community 50 - "Admin Tools Tests"
Cohesion: 0.47
Nodes (3): _module(), test_delete_level_only_when_draft_and_unused(), test_workspace_lists_archived_questions_and_admins()

### Community 53 - "Root Package"
Cohesion: 0.67
Nodes (3): dependencies, tailwindcss@^4.3.3, tailwindcss

### Community 55 - "Auth & Registration Docs"
Cohesion: 0.67
Nodes (3): Auth Argon2 + JWT 30 menit dan /auth/refresh, frontend/lib/api.ts (klien API), REGISTRATION_APPROVAL_REQUIRED dan status PENDING

### Community 56 - "Chatbot & Feature Flag Docs"
Cohesion: 0.67
Nodes (3): Chatbot Dokter Piko RAG (rag_service.py), search_materials full-text (to_tsvector/ts_rank), /ui/config feature flags

## Knowledge Gaps
- **24 isolated node(s):** `pytest==8.3.5`, `fastapi==0.115.12`, `pgvector==0.5.0`, `rank-bm25==0.2.2`, `reportlab==4.4.3` (+19 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 369 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `Admin Content Setup` to `Register & Login Pages`, `Right Panel & Chat Nav`, `Admin Layout & Chat Proxy`, `Material Reader Page`, `Quiz Page`, `Frontend Package Config`, `Chat Markdown Renderer`, `Admin Level & Accounts`, `Root Layout & Theme`, `Content Setup Forms`, `Admin Shared Widgets`, `Auth Gate & API Client`, `Admin Icons`, `Module Lesson Page`, `Chat Window`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **What connects `pytest==8.3.5`, `fastapi==0.115.12`, `pgvector==0.5.0` to the rest of the system?**
  _24 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Learning Services Core` be split into smaller, more focused modules?**
  _Cohesion score 0.06480558325024925 - nodes in this community are weakly interconnected._
- **Why does `errorMessage()` connect `Content Setup Forms` to `Register & Login Pages`, `Admin Content Setup`, `Material Reader Page`, `Quiz Page`, `Question Editor`, `Admin Level & Accounts`, `Admin Shared Widgets`, `Auth Gate & API Client`, `Admin Icons`, `Module Lesson Page`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `DB Bootstrap & Import` be split into smaller, more focused modules?**
  _Cohesion score 0.056175047338523035 - nodes in this community are weakly interconnected._
- **Why does `settings()` connect `Config & Auth Security` to `DB Bootstrap & Import`, `Chat API & Rate Limit`, `FastAPI App & Errors`, `Content Read Endpoints`, `Content Edit Endpoints`, `API Router Wiring`, `RAG Retrieval Core`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `API Schemas & Assets` be split into smaller, more focused modules?**
  _Cohesion score 0.05741626794258373 - nodes in this community are weakly interconnected._