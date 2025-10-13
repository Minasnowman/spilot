# ✅ FASE 1 IMPLEMENTATION CHECKLIST

## 📊 Overview
**Timeline**: Sprint 1-2 (~96 jam)  
**Mode**: plan_only (Backend → YAML actions → Apps Script executes)  
**Priority**: Sub-Fase 1.1, 1.2, 1.3 (Core functionality)

---

## 🎯 Sub-Fase 1.1: Abstract Interface (4 jam)

**Status**: ⬜ Not Started  
**File**: `agent/backends/base_backend.py` (~200 LOC)

### Tasks:
- [ ] Create `agent/backends/` directory
- [ ] Create `base_backend.py` dengan ABC
- [ ] Define 44 abstract methods:
  - [ ] Data Operations (12 methods)
  - [ ] Sheet Management (6 methods)
  - [ ] Formatting (10 methods)
  - [ ] Analysis (8 methods)
  - [ ] Charts (4 methods)
  - [ ] PivotTables (4 methods)
- [ ] Add type hints untuk semua method signatures
- [ ] Add docstrings (Google Style)

**Acceptance Criteria**:
- ✅ All 44 methods defined as abstract
- ✅ Type hints complete
- ✅ Docstrings complete
- ✅ No implementation logic (abstract only)

---

## 🎯 Sub-Fase 1.2: PlanOnlyBackend (12 jam) [⭐ PRIORITAS #1]

**Status**: ⬜ Not Started  
**File**: `agent/backends/plan_only_backend.py` (~280 LOC)

### Tasks:
- [ ] Create `plan_only_backend.py`
- [ ] Class `PlanOnlyBackend(BaseBackend)`
- [ ] Implement 44 methods yang return dict:
  ```python
  {
    "id": "action_{uuid}",
    "name": "Write",
    "args": {"range": "A1", "value": "test"},
    "deps": []
  }
  ```
- [ ] Helper methods:
  - [ ] `_generate_action_id()` - UUID generation
  - [ ] `_validate_range(range)` - A1 notation validation
  - [ ] `_build_action(name, args, deps)` - Build action dict
- [ ] Validation logic:
  - [ ] Schema validation untuk args
  - [ ] Range validation
  - [ ] Dependency cycle detection
- [ ] Unit tests: `tests/test_plan_only_backend.py` (~150 LOC)

**Acceptance Criteria**:
- ✅ All 44 methods implemented
- ✅ All methods return valid action dict
- ✅ No execution logic (hanya return YAML)
- ✅ Test coverage >80%

---

## 🎯 Sub-Fase 1.3: Apps Script ActionExecutor (24 jam) [⭐ PRIORITAS #2]

**Status**: ⬜ Not Started  
**Files**: 
- `apps_script/Code.gs` (~200 LOC)
- `apps_script/ActionExecutor.gs` (~300 LOC)
- `apps_script/Sidebar.html` (~180 LOC)

### Tasks (Code.gs):
- [ ] Create `apps_script/` directory
- [ ] `function onOpen()` - Add menu "SheetCopilot"
- [ ] `function showSidebar()` - Load HTML sidebar
- [ ] `function planInstruction(instruction)`:
  - [ ] Build PlanRequest payload
  - [ ] UrlFetchApp.fetch(BACKEND_URL + '/v1/plan')
  - [ ] Return SessionResponse
- [ ] `function pollSession(sessionId)` - GET /v1/sessions/{id}
- [ ] `function executeActions(actionPackage)` - Call ActionExecutor

### Tasks (ActionExecutor.gs):
- [ ] `class ActionExecutor`
- [ ] `executePackage(actionPackage)` - Main entry
- [ ] `executeAction(action)` - Route to specific method
- [ ] `resolveDependencies(actions)` - Topological sort
- [ ] Implement 44 execute methods:
  - [ ] `executeWrite(args)` - SpreadsheetApp write
  - [ ] `executeRead(args)` - SpreadsheetApp read
  - [ ] `executeCreateChart(args)` - Create chart
  - [ ] `executeSort(args)` - Sort range
  - [ ] `executeMerge(args)` - Merge cells
  - [ ] `executeCreateSheet(args)` - Insert sheet
  - [ ] ... (38 methods lainnya)
- [ ] Helper methods:
  - [ ] `extractSheetName(range)` - Parse "Sheet1!A1"
  - [ ] `extractA1Notation(range)` - Parse A1 notation
  - [ ] `mapChartType(type)` - Map string to enum
  - [ ] `showConfirmationDialog(actionPackage)` - UI confirmation

### Tasks (Sidebar.html):
- [ ] UI Components:
  - [ ] `#chat-history` - Display conversation
  - [ ] `#user-input` - Input field
  - [ ] `#send-btn` - Submit button
  - [ ] `#preview-area` - Preview actions
- [ ] JavaScript logic:
  - [ ] `sendMessage()` - Call planInstruction()
  - [ ] `handlePlanResponse(response)` - Show preview
  - [ ] `showPreview(actionPackage)` - Display actions
  - [ ] `confirmExecution()` - Call executeActions()
  - [ ] `appendMessage(role, content)` - Update chat

**Acceptance Criteria**:
- ✅ Add-on shows sidebar di Google Sheets
- ✅ User bisa input instruksi
- ✅ Backend returns YAML actions
- ✅ Apps Script execute actions via SpreadsheetApp
- ✅ UI shows success/error messages

---

## 🎯 Sub-Fase 1.4: ExcelBackend Refactor (8 jam)

**Status**: ⬜ Not Started  
**File**: `agent/backends/excel_backend.py` (~250 LOC)

### Tasks:
- [ ] Create `excel_backend.py`
- [ ] Copy code dari `xwAPI.py`
- [ ] Refactor: `class xwBackend` → `class ExcelBackend(BaseBackend)`
- [ ] Verify semua 44 methods sudah implement
- [ ] Update imports di `agent.py`
- [ ] **OPTIONAL**: Delete `xwAPI.py` (setelah verify working)

**Acceptance Criteria**:
- ✅ ExcelBackend inherits BaseBackend
- ✅ All 44 methods present
- ✅ Backward compatible dengan existing code
- ✅ No duplicate files

---

## 🎯 Sub-Fase 1.5: GoogleSheetsBackend (32 jam) [⚠️ OPTIONAL]

**Status**: ⬜ Not Started (SKIP untuk saat ini)  
**File**: `agent/backends/google_backend.py` (~300 LOC)

**Note**: OPTIONAL untuk Pola B. Hanya diperlukan jika ingin direct execution dari Python backend.

---

## 🎯 Sub-Fase 1.6: Backend Selector & Config (8 jam)

**Status**: ⬜ Not Started  
**Files**:
- `agent/backends/__init__.py` (~100 LOC)
- `agent/config/config.yaml` (update)

### Tasks:
- [ ] Create `agent/backends/__init__.py`
- [ ] Implement `BackendFactory` class:
  ```python
  class BackendFactory:
      @staticmethod
      def create_backend(mode: str, config: Dict) -> BaseBackend:
          if mode == 'plan_only':
              return PlanOnlyBackend(config)
          elif mode == 'google':
              return GoogleBackend(config)
          elif mode == 'excel':
              return ExcelBackend(config)
          else:
              raise ValueError(f"Unsupported backend mode: {mode}")
  ```
- [ ] Update `config.yaml`:
  ```yaml
  Agent:
    backend_mode: 'plan_only'  # default
    credential_path: agent/config/credentials.json
  ```
- [ ] Update `agent.py`:
  ```python
  from agent.backends import BackendFactory
  self._backend = BackendFactory.create_backend(
      self.agent_config['backend_mode'],
      self.agent_config
  )
  ```

**Acceptance Criteria**:
- ✅ Backend switching works via config
- ✅ Default mode: `plan_only`
- ✅ Error jika mode tidak supported

---

## 🎯 Sub-Fase 1.7: FastAPI Endpoints Skeleton (12 jam)

**Status**: ⬜ Not Started  
**Files**:
- `agent/api/main.py` (~150 LOC)
- `agent/api/routes.py` (~200 LOC)
- `agent/api/schemas.py` (~180 LOC)
- `agent/api/middleware.py` (~120 LOC)

### Tasks (main.py):
- [ ] Create `agent/api/` directory
- [ ] Initialize FastAPI app
- [ ] Add CORS middleware (origin allowlist)
- [ ] Add rate limiting middleware
- [ ] Include routers

### Tasks (routes.py):
- [ ] `POST /v1/plan` endpoint:
  - [ ] Validate PlanRequest
  - [ ] Create session (in-memory dict for now)
  - [ ] Call LLM (stub/mock untuk saat ini)
  - [ ] Return PlanResponse
- [ ] `GET /v1/sessions/{id}` endpoint:
  - [ ] Retrieve session
  - [ ] Return SessionResponse dengan actions
- [ ] `POST /v1/respond` endpoint:
  - [ ] Handle clarification response
  - [ ] Continue planning (stub)

### Tasks (schemas.py):
- [ ] Pydantic models:
  - [ ] `PlanRequest`
  - [ ] `PlanResponse`
  - [ ] `SessionResponse`
  - [ ] `RespondRequest`
  - [ ] `ActionPackage`
  - [ ] `Action`
- [ ] Field validators

### Tasks (middleware.py):
- [ ] HMAC signature validation (optional dulu)
- [ ] API key authentication
- [ ] Rate limiting per key
- [ ] Request logging

**Acceptance Criteria**:
- ✅ FastAPI server runs: `uvicorn agent.api.main:app`
- ✅ POST /v1/plan returns valid PlanResponse
- ✅ GET /v1/sessions/{id} returns actions
- ✅ CORS configured untuk Apps Script origin

---

## 🎯 Sub-Fase 1.8: Testing & Validation (8 jam)

**Status**: ⬜ Not Started  
**Files**:
- `tests/test_backends.py` (~200 LOC)
- `tests/test_api_endpoints.py` (~150 LOC)
- `tests/test_action_executor.gs` (~100 LOC)

### Tasks:
- [ ] Create `tests/` directory structure
- [ ] Unit tests untuk `PlanOnlyBackend`:
  - [ ] Test all 44 methods return valid dict
  - [ ] Test `_validate_range()`
  - [ ] Test dependency cycle detection
- [ ] Integration tests:
  - [ ] POST /v1/plan → returns actions
  - [ ] Apps Script → Backend → Execute
- [ ] Mock LLM responses
- [ ] Apps Script tests (manual testing):
  - [ ] `executeWrite()`
  - [ ] `executeCreateChart()`
  - [ ] `executeSort()`
- [ ] Run coverage: `pytest --cov=agent tests/`

**Acceptance Criteria**:
- ✅ Test coverage >80%
- ✅ All tests passing
- ✅ Manual E2E test: User input → Execute → Success

---

## 📦 Deliverables (End of Fase 1)

### Backend:
- ✅ `base_backend.py` (abstract interface)
- ✅ `plan_only_backend.py` (44 methods, return YAML)
- ✅ `excel_backend.py` (refactored dari xwAPI)
- ✅ `__init__.py` (BackendFactory)

### Apps Script:
- ✅ `Code.gs` (API client + menu)
- ✅ `ActionExecutor.gs` (44 execute methods)
- ✅ `Sidebar.html` (UI + preview)

### API:
- ✅ `main.py` (FastAPI app)
- ✅ `routes.py` (POST /v1/plan, GET /sessions, POST /respond)
- ✅ `schemas.py` (Pydantic models)
- ✅ `middleware.py` (auth + rate limiting)

### Tests:
- ✅ `test_backends.py` (unit tests)
- ✅ `test_api_endpoints.py` (integration tests)
- ✅ Coverage report >80%

### Config:
- ✅ `config.yaml` updated: `backend_mode: 'plan_only'`

---

## 🚀 Next Steps (After Fase 1)

1. **Fase 2**: Gemini LLM Integration
   - Replace mock LLM dengan real Gemini API
   - Fallback ke OpenAI/Anthropic
   - Prompt engineering

2. **Fase 3**: Security & Production
   - HMAC signature validation
   - Production rate limiting
   - Error handling + logging
   - Docker deployment

3. **Fase 4**: Advanced Features
   - Workflow templates (YAML)
   - Undo/revision history
   - Multi-language support
   - Performance optimization

---

## 📝 Notes

- **No duplicate files**: Jika buat file baru, hapus yang lama (contoh: xwAPI.py → excel_backend.py)
- **Modular**: Max 200-300 LOC per file
- **Clean code**: No redundansi, no dead code
- **Testing first**: Write tests sebelum/bersamaan dengan implementation
- **Documentation**: Docstrings untuk semua public methods

---

**Status Updated**: 2024  
**Next Update**: Setelah Sub-Fase 1.1 selesai