# RQ3 heading inspection (20 random specs per tool)

Each entry: tool, repo, path, headings (up to 12), and markers where the SpecMine flag and the keyword check disagree.


## speckit

- **MuhammadHassaanArain/Evolution-of-Todo** (2026-01, 34 headings)  
  headings: # Feature Specification: UI & UX Polish · ## Status · ## Purpose · ## Scope · # 5.1 Design Principles · ## 5.1.1 Visual Style · ## 5.1.2 Consistency Rules · # 5.2 Layout Specification · ## 5.2.1 Application Layout · ## 5.2.2 Content Structure · # 5.3 Component Specification · ## 5.3.1 Core Components  
  disagreements: none
- **sainikanchan/jobsdevelop** (2026-06, 14 headings)  
  headings: # Spec: 553 — Source Company Plugin: Apptronik · ## 1. Problem Statement · ## 2. Goals · ## 3. Non-Goals · ## 4. User / Caller Stories · ## 5. Functional Requirements · ## 6. Non-Functional Requirements · ## 7. Contracts · ### 7.1 API / Interface · ### 7.2 Errors · ## 8. Test Plan · ## 9. Open Questions  
  disagreements: user_story (flag=1, keyword=0)
- **cqian89/bioimage-mcp** (2025-12, 11 headings)  
  headings: # Spec 010: Standardized Image Artifacts with bioio · ## Status · ## Summary · ## Key Design Decisions (REVISED) · ## Research Findings: bioio Advantages · ## Core Requirements · ## Compatibility Matrix (UPDATED) · ## User Stories (REVISED) · ## Edge Cases · ## Success Criteria (REVISED) · ## Out of Scope  
  disagreements: overview (flag=0, keyword=1), user_scenarios (flag=1, keyword=0)
- **stagecraft-ing/open-agentic-platform** (2026-05, 7 headings)  
  headings: # 149 — SAML auth driver · ## §1 Motivation · ## §2 Contract · ## §3 Required environment · ## §4 Why `shape: driver` · ## §5 Acceptance criteria · ## §6 Out of scope  
  disagreements: none
- **izkizk8/spot** (2026-05, 20 headings)  
  headings: # Feature Specification: Live Activities + Dynamic Island Showcase · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Start a Live Activity and see it on Lock Screen + Dynamic Island (Priority: P1) · ### User Story 2 - Update the activity's state and watch it change live (Priority: P2) · ### User Story 3 - End the activity cleanly (Priority: P3) · ### User Story 4 - Graceful gating on non-iOS and on iOS < 16.1 (Priority: P4) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · #### Module registration & gating · #### In-app demo surface · #### Live Activity behaviour (iOS 16.1+ only)  
  disagreements: none
- **popicka70/MrWhoOidc** (2025-12, 13 headings)  
  headings: # Feature Specification: Identity Provider Configuration Form · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Add OIDC provider using guided form (Priority: P1) · ### User Story 2 - Edit provider without breaking existing configurations (Priority: P2) · ### User Story 3 - Use advanced configuration only when needed (Priority: P3) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities *(include if feature involves data)* · ## Success Criteria *(mandatory)* · ### Measurable Outcomes · ## Assumptions  
  disagreements: none
- **guancyxx/cdut_stu_agents** (2026-05, 16 headings)  
  headings: # Spec: OJ Contest Mode MVP · ## Objective · ## Assumptions · ## Commands (Docker-only) · ## Project Structure · ## API Design (MVP) · ## Data Model (new tables, schema ai_agent) · ## Contest State Rules · ## Ranking Rules (MVP) · ## Security & Boundaries · ## Testing Strategy · ## Success Criteria  
  disagreements: none
- **gcoonrod/dcv-web** (2026-03, 16 headings)  
  headings: # Feature Specification: DCV Web Install Script · ## Overview · ## Clarifications · ### Session 2026-03-17 · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Happy-Path Installation on Supported Platform (Priority: P1) · ### User Story 2 - Checksum and Signature Verification (Priority: P2) · ### User Story 3 - Early Failure on Unsupported or Misconfigured Environments (Priority: P3) · ### User Story 4 - Re-Installation / Upgrade on Existing Installation (Priority: P4) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements  
  disagreements: none
- **chaitanyame/telugu_news** (2025-12, 107 headings)  
  headings: # ETV Telugu News Aggregator - Fully Automated Specification · ## Overview · ## User Stories · ### End User Stories · ### Developer/Maintainer Stories · ## Requirements · ### Functional Requirements · #### Backend Automation (GitHub Actions) · #### Frontend UI (GitHub Pages) · ### Non-Functional Requirements · #### Performance · #### Security  
  disagreements: user_scenarios (flag=1, keyword=0), success_criteria (flag=0, keyword=1)
- **Nektototam/khomeLib** (2026-04, 17 headings)  
  headings: # Feature Specification: Поиск по метаданным и полнотекстовый поиск в личной библиотеке · ## Scope Boundaries · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Найти книгу в глобальном каталоге по метаданным (Priority: P1) · ### User Story 1a - Находить FB2-книги по расширенным библиографическим metadata (Priority: P1) · ### User Story 2 - Перенести найденную книгу в личную библиотеку через открытие или добавление (Priority: P2) · ### User Story 3 - Искать по полному тексту только внутри своей личной библиотеки (Priority: P3) · ### User Story 4 - Понимать границу между каталоговым и личным поиском (Priority: P4) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### FB2 Metadata Coverage Matrix  
  disagreements: none
- **Mutahir-15/spec-driven-online-hackathon-II** (2026-01, 14 headings)  
  headings: # Feature Specification: CLI Todo MVP · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Add Task (Priority: P1) · ### User Story 2 - View Tasks (Priority: P1) · ### User Story 3 - Toggle Completion (Priority: P2) · ### User Story 4 - Update Task (Priority: P2) · ### User Story 5 - Delete Task (Priority: P3) · ### User Story 6 - Menu Navigation (Priority: P1) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities  
  disagreements: none
- **claude-code-expert/markdown-editor** (2026-06, 15 headings)  
  headings: # Feature Specification: 단일 화면 마크다운 에디터 (M1) · ## Clarifications · ### Session 2026-06-26 · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - 실시간 프리뷰로 마크다운 작성 (Priority: P1) · ### User Story 2 - 툴바로 문법 암기 없이 서식 적용 (Priority: P1) · ### User Story 3 - 로컬 저장으로 작업 보존 (Priority: P1) · ### User Story 4 - 작성 분량 확인 (Priority: P3) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities  
  disagreements: none
- **cody1991/minecraft** (2025-12, 13 headings)  
  headings: # Feature Specification: 随机地形生成与冲刺移动 · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - 每次进入游戏体验不同的地图 (Priority: P1) · ### User Story 2 - 探索多样化的自然地形 (Priority: P1) · ### User Story 3 - 地形区域具有规模感 (Priority: P2) · ### User Story 4 - 按住 Shift 键快速跑动 (Priority: P2) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities · ## Success Criteria *(mandatory)* · ### Measurable Outcomes  
  disagreements: none
- **SpreadWorks/senti** (2026-04, 18 headings)  
  headings: # Feature Specification: 219-auto-promote-next-step · ## Goal · ## Background · ## Scope · ## Out of Scope · ## Constraints · ## Design Principles · ## Overview · ### Modules · ### Data Flow · ### Decisions · ## Clarifications (Q&A)  
  disagreements: none
- **dlsanchez-hiberuscom/vsc-powersyntax** (2026-04, 4 headings)  
  headings: # Spec 049 — Code actions: replace obsolete (B036) · ## Motivación · ## Alcance · ## Criterios  
  disagreements: none
- **richelgomez99/OrbitAI** (2025-11, 29 headings)  
  headings: # Feature Specification: Add error boundaries and graceful error handling across the application. The application must never · ## Constitutional Alignment · ## Execution Flow (main) · ## Specification Guidelines (v0.0.52) · ### Purpose and Scope · ### Quality Standards · ### Section Requirements · ## User Scenarios & Testing *(mandatory)* · ### Primary User Story · ### Acceptance Scenarios · ### Edge Cases and Error Conditions · ## Requirements *(mandatory)*  
  disagreements: acceptance_criteria (flag=0, keyword=1)
- **sainikanchan/jobsdevelop** (2026-06, 14 headings)  
  headings: # Spec: 102 — Source Company Plugin: SoFi · ## 1. Problem Statement · ## 2. Goals · ## 3. Non-Goals · ## 4. User / Caller Stories · ## 5. Functional Requirements · ## 6. Non-Functional Requirements · ## 7. Contracts · ### 7.1 API / Interface · ### 7.2 Errors · ## 8. Test Plan · ## 9. Open Questions  
  disagreements: user_story (flag=1, keyword=0)
- **SpreadWorks/senti** (2026-04, 13 headings)  
  headings: # Feature Specification: 199-draft-task-production-wiring · ## Goal · ## Scope · ## Impact on Existing Features · ## Out of Scope · ## Clarifications (Q&A) · ## Alternatives Considered · ## Why This Approach · ## User Confirmation · ## Requirements · ## Acceptance Criteria · ## Test Strategy  
  disagreements: none
- **Adsy42/orderly-industry** (2025-12, 16 headings)  
  headings: # Feature Specification: Isaacus IQL Legal Document Analysis · ## User Scenarios & Testing _(mandatory)_ · ### User Story 1 - Analyze Legal Document with IQL Query (Priority: P1) · ### User Story 2 - Use Pre-built IQL Templates (Priority: P1) · ### User Story 3 - Build Complex IQL Queries with Operators (Priority: P2) · ### User Story 4 - View and Export Analysis Results (Priority: P2) · ### User Story 5 - Save and Reuse IQL Queries (Priority: P3) · ### Edge Cases · ## Requirements _(mandatory)_ · ### Functional Requirements · ### Key Entities · ## Success Criteria _(mandatory)_  
  disagreements: mandatory_marker (flag=0, keyword=1)
- **osapdinjayvee/pos-app-ph** (2025-12, 7 headings)  
  headings: # UI/UX Specification: BIR Compliance · ## Overview · ## Screen Layouts · ### Receipt Display · ### X/Z Reading Screen · ### Audit Trail Viewer · ## User Experience Requirements  
  disagreements: none

## openspec

- **daguanren21/AI-CODING** (2025-11, 13 headings)  
  headings: ### Requirement: Todo Overview Width Matches BaseInfo Container · #### Scenario: Width And Height Alignment · #### Scenario: Narrow Viewport · ### Requirement: Copywriting And Card Styling · #### Scenario: Card Hover Elevation · ### Requirement: Due Soon Panel Mirrors Figma Interaction · #### Scenario: Item Layout · #### Scenario: View All CTA · ### Requirement: Swiper Carousel With Autoplay · #### Scenario: Autoplay And Pause · #### Scenario: Indicator Control · ### Requirement: View Data Consistency  
  disagreements: none
- **sisques-labs/gardenia-api** (2026-06, 33 headings)  
  headings: # Harvests — Tenant-scoped harvest log · ## Requirements · ### Requirement: HarvestAggregate Fields and Validation · #### Scenario: Valid harvest aggregate · #### Scenario: Empty cropType rejected · #### Scenario: Zero or negative quantity rejected · ### Requirement: HarvestUnitEnum · #### Scenario: Valid unit accepted · #### Scenario: Invalid unit rejected · ### Requirement: CreateHarvest Command · #### Scenario: Happy path · #### Scenario: Invalid cropType rejected  
  disagreements: none
- **com-ga-xoi-mo/ticketbox-system** (2026-06, 17 headings)  
  headings: ## ADDED Requirements · ### Requirement: EventType enum classification · #### Scenario: New EventType enum is created in Prisma · #### Scenario: Concert model gains eventType field · #### Scenario: Existing concerts receive default eventType · ### Requirement: Featured metadata fields on Concert · #### Scenario: isFeatured defaults to false · #### Scenario: bannerAssetId references Asset table · #### Scenario: displayOrder defaults to zero · #### Scenario: Featured index supports efficient queries · ### Requirement: SEO metadata fields on Concert · #### Scenario: SEO fields are nullable strings  
  disagreements: none
- **AlekseiSeleznev/intent-driven-codex** (2026-06, 15 headings)  
  headings: # adr-lifecycle Specification · ## Purpose · ## Requirements · ### Requirement: Every change has ADR review · #### Scenario: No durable ADR is needed · #### Scenario: Durable ADR is needed · ### Requirement: Durable ADR history is append-only · #### Scenario: Decision supersedes previous ADR · #### Scenario: Current decisions are derived from supersession graph · ### Requirement: ADR review links change artifacts to durable decisions · #### Scenario: Tasks read ADR review and durable ADRs · #### Scenario: ADR records grill-driven decisions  
  disagreements: none
- **anlidy/terra-chat** (2026-04, 11 headings)  
  headings: ## ADDED Requirements · ### Requirement: Document status retrieval · #### Scenario: Get status for chat with documents · #### Scenario: Get status for chat without documents · #### Scenario: Document details include metadata · ### Requirement: Document status types · #### Scenario: Ready documents are available for retrieval · #### Scenario: Processing documents are not searchable · #### Scenario: Failed documents are reported · ### Requirement: Status counts · #### Scenario: Count ready documents  
  disagreements: none
- **hexmasternl/the-prey** (2026-06, 14 headings)  
  headings: # users-internal-resolve-endpoint Specification · ## Purpose · ## Requirements · ### Requirement: Internal user resolution endpoint · #### Scenario: Endpoint resolves an existing user by subject ID · #### Scenario: Endpoint returns 404 when the user does not exist · #### Scenario: Endpoint is not reachable via YARP · ### Requirement: Dapr API token protection · #### Scenario: Request with correct Dapr API token is accepted · #### Scenario: Request without Dapr API token is rejected · #### Scenario: Request with wrong Dapr API token is rejected · ### Requirement: Internal endpoint is instrumented with OpenTelemetry  
  disagreements: none
- **CuongTran69/Paletto** (2026-03, 5 headings)  
  headings: ## ADDED Requirements · ### Requirement: Pixel data caching uses thread-safe API · #### Scenario: Pixel data is built off main thread without crash · #### Scenario: Pixel data dimensions match CGImage pixels · #### Scenario: Magnifier color picking works after caching  
  disagreements: none
- **igamenovoer/houmao** (2026-05, 37 headings)  
  headings: # loop-mail-communication-defaults Specification · ## Purpose · ## Requirements · ### Requirement: Loop skill defaults cross-agent communication to Houmao mail · #### Scenario: Clarification avoids generic mail transport question · #### Scenario: Explicit non-mail intent remains supported · ### Requirement: Loop-generated material owns communication semantics · #### Scenario: Mail-driven execplan contains communication contracts · #### Scenario: Mail effects are represented as generated loop contracts · ### Requirement: Houmao platform skills own mail mechanics · #### Scenario: Generated agent preparation binds mail support · #### Scenario: Runtime mail action delegates to platform skill  
  disagreements: none
- **thonatos/project-v** (2026-04, 9 headings)  
  headings: ## ADDED Requirements · ### Requirement: Markdown 文件处理 · #### Scenario: 解析 Markdown 文件 · #### Scenario: 支持 GFM 语法 · #### Scenario: 解析 YAML Frontmatter · #### Scenario: 生成 HTML 输出 · ### Requirement: 代码块高亮 · #### Scenario: 代码块高亮渲染 · #### Scenario: 未指定语言的代码块  
  disagreements: none
- **Abedulftah/IssueFlow** (2026-05, 19 headings)  
  headings: ## ADDED Requirements · ### Requirement: Create project · #### Scenario: Successful creation · #### Scenario: Owner does not exist · #### Scenario: Missing name field · #### Scenario: Unauthenticated request · ### Requirement: Get all projects · #### Scenario: Projects exist · #### Scenario: No projects · ### Requirement: Get project by ID · #### Scenario: Existing project · #### Scenario: Non-existing project  
  disagreements: none
- **legout/duckalog** (2025-11, 40 headings)  
  headings: # Add custom filesystem support to remote config loading · ## ADDED Requirements · ### Requirement: Add filesystem parameter to load_config_from_uri · #### Scenario: Direct credential injection · # Create filesystem with direct credentials · # Load config using custom filesystem · #### Scenario: GitHub token authentication · # GitHub filesystem with token · # Load config from GitHub · #### Scenario: Azure connection string · # Azure with connection string · ### Requirement: Add filesystem parameter to fetch_remote_content  
  disagreements: none
- **kackyt/mahjong-ai-server** (2026-04, 7 headings)  
  headings: ## ADDED Requirements · ### Requirement: CLI-based 4-Player Simulation · #### Scenario: Running a 4-player session · ### Requirement: Reproducible Simulation · #### Scenario: Loading a specific wall · ### Requirement: Action Logging · #### Scenario: Log generation  
  disagreements: none
- **harry18456/codebus** (2026-05, 6 headings)  
  headings: ## MODIFIED Requirements · ### Requirement: Quiz Skill Bundle Content · #### Scenario: Quiz bundle declares wiki-only read scope · #### Scenario: Quiz bundle defines plan and generate modes · #### Scenario: Generate mode defines a bounded self-validate/self-repair loop · #### Scenario: Quiz bundle does not duplicate validator rules  
  disagreements: none
- **fedormatantsev/pu-erh** (2026-05, 23 headings)  
  headings: ## ADDED Requirements · ### Requirement: Block View router · #### Scenario: Display selects a registered renderer · #### Scenario: Unset display selects the default renderer · #### Scenario: Unrecognized display value surfaced then defaulted · ### Requirement: Inline View router · #### Scenario: Inline default renderer · ### Requirement: Default Block View · #### Scenario: Default view shows children as a tree · #### Scenario: Expand and collapse a node · #### Scenario: Activating a node selects it · ### Requirement: Default Inline view and title property  
  disagreements: none
- **drginm/aiengineer2026** (2026-04, 11 headings)  
  headings: ## Purpose · ## Requirements · ### Requirement: FastAPI service skeleton exposes required endpoints · #### Scenario: Health endpoint responds successfully · #### Scenario: Estimation endpoint accepts transcription input · #### Scenario: Streaming estimation endpoint is documented · ### Requirement: Sync and streaming endpoints coexist without breaking changes · #### Scenario: Existing sync clients remain compatible · #### Scenario: Cached response skips provider call · ### Requirement: API surface is discoverable for exercise usage · #### Scenario: Interactive docs are available  
  disagreements: none
- **pabloimrik17/monolab** (2026-04, 17 headings)  
  headings: # ci-github-actions-pinning Specification · ## Purpose · ## Requirements · ### Requirement: All GitHub Actions SHALL be pinned to commit SHA · #### Scenario: Pinned third-party action passes review · #### Scenario: Pinned official GitHub action passes review · #### Scenario: Mutable tag on any action is rejected · ### Requirement: Renovate SHALL maintain pinned action SHAs automatically · #### Scenario: Pin preset enabled via config:best-practices · #### Scenario: Pin preset enabled explicitly · #### Scenario: Renovate updates a pinned SHA · ### Requirement: Renovate SHALL stagger PR creation across update types  
  disagreements: none
- **realms-cards/contested-realms** (2025-10, 5 headings)  
  headings: ## ADDED Requirements · ### Requirement: Real-time Match Join CTA · #### Scenario: Round starts and players are paired · #### Scenario: Missed socket event fallback · #### Scenario: Auto-join enabled  
  disagreements: none
- **jankneumann/agentic-coding-tools** (2026-03, 7 headings)  
  headings: # setup-coordinator Specification · ## Purpose · ## Requirements · ### Requirement: Profile-Aware Setup · #### Scenario: Local profile setup · #### Scenario: Railway profile setup · #### Scenario: Secrets file missing  
  disagreements: none
- **2451965602/Werewolf-server** (2026-06, 9 headings)  
  headings: ## ADDED Requirements · ### Requirement: JSON game state persistence · #### Scenario: Save after game start · #### Scenario: Save after phase advance · ### Requirement: Game state loading · #### Scenario: Load existing state · #### Scenario: Invalid state file · ### Requirement: Atomic state writes · #### Scenario: Failed write preserves previous state  
  disagreements: none
- **zhukunpenglinyutong/desktop-cc-gui** (2026-04, 4 headings)  
  headings: ## ADDED Requirements · ### Requirement: Host Contract Diagnostics MUST Recognize Codex CLI Signed Parent Evidence · #### Scenario: codex cli native parent satisfies helper parent team evidence · #### Scenario: missing cli parent evidence remains conservative  
  disagreements: none

## claude_code

- **taylorparsons/cortege-hackathon** (2026-03, 6 headings)  
  headings: # Feature Spec: <FEATURE_ID> · ## Summary · ## User Stories & Acceptance · ### US1: <title> (Priority: P1) · ## Requirements · ## Edge cases  
  disagreements: overview (flag=0, keyword=1), acceptance_criteria (flag=0, keyword=1), user_scenarios (flag=1, keyword=0)
- **haro7488/HaroFramework** (2025-10, 104 headings)  
  headings: # HaroFramework Specification · ## 1. Project Vision · ### 1.1 Overview · ### 1.2 Goals · ### 1.3 Target Use Cases · ## 2. Architecture · ### 2.1 2-Scope System · #### Framework Scope (Independent) · #### Game Scope (Framework-Dependent) · #### Dependency Rules · ### 2.2 Folder Structure · ## 3. Documentation System  
  disagreements: none
- **hbvg234/jnmt.vn** (2026-05, 12 headings)  
  headings: ## When to use `/spec` vs `/orchestrate` · ## Phase 1 — Planning · ## Plan ready: [slug] · ### Open questions · ## Phase 2 — Execution · ## Phase 3 — Verification · ## Phase 4 — Synthesis · ## /spec complete: [slug] · ### Artifacts · ### Verifier's findings · ### Next step · ## Coordinator Constraints  
  disagreements: none
- **Catafal/forest-pulse** (2026-04, 6 headings)  
  headings: # Feature Spec: Self-Training Loop for Label Refinement · ## What · ## Why · ## Constraints · ## Done Criteria · ## Out of Scope  
  disagreements: none
- **Lev-it/lev-skills** (2026-06, 6 headings)  
  headings: # Template: champion · ## When to apply · ## Layout decisions agent makes · ### Crown placement rules · ## Slot assignment · ## Plan.json shape  
  disagreements: none
- **rubensrpj/mustard** (2026-06, 5 headings)  
  headings: # wave-4-matching · ## Resumo · ## Rede · ## Tarefas · ## Arquivos  
  disagreements: none
- **vivian571/wechat-publisher** (2026-05, 0 headings)  
  headings: (none)  
  disagreements: none
- **LinkDropper/life-spoiler** (2025-12, 55 headings)  
  headings: ## 핵심 원칙 · ## 관련 명령어 · ## 실행 방법 · ## 실행 프로세스 · ### Phase 0: 명세서 로드 · # 인자가 없으면 목록 출력 후 종료 · # 인자가 있으면 명세서 읽기 · ### Phase 1: 명세서 분석 및 이해 · #### 1.1 전체 구조 파악 · #### 1.2 CONTEXT.md 참조 · # 예: libs/fetch 활용 시 · #### 1.3 기존 코드 패턴 분석  
  disagreements: none
- **Shayman-M-86/FlowForm** (2026-06, 8 headings)  
  headings: # Pass 01: Crypto Helpers · ## Goal · ## Files to create · ## In scope · ## Decisions locked by source docs · ## Out of scope · ## Done when · ## Dependencies  
  disagreements: none
- **Shayman-M-86/FlowForm** (2026-06, 12 headings)  
  headings: # Pass 05: Session-Start Contract and Reconciliation · ## Goal · ## Files to inspect first · ## In scope · ### Response envelope orphan handling · ### Cross-database failure docs · ### Session-start response contract · ### Rollback versus abandoned-session wording · ## Decisions locked by source docs · ## Out of scope · ## Done when · ## Dependencies  
  disagreements: none
- **CleanExpo/Synthex** (2026-06, 7 headings)  
  headings: # Spec — brand-campaign-generator (SYN-1049 foundation uplift) · ## Finish line · ## Inputs read at invocation · ## Acceptance criteria · ## Referenced lib paths (verified to exist) · ## Verification · ## Out of scope  
  disagreements: none
- **smpb05/retail-chat-sales-representative** (2026-04, 6 headings)  
  headings: ## High level behavior · ## Step 1. Check the current branch · ## Step 2. Parse the arguments · ## Step 3. Switch to a new Git branch · ## Step 4. Draft the spec content · ## Step 5. Final output to the user  
  disagreements: none
- **Shadowscr-7/flowmind** (2026-05, 10 headings)  
  headings: # Spec minima (inline orquestador): Fix encoding + logica inconsistente en whatsapp-webhook · ## Pedido literal · ## Sintoma reportado · ### Bug 1 · ### Bug 2 · ## Root cause analisis · ### Bug 1 — Fix · ### Bug 2 — Fix · ## Acceptance criteria · ## Areas afectadas  
  disagreements: none
- **venkatkonjeti/olly** (2026-05, 6 headings)  
  headings: ## High level behavior · ## Step 1. Check the current branch · ## Step 2. Parse the arguments · ## Step 3. Switch to a new Git branch · ## Step 4. Draft the spec content · ## Step 5. Final output to the user  
  disagreements: none
- **stellio-hub/stellio-context-broker** (2026-05, 1 headings)  
  headings: ## Steps  
  disagreements: none
- **ntanner-ctrl/claude-sail** (2026-03, 23 headings)  
  headings: # Specification: wizard-standardization · ## Goal · ## Wizard Paradigm Checklist · ## Audit Results · ### `/clarify` · ### `/review` · ### `/test` · ### `/prism` · ## Work Units · ### WU-1: Fix pre-mortem skippability in blueprint.md · ### WU-2: Add Cognitive Traps to prism.md · ### WU-3: Upgrade /clarify to wizard standard  
  disagreements: none
- **rubaodev/mustard** (2026-06, 5 headings)  
  headings: # wave-2-impl · ## Resumo · ## Rede · ## Tarefas · ## Arquivos  
  disagreements: none
- **peterstorm/fugue** (2026-06, 26 headings)  
  headings: # Feature: Keycloak/Entra Capability-Broker Wiring · ## Summary · ## User Scenarios · ### US1: [P1] Foundations available for every secured path (Phase 0) · ### US2: [P1] Agent-initiated run reaches a scoped downstream capability (Phase 1) · ### US3: [P1] User-initiated run is authenticated and authorized per team (Phase 2) · ### US4: [P2] User-initiated run reaches downstream as the user (Phase 3) · ### US5: [P2] HITL approvals are authorized per team (Phase 4) · ### US6: [P2] Live verification against a real tenant (Phase 5) · ## Functional Requirements · ### Foundations (Phase 0) · ### Agent path (Phase 1)  
  disagreements: overview (flag=0, keyword=1)
- **JacobKlein26/claude-setup** (2026-04, 23 headings)  
  headings: ## Model rationale · ## Your job · ## First thing you always do · ## What SPEC.md covers · ### For each feature in the plan: · ## SPEC.md structure · # [Project Name] — Technical Specification · ## Overview · ## Shared definitions · ## Feature: [Name] · ### User flows · ### API contracts  
  disagreements: none
- **jsh0116/reviewlinks-promotion** (2026-02, 14 headings)  
  headings: # [SPEC] 기술 명세서 및 아키텍처 가이드 · ## 1. Stack & Tools · ## 2. Architecture: Feature-Sliced Design (Modified) · ### 2-1. 계층화 전략 (Feature-Sliced Design) · ### 2-2. 비즈니스 로직 격리 (Clean Architecture) · ## 3. 구현 지침 (Toss Fundamental 적용) · ### 3.1. 응집도 (Cohesion) · ### 3.2. 결합도 (Coupling) · ### 3.3. 예측 가능성 (Predictability) · ## 3. 주요 구현 계획 · ### 3.1. i18n Strategy · ### 3.2. Lead Storage (Google Sheets)  
  disagreements: none

## agent_os

- **jeremyrdavis/rh126-quarkus** (2026-01, 7 headings)  
  headings: # Specification: Answer Submission and Validation · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **jsidoryn/agent-os-tui** (2025-09, 7 headings)  
  headings: # Spec Requirements Document · ## Overview · ## User Stories · ### Basic CLI Interaction · ## Spec Scope · ## Out of Scope · ## Expected Deliverable  
  disagreements: user_scenarios (flag=1, keyword=0)
- **aswinckr/prompt-builder-vite** (2025-11, 6 headings)  
  headings: # Specification: Improve Logged Out Knowledge Tab Experience · ## Goal · ## User Stories · ## Specific Requirements · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **andreifiroiu/workumi** (2026-01, 7 headings)  
  headings: # Specification: Dispatcher Agent · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **progressions/Shadow-Work** (2025-10, 9 headings)  
  headings: # Spec Requirements Document · ## Overview · ## User Stories · ### Character Introduction · ### Environmental Storytelling · ### Boss Encounter Introduction · ## Spec Scope · ## Out of Scope · ## Expected Deliverable  
  disagreements: user_scenarios (flag=1, keyword=0)
- **jeremyrdavis/thoughtsapp** (2026-03, 7 headings)  
  headings: # Specification: Thoughts Admin Qute Template Rebuild · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **jasonyi33/midnight_summit_hackathon** (2025-11, 32 headings)  
  headings: # ChainVault Hackathon Spec - 24 Hour Build · ## 🎯 Demo Scenarios (2 minutes max) · ### Primary Flow: Private Purchase with Auto-Payment · ### What Makes It Impressive · ## 🚀 Simplified Architecture (24 Hour Scope) · ### Smart Contract (1 Contract Only) · ### Backend (Minimal Express Server) · ### Frontend (Multi-Party Dashboard) · ## 👥 Team Distribution (24 Hours) · ### Dev 1: Midnight Blockchain Specialist · ### Dev 2: Backend + Oracle Developer · ### Dev 3: Frontend UI Developer  
  disagreements: success_criteria (flag=0, keyword=1)
- **tarikpac/ProximaCorrida** (2025-12, 7 headings)  
  headings: # Specification: Scraper as External Job (GitHub Actions) · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **jc7k/ColorFocus** (2026-01, 6 headings)  
  headings: # Specification: Mistake Identification · ## Goal · ## User Stories · ## Specific Requirements · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **Kunde21/forgejo-mcp** (2025-09, 9 headings)  
  headings: # Spec Requirements Document · ## Overview · ## User Stories · ### Issue Comment Retrieval · ### Automated Comment Analysis · ### CI/CD Integration · ## Spec Scope · ## Out of Scope · ## Expected Deliverable  
  disagreements: user_scenarios (flag=1, keyword=0)
- **Juxsta/marvel-rivals-stats** (2025-10, 123 headings)  
  headings: # Specification: Improved Synergy Analysis Methodology · ## Executive Summary · ### Problem · ### Impact · ### Solution · ### Timeline · ## Background · ### Context · ### Statistical Analysis Findings · ### Example Impact · ## Goals & Non-Goals · ### Primary Goals  
  disagreements: overview (flag=0, keyword=1)
- **tmoody1973/mkedev** (2026-01, 9 headings)  
  headings: # Specification: Mapbox Spatial Tools for MKE.dev Agent · ## Goal · ## User Stories · ## Specific Requirements · ## Technical Architecture · ## Agent Tool Definitions · ## Existing Code to Leverage · ## Out of Scope · ## Success Criteria  
  disagreements: user_scenarios (flag=1, keyword=0)
- **jamestagal/custom-go-template** (2026-01, 25 headings)  
  headings: # Plenti Integration API Specification · ## Problem Statement · ## What We've Already Built (Status) · ## Architecture Overview · ## Plenti Compatibility Analysis · ### Magic Variables (Plenti Pattern) · ### Template Syntax Compatibility · ### Content Structure (Plenti Format) · ### Component Signatures (allLayouts) · ## Key Architectural Decision: Build-Time Expansion · ## Core Integration API · ### Interface for Plenti  
  disagreements: none
- **qsor27/FuturesTradingLog** (2026-02, 8 headings)  
  headings: # Spec Requirements Document · ## Overview · ## User Stories · ### Viewing Market Context for Recent Trades · ### Switching Timeframes · ## Spec Scope · ## Out of Scope · ## Expected Deliverable  
  disagreements: user_scenarios (flag=1, keyword=0)
- **pauleveritt/storyville** (2025-11, 7 headings)  
  headings: # Specification: Hot Reload Development Server · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **franc1sc0sv/db-catedra-project** (2026-04, 9 headings)  
  headings: # Spec — Datos Semilla · ## Propósito · ## Orden de inserción · ## Conteos por tabla · ## Estrategia de verificación de triggers · ## Demostración de DML explícita · ## Atomicidad · ## Ejecución · # o directamente:  
  disagreements: none
- **WizardNinja/horse-tic-tac-toe** (2025-11, 31 headings)  
  headings: # Specification: Horse Theme Design System · ## Goal · ## User Stories · ## Core Requirements · ### Functional Requirements · ### Non-Functional Requirements · ## Visual Design · ### Mockups Reference · ### Color Palette · ### Typography · ### Grid Styling · ### Background Design  
  disagreements: user_scenarios (flag=1, keyword=0)
- **rkrajat/adaptive-training-plan** (2025-11, 9 headings)  
  headings: # Spec Requirements Document · ## Overview · ## User Stories · ### User Story 1: Providing Feedback on Recommendations · ### User Story 2: Viewing Feedback Status · ## Spec Scope · ## Out of Scope · ## Expected Deliverable · ## Spec Documentation  
  disagreements: user_scenarios (flag=1, keyword=0)
- **tmoody1973/mkedev** (2026-01, 6 headings)  
  headings: # Specification: Commercial Properties & Development Sites Integration · ## Goal · ## User Stories · ## Specific Requirements · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)
- **pauleveritt/storyville** (2025-12, 7 headings)  
  headings: # Specification: Repository Development Infrastructure Improvements · ## Goal · ## User Stories · ## Specific Requirements · ## Visual Design · ## Existing Code to Leverage · ## Out of Scope  
  disagreements: user_scenarios (flag=1, keyword=0)

## kitty_specs

- **KooshaPari/HexaKit** (2026-03, 25 headings)  
  headings: # Feature Specification: AgilePlus — Spec-Driven Development Engine · ## Overview · ### Multi-Repo Architecture · ### Agent-First Architecture · ### Source of Truth & Sync Architecture · ## Clarifications · ### Session 2026-02-27 · ## Out of Scope (v1) · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 — Greenfield: Idea to Implementation-Ready Plan (Priority: P1) · ### User Story 2 — Automated Implementation Cycle (Priority: P1) · ### User Story 3 — Brownfield: Existing Codebase Integration (Priority: P2)  
  disagreements: none
- **kentonium3/bake-tracker** (2026-01, 16 headings)  
  headings: # Feature Specification: Snapshot Export Coverage · ## Problem Statement · ## User Scenarios & Testing · ### User Story 1 - Export Snapshots for Data Migration (Priority: P1) · ### User Story 2 - Import Snapshots to Restore Cost History (Priority: P1) · ### User Story 3 - Round-Trip Data Integrity (Priority: P1) · ### User Story 4 - Graceful Handling of Missing Parents (Priority: P2) · ### Edge Cases · ## Requirements · ### Functional Requirements · ### Key Entities · ## Success Criteria  
  disagreements: none
- **Priivacy-ai/spec-kitty** (2026-05, 9 headings)  
  headings: # Spec: Logged-Out Teamspace CLI Recovery · ## Problem · ## Goal · ## Scope · ## User Stories · ## Functional Requirements · ## Acceptance Criteria · ## Non-Goals · ## Open Questions  
  disagreements: user_scenarios (flag=1, keyword=0)
- **zivtech/joyus-ai** (2026-03, 11 headings)  
  headings: # Spec 010: Inngest Evaluation Spike · ## Overview · ## Goals · ## Non-Goals · ## Proposed Architecture · ### What Inngest replaces (~3,000 LOC) · ### What we keep (~2,000 LOC domain logic) · ### Deployment model · ## Success Criteria · ## Risks · ## Checklist  
  disagreements: none
- **KooshaPari/HexaKit** (2026-03, 4 headings)  
  headings: # phenotype-infrakit Cargo.lock repair · ## Problem · ## Goal · ## Acceptance Criteria  
  disagreements: none
- **KooshaPari/pheno** (2026-03, 4 headings)  
  headings: # Phenotype infrakit: workspace gitignore hygiene · ## Goal · ## Scope · ## Acceptance  
  disagreements: acceptance_criteria (flag=0, keyword=1)
- **KooshaPari/AgilePlus** (2026-04, 10 headings)  
  headings: # OCI Always-Free A1.Flex Lottery Daemon · ## Meta · ## Context · ## Problem Statement · ## Goals · ## Non-Goals · ## Architecture · ## Functional Requirements · ## Implementation Status · ## Cross-Project Reuse Opportunities  
  disagreements: none
- **kentonium3/kg-automation** (2026-05, 15 headings)  
  headings: # Spec: Google Workspace foundation — runbook, inventory, legacy cleanup · ## Summary · ## User Scenarios & Testing · ### Primary scenario — operator references the runbook to add the Intentional business account · ### Secondary scenario — fresh operator audits the integration · ### Tertiary scenario — legacy script deprecation · ### Edge cases · ## Requirements · ### Functional Requirements · ### Non-Functional Requirements · ### Constraints · ## Success Criteria  
  disagreements: overview (flag=0, keyword=1)
- **Priivacy-ai/spec-kitty** (2026-04, 16 headings)  
  headings: # Specification — Documentation Mission Composition Fix-up · ## Purpose · ### TL;DR · ### Findings being closed · ### Architecture boundary preserved · ## User Scenarios & Testing · ### Primary actor · ### Acceptance Scenarios · ## Requirements · ### Functional Requirements · ### Non-Functional Requirements · ### Constraints  
  disagreements: acceptance_criteria (flag=0, keyword=1)
- **kentonium3/kg-automation** (2026-04, 13 headings)  
  headings: # Inbox Pre-Scan Helper · ## Problem Statement · ## User Scenarios & Testing · ### Primary Scenarios · ### Edge Cases · ## Functional Requirements · ## Non-Functional Requirements · ## Constraints · ## Success Criteria · ## Assumptions · ## Key Entities · ## Dependencies  
  disagreements: none
- **wildcard/caro** (2026-01, 10 headings)  
  headings: # Issue #152: Add Local Directory Context Awareness · ## Summary · ## Problem · ## Solution · ## Implementation · ### New Module: `src/context/directory.rs` · ### Integration Point · ## Success Criteria · ## Files to Modify · ## Test Cases  
  disagreements: overview (flag=0, keyword=1)
- **Priivacy-ai/spec-kitty** (2026-06, 18 headings)  
  headings: # Mission Spec — Decompose `agent/mission.py` god-module (remainder) (#2056) · ## Overview · ### What is in scope · ### What is out of scope · ## ⚠️ Critical base-version constraint (LIVE planning-commit residue) · ## User Scenarios & Testing · ### Scenario 1 — Operator invokes any `agent mission` subcommand (byte-for-byte preserved) · ### Scenario 2 — Existing test patches keep working (zero churn) · ### Scenario 3 — `lifecycle.py` and `tasks.py` import edges hold · ### Scenario 4 — `finalize-tasks --validate-only` mutates zero bytes · ### Scenario 5 — Complexity ceiling holds · ## Functional Requirements  
  disagreements: none
- **kentonium3/bake-tracker** (2026-01, 13 headings)  
  headings: # Feature Specification: Plan State Management · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Lock Plan Before Production (Priority: P1) · ### User Story 2 - Start and Complete Production (Priority: P2) · ### User Story 3 - View Plan State and Available Actions (Priority: P3) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities · ## Success Criteria *(mandatory)* · ### Measurable Outcomes · ## Assumptions  
  disagreements: none
- **egimenos/cycling-fantasy-analyzer-v2** (2026-03, 15 headings)  
  headings: # Feature Specification: Profile-Aware Scoring · ## Overview · ## User Scenarios & Testing _(mandatory)_ · ### User Story 1 - Profile-Weighted Stage Scoring (Priority: P1) · ### User Story 2 - ITT/TTT Profile Matching (Priority: P2) · ### User Story 3 - Non-Stage Category Profile Inference (Priority: P3) · ### Edge Cases · ## Requirements _(mandatory)_ · ### Functional Requirements · ### Key Entities · ## Success Criteria _(mandatory)_ · ### Measurable Outcomes  
  disagreements: mandatory_marker (flag=0, keyword=1)
- **Priivacy-ai/spec-kitty** (2026-04, 21 headings)  
  headings: # Charter E2E #827 Follow-ups (Tranche A) · ## Purpose · ### TLDR · ### Context · ## User Scenarios & Testing · ### Primary actor · ### Primary scenario — review-gate hygiene (#848 first) · ### Primary scenario — charter E2E mandates a real prompt file (#844) · ### Primary scenario — dossier snapshots do not self-block transitions (#845) · ### Primary scenario — specify/plan commit boundary (#846) · ### Edge cases & exception paths · ### Rules / invariants that must always hold  
  disagreements: none
- **mgifford/vital-core** (2026-06, 16 headings)  
  headings: # Spec: Static JSON API for Vital-Core Scan Results · ## Purpose · ## Problem Statement · ## Target Users / Consumers · ## Functional Requirements · ## Non-Functional Requirements · ## Constraints · ## User Scenarios & Testing · ### Scenario 1: External dashboard fetches the index · ### Scenario 2: CI pipeline enforces a quality gate · ### Scenario 3: External tool accesses weekly findings · ### Scenario 4: Consumer detects a schema change  
  disagreements: none
- **zivtech/joyus-desktop** (2026-06, 15 headings)  
  headings: # Feature Specification: Desktop Runtime Policy Enforcement · ## Scope · ### In Scope · ### Out of Scope · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Enforce Policy Before Privileged Actions (Priority: P1) · ### User Story 2 - Enforce Runtime Routing by Tenant Class (Priority: P1) · ### User Story 3 - Fail Closed on Policy Outage by Risk Tier (Priority: P1) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities  
  disagreements: none
- **Priivacy-ai/spec-kitty** (2026-06, 16 headings)  
  headings: # Mission Specification: Safe Sync Daemon Orphan Cleanup · ## Purpose · ## User Scenarios & Testing · ### Primary flow (happy path) · ### Acceptance scenarios · ### Edge cases · ## Domain Language · ## Functional Requirements · ## Non-Functional Requirements · ## Constraints · ## Key Entities · ## Success Criteria  
  disagreements: acceptance_criteria (flag=0, keyword=1)
- **Priivacy-ai/spec-kitty** (2026-04, 39 headings)  
  headings: # Tracker Binding Context Discovery · ## Overview · ## Actors · ## Motivation · ## User Scenarios & Testing · ### Scenario 1: Auto-Bind (Single Confident Match) · ### Scenario 2: Ambiguous Selection (Multiple Candidates) · ### Scenario 3: No Candidates Found · ### Scenario 4: Non-Interactive Bind (CI/Automation) · ### Scenario 5: Non-Interactive Selection · ### Scenario 6: Legacy Config Backward Compatibility · ### Scenario 7a: Opportunistic Upgrade Skipped (Upgrade Metadata Unavailable)  
  disagreements: none
- **TeamReel/Django-core** (2026-01, 29 headings)  
  headings: # Feature Specification: Audit Logging System · ## User Scenarios & Testing *(mandatory)* · ### User Story 1 - Developer Records Audit Events (Priority: P1) · ### User Story 2 - Auditor Searches and Filters Events (Priority: P1) · ### User Story 3 - Security Officer Reconstructs Incident Timeline (Priority: P2) · ### User Story 4 - Admin Exports Audit Events for External Analysis (Priority: P3) · ### User Story 5 - System Integrates with B08 Permission System (Priority: P1) · ### Edge Cases · ## Requirements *(mandatory)* · ### Functional Requirements · ### Key Entities *(include if feature involves data)* · ## Constitution Alignment *(mandatory)*  
  disagreements: none

## conductor

- **incredibleHeck/my-timetable-app** (2026-01, 7 headings)  
  headings: # Track Specification: Dashboard Layout Refactoring · ## Overview · ## Functional Requirements · ### 1. Header Layout Update · ### 2. Recent Activity Repositioning · ## Non-Functional Requirements · ## Acceptance Criteria  
  disagreements: none
- **vishalcoc44/event-flow** (2026-01, 10 headings)  
  headings: # Specification: Multi-Feature Enhancement Track (10 Features) · ## Overview · ## Functional Requirements · ### 1. Revenue & Transactions · ### 2. Event Experience · ### 3. Community & Engagement · ### 4. Organizer Tools · ## Tech Stack Integration · ## Acceptance Criteria · ## Out of Scope  
  disagreements: mandatory_marker (flag=0, keyword=1)
- **nicholaswilde/recipes-mcp-rs** (2026-03, 4 headings)  
  headings: # Specification: Multi-Provider Recipe Search · ## Goals · ## Requirements · ## Proposed Tech Stack  
  disagreements: none
- **ALSchwalm/SimplUI** (2026-02, 6 headings)  
  headings: # Responsive Gallery Columns · ## Overview · ## Functional Requirements · ## Non-Functional Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **edithatogo/voiage** (2026-05, 6 headings)  
  headings: # Track Specification: TypeScript Release Submission · ## Overview · ## Functional Requirements · ## Non-Functional Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **Valynt/ValueOS** (2026-02, 14 headings)  
  headings: # Spec: Real-world Data Grounding (RAG & SEC EDGAR) · ## Problem Statement · ## Requirements · ### R1: SEC EDGAR Ingestion Pipeline · ### R2: Onboarding RAG Pipeline · ### R3: Product Learning Enhancement · ### R4: GroundTruthAgent Hardening · ### R5: Onboarding UI/UX Integration · ## Existing Assets (What We Keep) · ## Acceptance Criteria · ### AC1: SEC filings appear in suggestions · ### AC2: RAG-backed suggestion extraction  
  disagreements: none
- **mauriciopoppe/SubtitleInsights** (2026-01, 10 headings)  
  headings: # Specification: Chrome Side Panel Migration · ## Status: Idea (Future) · ## Goal · ## Requirements · ## Technical Details · ### 1. Manifest Changes · ### 2. State Syncing · ### 3. Messaging Bridge · ### 4. UI Refactoring · ## Risks  
  disagreements: none
- **edithatogo/hermes-training** (2026-06, 6 headings)  
  headings: # Specification: ManiacLabs Qwen3.6 35B A3B 2bit Empty-Output Retry Completion · ## Overview · ## Candidate · ## Acceptance · ## Decision · ## Health Check  
  disagreements: acceptance_criteria (flag=0, keyword=1)
- **SaumyaKhobragade/Vitality_Sliding-Window_HackNagpur** (2026-02, 3 headings)  
  headings: ## Overview · ## Requirements · ## Acceptance Criteria  
  disagreements: none
- **jtmcdole/portico_auth** (2026-01, 7 headings)  
  headings: # Specification: Consolidate SQLite Storage Packages · ## Overview · ## Goals · ## Functional Requirements · ## Non-Functional Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **ShalomObongo/Job-Easy** (2026-01, 12 headings)  
  headings: # Spec: LLM-Based Fit Scoring + Evaluation Harness · ## Overview · ## Goals · ## Functional Requirements · ### FR-1: LLM Scoring Output Schema · ### FR-2: LLM Scoring Configuration · ### FR-3: LLM Scoring Client · ### FR-4: FitScoringService Integration (LLM Primary) · ### FR-5: Benchmark / Evaluation Harness · ## Non-Functional Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **rendoarsandi/chess-LLM** (2025-12, 9 headings)  
  headings: # Track Specification: Advanced AI Thinking & Interactive Move History · ## Overview · ## Functional Requirements · ### 1. Thinking Panels (UI/UX) · ### 2. Enhanced AI Logic · ### 3. Interactive Move History · ## Technical Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **rafek1241/ai-copy-paste** (2026-02, 10 headings)  
  headings: # Specification: Auto-Update Mechanism · ## Overview · ## Functional Requirements · ### 1. Update Check Logic (Backend) · ### 2. Update UI (Frontend) · ### 3. Automated Update Process · ### 4. Persistence · ## Non-Functional Requirements · ## Acceptance Criteria · ## Out of Scope  
  disagreements: none
- **nicholaswilde/sysmqttd** (2026-05, 4 headings)  
  headings: # Specification: SBC Hardware Health Diagnostics · ## Overview · ## Functional Requirements · ## Acceptance Criteria  
  disagreements: none
- **nicholaswilde/changedetection-mcp-rs** (2026-04, 4 headings)  
  headings: # Specification: Bulk Operations and Efficiency · ## Goal · ## Requirements · ## Success Criteria  
  disagreements: none
- **Biogod2020/long_md_writer** (2026-02, 6 headings)  
  headings: # Specification: Root Workspace Directory Cleanup & Standardization · ## 1. Overview · ## 2. Functional Requirements · ## 3. Non-Functional Requirements · ## 4. Acceptance Criteria · ## 5. Out of Scope  
  disagreements: none
- **derailed-dash/rickbot-adk** (2025-12, 8 headings)  
  headings: # Specification: Next.js UI Parity & Artifacts · ## Overview · ## Functional Requirements · ### 1. Functional Parity · ### 2. Public Pages · ### 3. ADK Artifacts & Media Handling · ## Non-Functional Requirements · ## Out of Scope  
  disagreements: none
- **MotaOcimar/done-at-timer** (2026-03, 6 headings)  
  headings: # Specification: GitHub Actions CI/CD Setup · ## 1. Overview · ## 2. Functional Requirements · ## 3. Non-Functional Requirements · ## 4. Acceptance Criteria · ## 5. Out of Scope  
  disagreements: none
- **Biogod2020/long_md_writer** (2026-02, 4 headings)  
  headings: # Specification: Centralized Parallel Fulfillment & Section-Level QA Refactor · ## Overview · ## Functional Requirements · ## Acceptance Criteria  
  disagreements: none
- **Jonkimi/create-conductor-flow** (2026-02, 5 headings)  
  headings: # Track Specification: Cross-Platform CI Tests on Release · ## 1. Overview · ## 2. Functional Requirements · ## 3. Implementation Details · ## 4. Acceptance Criteria  
  disagreements: none
