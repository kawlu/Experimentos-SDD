# Tasks: GitWrapper Search

**Input**: Design documents from `/specs/001-gitwrapper-search/`

**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create the Python package structure for `gitwrapper/`, `gitwrapper/models/`, `gitwrapper/services/`, `gitwrapper/transport/`, `web/`, `web/templates/`, `web/static/css/`, `web/static/js/`, `web/i18n/`, and `tests/` in the repository root
- [X] T002 Create `requirements.txt` with Python 3.11-compatible pinned dependencies from `specs/001-gitwrapper-search/research.md`
- [X] T003 Create `.env.example` with optional `GITHUB_TOKEN`, `FLASK_HOST`, `FLASK_PORT`, and `FLASK_DEBUG` configuration in the repository root
- [X] T004 Create `.gitignore` entries for `.venv/`, `.env`, caches, coverage reports, and temporary artifacts in the repository root
- [X] T005 Create `gitwrapper/__init__.py` with public package exports for `GitWrapperClient` and public models in `gitwrapper/__init__.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before any user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 [P] Implement `SearchCategory` and `SessionPreferences` public enums and literals in `gitwrapper/models/query.py`
- [X] T007 [P] Implement `SearchItem` category-item base models in `gitwrapper/models/items.py`
- [X] T008 Implement constrained `SearchQuery`, `SearchResult`, and result metadata in `gitwrapper/models/query.py` and `gitwrapper/models/responses.py`, citing `data-model.md`: `SearchQuery.term`, `SearchQuery.category`, `SearchQuery.page`, `SearchQuery.per_page`, `SearchQuery.sort`, `SearchQuery.direction`, `SearchResult.items`, `SearchResult.total_count`, `SearchResult.incomplete_results`, `SearchResult.page`, and `SearchResult.per_page`
- [X] T009 Implement public entity classes in `gitwrapper/models/items.py`, explicitly covering `data-model.md` fields: `RepositoryItem.id`, `RepositoryItem.full_name`, `RepositoryItem.description`, `RepositoryItem.html_url`, `RepositoryItem.public_attributes`, `CodeItem.name`, `CodeItem.path`, `CodeItem.repository_full_name`, `CodeItem.html_url`, `CommitItem.sha`, `CommitItem.message`, `CommitItem.repository_full_name`, `CommitItem.html_url`, `IssuePullRequestItem.id`, `IssuePullRequestItem.number`, `IssuePullRequestItem.title`, `IssuePullRequestItem.repository_full_name`, `IssuePullRequestItem.state`, `IssuePullRequestItem.item_type`, `IssuePullRequestItem.html_url`, `LabelItem.name`, `LabelItem.description`, `LabelItem.repository_full_name`, `LabelItem.html_url`, `TopicItem.name`, `TopicItem.description`, `TopicItem.display_name`, `TopicItem.html_url`, `UserItem.login`, `UserItem.id`, `UserItem.avatar_url`, and `UserItem.html_url`.
- [X] T010 Implement the typed `GitWrapperError` hierarchy in `gitwrapper/exceptions.py`
- [X] T011 Implement configurable `httpx.Client` transport with explicit timeout, optional `GITHUB_TOKEN` bearer authorization, and no retry in `gitwrapper/transport/http.py`
- [X] T012 Implement HTTP status and transport exception mapping into `gitwrapper/exceptions.py` categories in `gitwrapper/transport/http.py`
- [X] T013 Implement shared search response mapping and external-to-public item adaptation in `gitwrapper/services/mappers.py`
- [X] T014 Implement the public `GitWrapperClient` dispatch methods in `gitwrapper/client.py`
- [X] T015 Add core transport and model unit tests for whitespace validation, pagination bounds, category dispatch, and public response shapes in `tests/unit/test_models.py`, `tests/unit/test_transport.py`, and `tests/unit/test_search.py`

**Checkpoint**: Foundation ready - public core contracts and HTTP infrastructure are usable

---

## Phase 3: User Story 1 - Pesquisar recursos publicamente (Priority: P1)

**Goal**: Deliver the reusable library search operations with structured results and semantic errors

**Independent Test**: Run a valid repository search in a mock-transport test and verify total count, incomplete state, mapped items, and rejection of a whitespace-only term before HTTP

### Implementation for User Story 1

- [X] T016 [P] [US1] Implement repository search using `SearchQuery` in `gitwrapper/services/search.py`
- [X] T017 [P] [US1] Implement code, commit, issues/PR, label, topic, and user operations using category-specific endpoints in `gitwrapper/services/search.py`
- [X] T018 [P] [US1] Implement repository response mapping for `data-model.md` fields `RepositoryItem.id`, `RepositoryItem.full_name`, `RepositoryItem.description`, `RepositoryItem.html_url`, and `RepositoryItem.public_attributes` in `gitwrapper/services/mappers.py`
- [X] T019 [P] [US1] Implement response mappers in `gitwrapper/services/mappers.py` for `CodeItem.name`, `CodeItem.path`, `CodeItem.repository_full_name`, `CodeItem.html_url`, `CommitItem.sha`, `CommitItem.message`, `CommitItem.repository_full_name`, `CommitItem.html_url`, `IssuePullRequestItem.id`, `IssuePullRequestItem.number`, `IssuePullRequestItem.title`, `IssuePullRequestItem.repository_full_name`, `IssuePullRequestItem.state`, `IssuePullRequestItem.item_type`, `IssuePullRequestItem.html_url`, `LabelItem.name`, `LabelItem.description`, `LabelItem.repository_full_name`, `LabelItem.html_url`, `TopicItem.name`, `TopicItem.description`, `TopicItem.display_name`, `TopicItem.html_url`, `UserItem.login`, `UserItem.id`, `UserItem.avatar_url`, and `UserItem.html_url`.
- [X] T020 [US1] Complete `GitWrapperClient.search()` category dispatch and public direct-search exports in `gitwrapper/client.py`
- [X] T021 [US1] Add mock HTTP tests for all seven categories and completion metadata in `tests/unit/test_search.py`
- [X] T022 [US1] Add invalid whitespace, page, per-page, sort, and direction validation tests in `tests/unit/test_models.py`
- [X] T023 [US1] Add required-versus-optional field and malformed external response tests in `tests/unit/test_exceptions.py`

**Checkpoint**: User Story 1 is directly usable from Python with all public categories and structured results

---

## Phase 4: User Story 2 - Consultar categorias diferentes na interface (Priority: P1)

**Goal**: Provide a thin Flask search page and JSON route for all supported categories

**Independent Test**: Call `POST /api/search` for each category with a valid term and verify item structure and a maximum web page size of 5

### Implementation for User Story 2

- [X] T024 [P] [US2] Implement Flask application initialization and configuration in `web/app.py`
- [X] T025 [P] [US2] Implement `GET /` with the initial PT-BR/dark/repositories state in `web/routes.py`
- [X] T026 [P] [US2] Implement `POST /api/search` input conversion to `SearchQuery`, including `data-model.md` `SearchQuery.term`, `SearchQuery.category`, `SearchQuery.page`, and `SearchQuery.per_page`, in `web/routes.py`
- [X] T027 [US2] Implement semantic exception-to-normalized web error-state mapping in `web/routes.py`
- [X] T028 [P] [US2] Create the responsive search shell, category selector, language/theme controls, result container, and pagination markup in `web/templates/index.html`
- [X] T029 [P] [US2] Create PT-BR and EN-US state labels and user-facing error text in `web/i18n/pt-BR.json` and `web/i18n/en-US.json`
- [X] T030 [US2] Implement category submission, 5-item result rendering, and loading/success/empty state handling in `web/static/js/app.js`
- [X] T031 [US2] Add route and browser-contract tests for all categories and normalized error states in `tests/web/test_routes.py` and `tests/web/test_browser_contract.py`

**Checkpoint**: User Story 2 exposes independent web search for every supported category

---

## Phase 5: User Story 3 - Navegar e limpar resultados (Priority: P2)

**Goal**: Provide predictable pagination and stale-response-safe clearing

**Independent Test**: Use a mock result set larger than 5 and verify previous/next limits, clear behavior, and prevention of late response restoration

### Implementation for User Story 3

- [X] T032 [P] [US3] Implement `last_navigable_item = min(total_count, service_navigation_limit)` using the effective navigation limit returned or configured for the current service response, and expose accessible direction states in `web/routes.py`
- [X] T033 [P] [US3] Implement previous/next page controls and current-page indication in `web/static/js/app.js`
- [X] T034 [US3] Implement clear behavior that hides results and resets pagination while preserving term and category in `web/static/js/app.js`
- [X] T035 [US3] Implement request IDs and clearing guards that discard responses older than the latest search or clear action in `web/static/js/app.js`
- [X] T036 [US3] Add pagination and clear-race tests in `tests/web/test_browser_contract.py`

**Checkpoint**: User Story 3 provides safe navigation and clearing for 5-item pages

---

## Phase 6: User Story 4 - Adaptar idioma e tema (Priority: P2)

**Goal**: Support session-local PT-BR/EN-US and dark/light preferences without changing search state

**Independent Test**: Display results, switch both language and theme, and verify criteria, page, and data remain unchanged

### Implementation for User Story 4

- [X] T037 [P] [US4] Implement session-local language and theme state for `data-model.md` `SessionPreferences.language` and `SessionPreferences.theme` in `web/static/js/app.js`
- [X] T038 [P] [US4] Apply dark/light variables and responsive, accessible control styling in `web/static/css/styles.css`
- [X] T039 [US4] Implement icon and label updates for dark theme/sun and light theme/moon without reloading in `web/static/js/app.js`
- [X] T040 [US4] Add language/theme preservation tests in `tests/web/test_browser_contract.py`, including automated visual-update timing below 1 second and unchanged query, results, and pagination

**Checkpoint**: User Story 4 provides accessible session preferences without altering search state

---

## Phase 7: User Story 5 - Entender falhas semânticas (Priority: P2)

**Goal**: Distinguish validation, authentication, rate, communication, availability, and incompatible-response failures in the library and web UI

**Independent Test**: Run mocked 401, 403, 422, 429, timeout, transport, 503, and malformed-response cases and verify distinct states with no sensitive payload

### Implementation for User Story 5

- [X] T041 [P] [US5] Implement category-specific validation and invalid-search-syntax mapping in `gitwrapper/services/search.py`
- [X] T042 [P] [US5] Implement authentication, credential, permission, and rate-limit HTTP mapping in `gitwrapper/transport/http.py`
- [X] T043 [P] [US5] Implement timeout, communication, and service-unavailable mappings in `gitwrapper/transport/http.py`; invalid external payloads remain the responsibility of `gitwrapper/services/mappers.py`
- [X] T044 [US5] Render localized validation, authentication, rate-limit, communication, and unavailable states in `web/static/js/app.js`
- [X] T045 [US5] Prevent automatic retry of rate-limit, timeout, communication, and unavailable responses in `web/static/js/app.js`
- [X] T046 [US5] Add mocked failure tests for every semantic error category and sensitive-field leakage in `tests/unit/test_exceptions.py` and `tests/web/test_routes.py`

**Checkpoint**: User Story 5 exposes understandable, distinct, and non-sensitive failure states

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Finish coverage, documentation, accessibility, and final validation

- [X] T047 [P] Document environment setup, direct core usage, and web startup in `specs/001-gitwrapper-search/quickstart.md`
- [X] T048 [P] Finalize public API documentation and package exports in `gitwrapper/__init__.py`
- [X] T049 [P] Verify keyboard navigation and transparent, consistently bordered language/theme controls in `web/templates/index.html` and `web/static/css/styles.css` using viewports 320x640, 768x1024, and 1440x900, with automated focus-order and no-overlap checks
- [X] T050 [P] Verify responsive contrast and display behavior for less than, exactly 5, and more than 5 results in `web/static/css/styles.css` and `web/static/js/app.js`
- [X] T051 Run the complete mocked test suite and coverage command from `specs/001-gitwrapper-search/quickstart.md`
- [X] T052 [P] Add security checks confirming no token field or credential form exists in `web/` and no HTTP payload is leaked in `gitwrapper/exceptions.py`
- [X] T053 Run final quickstart validation for all `specs/001-gitwrapper-search/quickstart.md` scenarios

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS every user story
- **User Stories (Phases 3-7)**: Depend on Foundational completion
- **Polish (Phase 8)**: Depends on all selected user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - no dependency on other stories
- **User Story 2 (P1)**: Can start after Foundational and uses the public US1 core contract
- **User Story 3 (P2)**: Depends on US2 result rendering and pagination shell
- **User Story 4 (P2)**: Depends on US2 shell but is independently testable
- **User Story 5 (P2)**: Depends on US1 semantic exceptions and US2 route mapping

### Within Each User Story

- Core models and mappers precede public search operations
- Transport implementation precedes HTTP integration
- Route contracts precede browser behavior
- Story implementation completes before its final checkpoint

---

## Parallel Opportunities

- T006-T007 can proceed in parallel during the Foundational phase
- T016-T017, T018-T019 can proceed in parallel within US1
- T024-T026 and T028-T029 can proceed in parallel within US2
- T032-T033 can proceed in parallel within US3
- T037-T038 can proceed in parallel within US4
- T041-T043 can proceed in parallel within US5
- Different user stories can proceed after the Foundational checkpoint when staffed independently

## Parallel Example: User Story 1

```text
T016 Repository search operation
T017 Other category search operations
T018 Repository response mapping
T019 Other category response mappings
```

## Parallel Example: User Story 2

```text
T024 Flask application initialization
T025 GET route
T026 POST route
T028 HTML shell
T029 Locale JSON files
```

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Validate US1 independently with mocked HTTP tests
5. Stop and demonstrate the reusable library before building the web UI

### Incremental Delivery

1. Complete Setup and Foundational
2. Add US1 - public library search
3. Add US2 - Flask interface
4. Add US3 - pagination and clearing
5. Add US4 - language and theme
6. Add US5 - semantic failures
7. Complete Polish and final validation

### Parallel Team Strategy

1. Complete Setup and Foundational
2. Build US1 and US2 from independent public contracts
3. Build US3-US5 as separate UI and error-state increments
4. Run final integration and quickstart validation together
