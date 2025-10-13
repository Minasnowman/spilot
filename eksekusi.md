# Eksekusi: Google Sheets Add-on Architecture (YAML-First)

## 🎯 Tujuan
Membangun Google Sheets Add-on dengan UI sidebar yang memungkinkan user memberikan instruksi natural language dan AI (Gemini) mengeksekusi operasi spreadsheet secara otomatis.

---

## 🏗️ Arsitektur Hybrid (Plan-Only Default)

### **Komponen Utama**

```
┌─────────────────────────────────────────────────────┐
│         Google Sheets Add-on (Frontend)             │
│  ┌─────────────────────────────────────────────┐   │
│  │  Sidebar UI (HTML/CSS/JS)                   │   │
│  │  - Input instruksi user                     │   │
│  │  - Chat history display                     │   │
│  │  - Preview actions + confirmation button    │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓ UrlFetchApp                  │
│  ┌─────────────────────────────────────────────┐   │
│  │  Apps Script Server (Code.gs)               │   │
│  │  - API client untuk backend planner         │   │
│  │  - ActionExecutor: eksekusi YAML actions    │   │
│  │  - Error handling + logging                 │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
                      ↓ HTTPS
┌─────────────────────────────────────────────────────┐
│      Backend Planner (Python FastAPI)               │
│  ┌─────────────────────────────────────────────┐   │
│  │  API Endpoints                              │   │
│  │  - POST /v1/plan                            │   │
│  │  - GET /v1/sessions/{id}                    │   │
│  │  - POST /v1/respond                         │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  Backend Selector                           │   │
│  │  - plan_only (default): return YAML actions │   │
│  │  - google: gspread (optional, direct exec)  │   │
│  │  - excel: xlwings (legacy, Windows only)    │   │
│  └─────────────────────────────────────────────┘   │
│                      ↓                              │
│  ┌─────────────────────────────────────────────┐   │
│  │  LLM Orchestrator                           │   │
│  │  - Primary: Google Gemini API               │   │
│  │  - Fallback: OpenAI, Anthropic              │   │
│  │  - Prompt engineering + few-shot examples   │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 🔄 Alur Kerja (Workflow)

### **Skenario: User mengetik "Buat chart dari data A1:C10"**

```
1. User Input (Sidebar UI)
   ↓
2. Apps Script → POST /v1/plan
   {
     "instruction": "Buat chart dari data A1:C10",
     "spreadsheetId": "1abc...",
     "sheetContext": { "activeSheet": "Sheet1", "range": "A1:C10" }
   }
   ↓
3. Backend Planner (plan_only mode)
   - LLM (Gemini) analisis instruksi
   - Generate YAML actions package
   - Return SessionResponse dengan actions
   ↓
4. Apps Script Receive Response
   {
     "sessionId": "sess_123",
     "status": "completed",
     "actions": {
       "version": "1.0",
       "actions": [
         {
           "id": "action_1",
           "name": "create_chart",
           "args": {
             "range": "Sheet1!A1:C10",
             "chartType": "Column",
             "position": "E2"
           }
         }
       ],
       "safety": {
         "requiresConfirmation": false
       }
     }
   }
   ↓
5. Apps Script ActionExecutor
   - Parse YAML actions
   - Preview di UI (optional)
   - Execute via SpreadsheetApp:
     * var sheet = SpreadsheetApp.getActiveSheet();
     * var chart = sheet.newChart()
                      .setChartType(Charts.ChartType.COLUMN)
                      .addRange(sheet.getRange("A1:C10"))
                      .setPosition(2, 5, 0, 0)
                      .build();
     * sheet.insertChart(chart);
   ↓
6. Update UI
   - Show success message
   - Update chat history
```

---

## 📋 API Contract (YAML-First)

### **Endpoints**

#### **POST /v1/plan**
**Request:**
```yaml
PlanRequest:
  instruction: string          # "Sort data by column A ascending"
  spreadsheetId: string        # Google Sheets ID
  sheetContext: object         # { activeSheet, selectedRange, ... }
  locale: string               # "id-ID"
  timezone: string             # "Asia/Jakarta"
```

**Response:**
```yaml
PlanResponse:
  sessionId: string            # "sess_abc123"
  status: string               # "pending" | "processing" | "completed"
  message: string              # Optional status message
```

#### **GET /v1/sessions/{id}**
**Response:**
```yaml
SessionResponse:
  sessionId: string
  status: string               # "completed" | "needs_clarification" | "failed"
  actions: ActionPackage       # YAML actions (jika completed)
  clarificationQuestion: string # Jika needs_clarification
  error: { code, message }     # Jika failed
```

#### **POST /v1/respond**
**Request:**
```yaml
RespondRequest:
  sessionId: string
  answer: string               # Jawaban user untuk klarifikasi
```

---

## 🧩 Action Package Schema

```yaml
ActionPackage:
  version: "1.0"
  schemaVersion: "1.0"
  actions:
    - id: "action_1"
      name: "write_range"        # snake_case per Python PEP 8
      args:
        range: "Sheet1!A1"
        value: "Hello World"
      deps: []                   # Dependency ke action ID lain
    - id: "action_2"
      name: "set_format"
      args:
        range: "Sheet1!A1"
        bold: true
        fontSize: 14
      deps: ["action_1"]         # Harus eksekusi setelah action_1
  safety:
    requiresConfirmation: true
    potentialDestructiveOps: ["delete_range", "clear_range"]
```

**44 Operations dari API_document.yaml (snake_case):**
- Data: write_range, read_range, copy_paste, cut_paste, auto_fill, delete_range
- Sheet Management: create_sheet, delete_sheet, rename_sheet, switch_sheet
- Formatting: set_format, set_data_type, merge_cells, freeze_panes, set_border
- Analysis: sort_range, filter_range, remove_duplicate, find, replace
- Charts: create_chart, set_chart_type, add_trendline, delete_chart
- PivotTables: create_pivot_table, add_pivot_field, set_pivot_filter
- dan lainnya...

---

## 🔐 Security & Safety

### **Authentication**
```yaml
Headers:
  X-Api-Key: "your_api_key_here"           # Simple API key
  X-Signature: "hmac_sha256_signature"     # HMAC validation
  X-Timestamp: "1640000000"                # Prevent replay attack
```

### **Rate Limiting**
- 60 requests / minute per API key
- 1000 requests / hour per user

### **Safety Guardrails**
1. **Destructive Operations**: Require confirmation
   - delete_sheet, clear_range, replace_all
2. **Preview Mode**: Show actions sebelum execute
3. **Undo Support**: Via Google Sheets revision history
4. **Input Sanitization**: Validate semua user input
5. **Origin Allowlist**: Hanya Apps Script server yang boleh akses

---

## 🛠️ Implementasi: Fase 1 (Priority)

### **1. PlanOnlyBackend (Python)**
**File:** `agent/backends/plan_only_backend.py` (~250 LOC)

```python
from agent.backends.base_backend import BaseBackend
from typing import Dict, List, Any

class PlanOnlyBackend(BaseBackend):
    """
    Backend yang TIDAK eksekusi operasi spreadsheet.
    Hanya return YAML actions untuk dieksekusi oleh Apps Script.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
    def write_range(self, range: str, value: Any) -> Dict:
        """Return YAML action, tidak eksekusi"""
        return {
            "id": self._generate_id(),
            "name": "write_range",
            "args": {"range": range, "value": value}
        }
    
    def create_chart(self, range: str, chartType: str, **kwargs) -> Dict:
        """Return YAML action untuk create_chart"""
        return {
            "id": self._generate_id(),
            "name": "create_chart",
            "args": {"range": range, "chartType": chartType, **kwargs}
        }
    
    # ... 42 methods lainnya ...
    
    def _generate_id(self) -> str:
        """Generate unique action ID"""
        import uuid
        return f"action_{uuid.uuid4().hex[:8]}"
```

**Key Points:**
- Semua method return dict (YAML action format)
- TIDAK ada eksekusi langsung (no gspread, no xlwings)
- Dependency tracking via `deps` field
- Validation schema before return

---

### **2. Apps Script ActionExecutor**
**File:** `apps_script/ActionExecutor.gs` (~300 LOC)

```javascript
/**
 * Eksekutor YAML actions ke SpreadsheetApp API
 */
class ActionExecutor {
  constructor(spreadsheet) {
    this.spreadsheet = spreadsheet || SpreadsheetApp.getActiveSpreadsheet();
    this.executedActions = {};
  }
  
  /**
   * Execute action package dengan dependency resolution
   */
  executePackage(actionPackage) {
    try {
      // Safety check
      if (actionPackage.safety && actionPackage.safety.requiresConfirmation) {
        const confirmed = this.showConfirmationDialog(actionPackage);
        if (!confirmed) return { success: false, reason: 'User cancelled' };
      }
      
      // Sort actions by dependency
      const sortedActions = this.resolveDependencies(actionPackage.actions);
      
      // Execute each action
      const results = [];
      for (const action of sortedActions) {
        const result = this.executeAction(action);
        results.push(result);
        this.executedActions[action.id] = result;
      }
      
      return { success: true, results };
    } catch (error) {
      Logger.log('ExecutionError: ' + error.message);
      return { success: false, error: error.message };
    }
  }
  
  /**
   * Execute single action berdasarkan name
   */
  executeAction(action) {
    // Convert snake_case to PascalCase: write_range → WriteRange → executeWriteRange
    const pascalCase = action.name.split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join('');
    const methodName = 'execute' + pascalCase; // e.g., "executeWriteRange"
    
    if (typeof this[methodName] === 'function') {
      return this[methodName](action.args);
    } else {
      throw new Error('Unsupported action: ' + action.name);
    }
  }
  
  /**
   * Execute write_range action
   */
  executeWriteRange(args) {
    const sheet = this.spreadsheet.getSheetByName(this.extractSheetName(args.range));
    const range = sheet.getRange(this.extractA1Notation(args.range));
    range.setValue(args.value);
    return { success: true, range: args.range };
  }
  
  /**
   * Execute create_chart action
   */
  executeCreateChart(args) {
    const sheet = this.spreadsheet.getSheetByName(this.extractSheetName(args.range));
    const dataRange = sheet.getRange(this.extractA1Notation(args.range));
    
    const chartType = this.mapChartType(args.chartType);
    const chart = sheet.newChart()
      .setChartType(chartType)
      .addRange(dataRange)
      .setPosition(args.position.row || 2, args.position.col || 5, 0, 0)
      .build();
    
    sheet.insertChart(chart);
    return { success: true, chartId: chart.getChartId() };
  }
  
  /**
   * Execute sort_range action
   */
  executeSortRange(args) {
    const sheet = this.spreadsheet.getSheetByName(this.extractSheetName(args.range));
    const range = sheet.getRange(this.extractA1Notation(args.range));
    const ascending = args.order !== 'descending';
    range.sort({ column: args.columnIndex, ascending });
    return { success: true };
  }
  
  // ... 41 execute methods lainnya ...
  
  /**
   * Resolve dependencies antar actions
   */
  resolveDependencies(actions) {
    const graph = new Map();
    const sorted = [];
    const visited = new Set();
    
    // Build dependency graph
    actions.forEach(action => {
      graph.set(action.id, { action, deps: action.deps || [] });
    });
    
    // Topological sort (DFS)
    const visit = (id) => {
      if (visited.has(id)) return;
      visited.add(id);
      const node = graph.get(id);
      node.deps.forEach(depId => visit(depId));
      sorted.push(node.action);
    };
    
    actions.forEach(action => visit(action.id));
    return sorted;
  }
  
  /**
   * Extract sheet name dari range notation
   */
  extractSheetName(range) {
    return range.includes('!') ? range.split('!')[0] : 'Sheet1';
  }
  
  extractA1Notation(range) {
    return range.includes('!') ? range.split('!')[1] : range;
  }
  
  mapChartType(type) {
    const mapping = {
      'Column': Charts.ChartType.COLUMN,
      'Bar': Charts.ChartType.BAR,
      'Line': Charts.ChartType.LINE,
      'Pie': Charts.ChartType.PIE,
      'Scatter': Charts.ChartType.SCATTER
    };
    return mapping[type] || Charts.ChartType.COLUMN;
  }
}
```

---

### **3. Sidebar UI**
**File:** `apps_script/Sidebar.html` (~200 LOC)

```html
<!DOCTYPE html>
<html>
<head>
  <base target="_top">
  <style>
    body { font-family: 'Google Sans', Arial, sans-serif; padding: 16px; }
    #chat-history { height: 400px; overflow-y: auto; border: 1px solid #ddd; padding: 12px; margin-bottom: 16px; }
    .message { margin-bottom: 12px; padding: 8px; border-radius: 8px; }
    .user { background-color: #e3f2fd; text-align: right; }
    .assistant { background-color: #f5f5f5; }
    #input-area { display: flex; gap: 8px; }
    #user-input { flex: 1; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
    #send-btn { padding: 8px 16px; background-color: #1a73e8; color: white; border: none; border-radius: 4px; cursor: pointer; }
    #preview-area { border: 1px solid #ffa000; background-color: #fff3e0; padding: 12px; margin-top: 16px; display: none; }
    .action-item { background: white; padding: 8px; margin: 4px 0; border-left: 3px solid #1a73e8; }
  </style>
</head>
<body>
  <h2>🤖 SheetCopilot</h2>
  
  <div id="chat-history"></div>
  
  <div id="input-area">
    <input type="text" id="user-input" placeholder="Ketik instruksi Anda..." onkeypress="handleKeyPress(event)">
    <button id="send-btn" onclick="sendMessage()">Send</button>
  </div>
  
  <div id="preview-area">
    <h3>⚠️ Preview Actions</h3>
    <div id="actions-list"></div>
    <button onclick="confirmExecution()" style="background: #0f9d58;">✓ Execute</button>
    <button onclick="cancelExecution()" style="background: #d93025;">✗ Cancel</button>
  </div>
  
  <script>
    let currentSession = null;
    
    function sendMessage() {
      const input = document.getElementById('user-input');
      const instruction = input.value.trim();
      if (!instruction) return;
      
      appendMessage('user', instruction);
      input.value = '';
      
      // Call Apps Script server
      google.script.run
        .withSuccessHandler(handlePlanResponse)
        .withFailureHandler(handleError)
        .planInstruction(instruction);
    }
    
    function handlePlanResponse(response) {
      if (response.status === 'completed' && response.actions) {
        currentSession = response;
        showPreview(response.actions);
      } else if (response.status === 'needs_clarification') {
        appendMessage('assistant', response.clarificationQuestion);
      } else {
        appendMessage('assistant', 'Perencanaan selesai!');
      }
    }
    
    function showPreview(actionPackage) {
      const previewArea = document.getElementById('preview-area');
      const actionsList = document.getElementById('actions-list');
      
      actionsList.innerHTML = actionPackage.actions.map(action => 
        `<div class="action-item">
          <strong>${action.name}</strong><br>
          <code>${JSON.stringify(action.args, null, 2)}</code>
        </div>`
      ).join('');
      
      previewArea.style.display = 'block';
    }
    
    function confirmExecution() {
      google.script.run
        .withSuccessHandler(handleExecutionResult)
        .executeActions(currentSession.actions);
      
      document.getElementById('preview-area').style.display = 'none';
    }
    
    function handleExecutionResult(result) {
      if (result.success) {
        appendMessage('assistant', '✅ Eksekusi berhasil!');
      } else {
        appendMessage('assistant', '❌ Error: ' + result.error);
      }
    }
    
    function appendMessage(role, content) {
      const chatHistory = document.getElementById('chat-history');
      const messageDiv = document.createElement('div');
      messageDiv.className = 'message ' + role;
      messageDiv.textContent = content;
      chatHistory.appendChild(messageDiv);
      chatHistory.scrollTop = chatHistory.scrollHeight;
    }
    
    function handleKeyPress(event) {
      if (event.key === 'Enter') sendMessage();
    }
    
    function handleError(error) {
      appendMessage('assistant', '❌ Error: ' + error.message);
    }
  </script>
</body>
</html>
```

---

## 📦 File Structure (Post-Implementation)

```
SheetCopilot-main/
├── agent/
│   ├── backends/
│   │   ├── __init__.py                  # Backend factory
│   │   ├── base_backend.py              # Abstract class (44 methods)
│   │   ├── plan_only_backend.py         # ⭐ PRIORITY: Return YAML
│   │   ├── google_backend.py            # Optional: Direct gspread
│   │   └── excel_backend.py             # Legacy: xlwings
│   ├── api/
│   │   ├── main.py                      # FastAPI app
│   │   ├── routes.py                    # /v1/plan, /sessions, /respond
│   │   ├── schemas.py                   # Pydantic models
│   │   └── middleware.py                # Auth, rate limiting
│   └── config/
│       ├── config.yaml                  # backend_mode: plan_only
│       └── API_document.yaml            # 44 operations spec
├── apps_script/
│   ├── Code.gs                          # Main: onOpen, API client
│   ├── ActionExecutor.gs                # ⭐ PRIORITY: Execute YAML
│   └── Sidebar.html                     # UI
├── docs/
│   └── api_contract.yaml                # OpenAPI spec
└── tests/
    ├── test_plan_only_backend.py
    └── test_action_executor.gs          # Apps Script unit tests
```

---

## 🚀 Next Steps (Actionable)

### **Sprint 1: Backend Foundation (40 jam)**
1. ✅ Edit `config.yaml`: `backend_mode: 'plan_only'`
2. ✅ Create `base_backend.py` (abstract class)
3. ✅ Implement `plan_only_backend.py` (44 methods return YAML)
4. ✅ Create `/v1/plan` endpoint (FastAPI)
5. ✅ Test: Mock LLM responses

### **Sprint 2: Apps Script Executor (32 jam)**
1. ✅ Create `ActionExecutor.gs` (44 execute methods)
2. ✅ Create `Sidebar.html` (UI + preview)
3. ✅ Create `Code.gs` (API client + onOpen)
4. ✅ Test: Execute sample YAML actions
5. ✅ Deploy: clasp push to test project

### **Sprint 3: Integration & Security (24 jam)**
1. ✅ HMAC signature validation
2. ✅ Rate limiting middleware
3. ✅ Error handling + logging
4. ✅ E2E test: User input → Plan → Execute
5. ✅ Documentation + demo video

---

## 📚 References

- **Google Sheets API**: https://developers.google.com/sheets/api
- **Apps Script SpreadsheetApp**: https://developers.google.com/apps-script/reference/spreadsheet
- **Gemini API**: https://ai.google.dev/docs
- **API_document.yaml**: Lihat `agent/config/API_document.yaml` untuk 44 operations

---

**Status**: ✅ Ready for implementation  
**Priority**: Fase 1 - PlanOnlyBackend + ActionExecutor  
**Timeline**: 96 jam (~3 sprint @ 32 jam/sprint)