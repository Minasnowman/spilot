# SheetCopilot Apps Script Add-on

## Overview

This is the Google Sheets Add-on component of SheetCopilot - an AI-powered assistant for automating spreadsheet tasks.

**Components:**
- `Code.gs` - Main entry point (API communication, menu integration)
- `ActionExecutor.gs` - Executes actions via SpreadsheetApp API (44+ methods)
- `Sidebar.html` - Chat UI interface

---

## 🎯 Features

### ✅ Implemented (44+ methods)

#### Data Operations (12)
- `write_range` - Write value to cell/range
- `read_range` - Read values from range
- `copy_paste` - Copy range to another location
- `cut_paste` - Cut and paste range
- `auto_fill` - Auto-fill series
- `delete_range` - Delete cells with shift
- `get_value` - Get single cell value
- `get_row_count` - Count rows in range
- `get_column_count` - Count columns in range
- `get_used_range` - Get data region
- `clear_range` - Clear cell contents
- `fill_down` - Fill down from first cell

#### Sheet Management (6)
- `create_sheet` - Create new sheet
- `delete_sheet` - Delete sheet
- `rename_sheet` - Rename sheet
- `switch_sheet` - Switch active sheet
- `get_sheet_names` - Get all sheet names
- `copy_sheet` - Duplicate sheet

#### Formatting (10)
- `set_format` - Bold, italic, colors, alignment
- `set_data_type` - Number formats (date, currency, etc.)
- `merge_cells` / `unmerge_cells` - Cell merging
- `freeze_panes` / `unfreeze_panes` - Freeze rows/columns
- `set_border` - Cell borders with color/style
- `set_column_width` / `set_row_height` - Resize
- `auto_fit_columns` - Auto-resize columns

#### Analysis (8)
- `sort_range` - Sort by column
- `filter_range` - Apply filters
- `remove_duplicate` - Remove duplicate rows
- `find` / `find_all` - Search text
- `replace` / `replace_all` - Replace text
- `count_if` - Count cells matching criteria

#### Charts (4)
- `create_chart` - Create charts (column, line, pie, bar)
- `set_chart_type` - Change chart type
- `add_trendline` - Add trendline (stub)
- `delete_chart` - Remove chart

#### Pivot Tables (1)
- `create_pivot_table` - Create pivot (basic stub)

#### Additional Operations (12)
- Hyperlink management
- Row/column insertion
- Filter management
- Move rows/columns
- Conditional formatting
- Data validation
- Cell protection/locking

---

## 🚀 Deployment Guide

### Prerequisites
1. **Backend API** running and accessible (see `/agent/api/`)
2. **API Key** for authentication
3. **Google account** with Apps Script access

### Step 1: Setup Apps Script Project

1. **Open your Google Sheet**
   - Go to https://sheets.google.com
   - Create a new spreadsheet or open existing one

2. **Open Apps Script Editor**
   - Click `Extensions` → `Apps Script`
   - This opens the script editor

3. **Create Files**
   - Delete default `Code.gs` content
   - Create 3 files:
     - `Code.gs` (copy from this repo)
     - `ActionExecutor.gs` (copy from this repo)
     - `Sidebar.html` (copy from this repo)

### Step 2: Configure Backend URL

1. **Edit `Code.gs`** (lines 7-12):

```javascript
const CONFIG = {
  BACKEND_URL: 'https://your-backend-url.com',  // ⬅️ CHANGE THIS
  API_KEY: 'your-api-key-here',                 // ⬅️ CHANGE THIS
  SIDEBAR_TITLE: 'SheetCopilot Assistant',
  MENU_TITLE: 'SheetCopilot'
};
```

**Backend URL Examples:**
- Local: `http://localhost:8000` (for testing)
- Cloud Run: `https://sheetcopilot-api-xyz.run.app`
- Railway: `https://sheetcopilot-production.up.railway.app`

### Step 3: Deploy

#### Option A: Test from Script Editor (Development)

1. **Save all files** (Ctrl+S or Cmd+S)
2. **Run `onOpen`** manually from toolbar
3. **Authorize permissions**:
   - Click "Review Permissions"
   - Choose your Google account
   - Click "Advanced" → "Go to [Project Name] (unsafe)"
   - Click "Allow"
4. **Refresh your spreadsheet**
5. You should see **"SheetCopilot"** menu appear

#### Option B: Deploy as Add-on (Production)

1. **In Apps Script editor**, click `Deploy` → `New deployment`
2. **Select type**: "Add-on"
3. **Configure**:
   - Name: SheetCopilot
   - Description: AI assistant for Google Sheets
   - Version: v1.0
4. **Deploy**
5. **Install** on your Google account

### Step 4: Test Connection

1. Open your Google Sheet
2. Click **SheetCopilot** → **🤖 Open Assistant**
3. Sidebar should open
4. Test backend connection:
   ```javascript
   // In Apps Script console
   testBackendConnection()
   ```

Expected output:
```json
{
  "success": true,
  "status": "Backend is healthy"
}
```

---

## 🧪 Testing

### Manual Testing

1. **Open Sidebar**:
   ```
   SheetCopilot → 🤖 Open Assistant
   ```

2. **Try simple instruction**:
   ```
   Write "Hello World" to cell A1
   ```

3. **Expected flow**:
   - Message sent to backend
   - Backend returns action package
   - Preview shown in sidebar
   - Click "✓ Execute"
   - Cell A1 should contain "Hello World"

### Debug Logging

View logs in Apps Script editor:
- `View` → `Logs` (Ctrl+Enter)

Example log output:
```
[20-01-21 10:30:15:123] Plan request successful. SessionID: sess_abc123
[20-01-21 10:30:16:456] Executing: executeWriteRange with args: {"range":"A1","value":"Hello World"}
```

### Common Issues

#### 1. Backend connection failed
```
Error: Backend error: Failed to fetch
```
**Solution**: Check BACKEND_URL is correct and accessible

#### 2. CORS error
```
Access to fetch has been blocked by CORS policy
```
**Solution**: Backend must allow Apps Script origin in CORS middleware

#### 3. Authorization error
```
Error: Exception: You do not have permission
```
**Solution**: Re-authorize via `onOpen()` function

---

## 📋 API Integration

### Request Flow

```
User Input
    ↓
Sidebar.html (JavaScript)
    ↓
Code.gs → planInstruction(instruction)
    ↓
POST /v1/plan {instruction, spreadsheetId, ...}
    ↓
Backend LLM generates actions
    ↓
GET /v1/sessions/{id} (polling)
    ↓
ActionPackage returned
    ↓
Sidebar shows preview
    ↓
User clicks "Execute"
    ↓
ActionExecutor.executePackage(actionPackage)
    ↓
SpreadsheetApp API calls
    ↓
Sheet updated ✅
```

### Action Package Format

```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_001",
      "name": "write_range",
      "args": {
        "range": "Sheet1!A1",
        "value": "Hello"
      },
      "deps": []
    },
    {
      "id": "action_002",
      "name": "set_format",
      "args": {
        "source": "Sheet1!A1",
        "bold": true,
        "color": "red"
      },
      "deps": ["action_001"]
    }
  ],
  "safety": {
    "requiresConfirmation": true
  }
}
```

### Method Name Mapping

Backend uses **snake_case**, Apps Script uses **executePascalCase**:

| Backend Action | Apps Script Method |
|----------------|-------------------|
| `write_range` | `executeWriteRange()` |
| `create_sheet` | `executeCreateSheet()` |
| `sort_range` | `executeSortRange()` |
| `find_all` | `executeFindAll()` |

**Auto-conversion** handled in `executeAction()` method.

---

## 🔒 Security

### API Authentication

1. **API Key** (X-Api-Key header)
   ```javascript
   headers: {
     'X-Api-Key': CONFIG.API_KEY
   }
   ```

2. **HMAC Signature** (optional, for production)
   ```javascript
   headers: {
     'X-Api-Key': CONFIG.API_KEY,
     'X-Signature': hmac_sha256(payload + timestamp, secret),
     'X-Timestamp': timestamp
   }
   ```

### Permissions

Apps Script requires these scopes:
- `https://www.googleapis.com/auth/spreadsheets` - Read/write sheets
- `https://www.googleapis.com/auth/script.container.ui` - Show sidebar

### Safety Features

1. **Confirmation Dialog** - For destructive operations
2. **Action Preview** - Show actions before execution
3. **Error Handling** - Try-catch on all operations
4. **Logging** - All actions logged to history

---

## 🛠️ Development

### Using clasp (CLI)

Install Google Apps Script CLI:
```bash
npm install -g @google/clasp
```

**Login**:
```bash
clasp login
```

**Clone project**:
```bash
clasp clone <script-id>
```

**Push changes**:
```bash
clasp push
```

**Pull updates**:
```bash
clasp pull
```

**Open in editor**:
```bash
clasp open
```

### Local Development

1. Edit files locally
2. Push to Apps Script: `clasp push`
3. Refresh spreadsheet
4. Test changes

---

## 📊 Monitoring

### Action History

View recent actions:
```
SheetCopilot → 📋 View Action History
```

Stored in **Document Properties** (last 50 actions).

### Performance

Typical latencies:
- **API call**: 200-500ms
- **LLM generation**: 2-5s
- **Action execution**: 50-200ms per action
- **Total flow**: 3-10s

---

## 📝 Changelog

### v1.0.0 (2025-01-XX)
- ✅ Initial release
- ✅ 44+ spreadsheet operations
- ✅ Chat UI interface
- ✅ Action preview & confirmation
- ✅ Backend integration
- ✅ Error handling & logging

---

## 🤝 Contributing

To add new action methods:

1. **Add to backend** (`agent/backends/base_backend.py`)
2. **Implement in Apps Script** (`ActionExecutor.gs`):
   ```javascript
   executeYourNewMethod(args) {
     const sheet = this._getSheet(args.range);
     // ... implementation
     return { success: true, result: data };
   }
   ```
3. **Test** with sample action package
4. **Update documentation**

---

## 📞 Support

- **Backend Issues**: See `/agent/api/README.md`
- **Action Errors**: Check Apps Script logs
- **API Errors**: Check backend logs

---

## 📄 License

Same as parent project (SheetCopilot)

---

**Status**: ✅ Phase 3 Complete - Ready for deployment
**Last Updated**: 2025-01-XX