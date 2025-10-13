# Fase 0 - Sub-task 0.2: Action Schema Definition

**Status:** Ready for Implementation  
**Dependencies:** Fase 0 approval ✅  
**Goal:** Define comprehensive action schema untuk komunikasi Backend ↔ Apps Script

---

## Tujuan

Membuat spesifikasi lengkap untuk semua "action types" yang bisa dihasilkan oleh backend dan dieksekusi oleh Apps Script. Ini adalah **kontrak API** antara planner (Python) dan executor (JavaScript).

---

## Prinsip Desain

1. **Self-documenting:** Setiap action harus jelas tanpa dokumentasi eksternal
2. **Idempotent:** Action bisa dijalankan ulang dengan hasil sama
3. **Atomic:** Satu action = satu operasi terkecil
4. **Composable:** Action kompleks = kombinasi action sederhana
5. **Error-safe:** Validasi di kedua sisi (backend & Apps Script)
6. **Extensible:** Mudah tambah action type baru tanpa breaking changes

---

## Base Action Schema

### Struktur Universal

```typescript
interface Action {
  id: string;              // Unique identifier (UUID atau sequential)
  type: string;            // Action type (e.g., "Write", "CreateSheet")
  args: Record<string, any>; // Arguments specific to action type
  deps: string[];          // List of action IDs yang harus selesai dulu
  metadata?: {
    description?: string;   // Human-readable description
    estimatedDuration?: number; // In milliseconds
    destructive?: boolean;  // Apakah operasi ini berbahaya?
    requiresConfirmation?: boolean;
  };
}
```

### Contoh Konkret

```json
{
  "id": "act_001",
  "type": "CreateSheet",
  "args": {
    "name": "Summary Report"
  },
  "deps": [],
  "metadata": {
    "description": "Create a new sheet named 'Summary Report'",
    "estimatedDuration": 500,
    "destructive": false
  }
}
```

---

## Action Types - Category: Sheet Management

### 1. CreateSheet

**Purpose:** Membuat sheet baru dalam spreadsheet

**Args:**
```typescript
{
  name: string;          // Nama sheet (unique)
  position?: number;     // Index posisi (0-based), default: akhir
  tabColor?: string;     // Hex color (e.g., "#FF0000")
}
```

**Apps Script Implementation:**
```javascript
function executeCreateSheet(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.insertSheet(args.name, args.position);
  if (args.tabColor) {
    sheet.setTabColor(args.tabColor);
  }
  return { sheetId: sheet.getSheetId(), name: sheet.getName() };
}
```

**Error Cases:**
- Sheet name already exists → Error
- Invalid position → Default to end
- Invalid color → Ignore color

---

### 2. DeleteSheet

**Purpose:** Menghapus sheet dari spreadsheet

**Args:**
```typescript
{
  name: string;          // Nama sheet yang akan dihapus
}
```

**Metadata:** `destructive: true, requiresConfirmation: true`

**Apps Script Implementation:**
```javascript
function executeDeleteSheet(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.name);
  if (!sheet) throw new Error(`Sheet '${args.name}' not found`);
  if (ss.getSheets().length === 1) {
    throw new Error('Cannot delete the last sheet');
  }
  ss.deleteSheet(sheet);
  return { deleted: args.name };
}
```

---

### 3. RenameSheet

**Purpose:** Mengganti nama sheet

**Args:**
```typescript
{
  oldName: string;       // Nama sheet saat ini
  newName: string;       // Nama baru
}
```

**Apps Script Implementation:**
```javascript
function executeRenameSheet(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.oldName);
  if (!sheet) throw new Error(`Sheet '${args.oldName}' not found`);
  sheet.setName(args.newName);
  return { renamed: args.newName };
}
```

---

## Action Types - Category: Data Operations

### 4. Write

**Purpose:** Menulis nilai ke cell atau range

**Args:**
```typescript
{
  sheet: string;         // Nama sheet
  range: string;         // A1 notation (e.g., "A1", "B2:D5")
  value: any | any[][];  // Single value atau 2D array
}
```

**Apps Script Implementation:**
```javascript
function executeWrite(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  if (!sheet) throw new Error(`Sheet '${args.sheet}' not found`);
  
  const range = sheet.getRange(args.range);
  
  if (Array.isArray(args.value)) {
    range.setValues(args.value);
  } else {
    range.setValue(args.value);
  }
  
  return { written: args.range };
}
```

**Example:**
```json
{
  "id": "act_002",
  "type": "Write",
  "args": {
    "sheet": "Data",
    "range": "A1:B2",
    "value": [
      ["Name", "Age"],
      ["Alice", 30]
    ]
  }
}
```

---

### 5. Read

**Purpose:** Membaca nilai dari range (untuk context gathering)

**Args:**
```typescript
{
  sheet: string;
  range: string;
}
```

**Apps Script Implementation:**
```javascript
function executeRead(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  if (!sheet) throw new Error(`Sheet '${args.sheet}' not found`);
  
  const range = sheet.getRange(args.range);
  const values = range.getValues();
  
  return { values: values };
}
```

**Note:** Ini mungkin tidak perlu sebagai "action", karena context gathering bisa dilakukan di awal sebelum planning.

---

### 6. Clear

**Purpose:** Menghapus konten dari range

**Args:**
```typescript
{
  sheet: string;
  range: string;
  clearContent?: boolean;    // Default: true
  clearFormat?: boolean;     // Default: false
  clearDataValidation?: boolean; // Default: false
}
```

**Metadata:** `destructive: true`

**Apps Script Implementation:**
```javascript
function executeClear(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  const range = sheet.getRange(args.range);
  
  if (args.clearContent !== false) range.clearContent();
  if (args.clearFormat) range.clearFormat();
  if (args.clearDataValidation) range.clearDataValidations();
  
  return { cleared: args.range };
}
```

---

### 7. SetFormula

**Purpose:** Set formula ke cell atau range

**Args:**
```typescript
{
  sheet: string;
  range: string;
  formula: string;       // Formula string (e.g., "=SUM(A1:A10)")
}
```

**Apps Script Implementation:**
```javascript
function executeSetFormula(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  const range = sheet.getRange(args.range);
  
  range.setFormula(args.formula);
  
  return { formulaSet: args.range };
}
```

---

### 8. AutoFill

**Purpose:** Auto-fill pattern dari source ke destination

**Args:**
```typescript
{
  sheet: string;
  sourceRange: string;    // e.g., "A1"
  targetRange: string;    // e.g., "A1:A10"
}
```

**Apps Script Implementation:**
```javascript
function executeAutoFill(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  
  const source = sheet.getRange(args.sourceRange);
  const target = sheet.getRange(args.targetRange);
  
  source.autoFill(target, SpreadsheetApp.AutoFillSeries.DEFAULT_SERIES);
  
  return { filled: args.targetRange };
}
```

---

## Action Types - Category: Formatting

### 9. SetFormat

**Purpose:** Apply formatting ke range

**Args:**
```typescript
{
  sheet: string;
  range: string;
  format: {
    fontFamily?: string;
    fontSize?: number;
    fontColor?: string;      // Hex color
    backgroundColor?: string; // Hex color
    bold?: boolean;
    italic?: boolean;
    underline?: boolean;
    horizontalAlignment?: "left" | "center" | "right";
    verticalAlignment?: "top" | "middle" | "bottom";
    wrapStrategy?: "overflow" | "clip" | "wrap";
    numberFormat?: string;   // e.g., "0.00", "$#,##0.00"
  };
}
```

**Apps Script Implementation:**
```javascript
function executeSetFormat(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  const range = sheet.getRange(args.range);
  const fmt = args.format;
  
  if (fmt.fontFamily) range.setFontFamily(fmt.fontFamily);
  if (fmt.fontSize) range.setFontSize(fmt.fontSize);
  if (fmt.fontColor) range.setFontColor(fmt.fontColor);
  if (fmt.backgroundColor) range.setBackground(fmt.backgroundColor);
  if (fmt.bold !== undefined) range.setFontWeight(fmt.bold ? "bold" : "normal");
  if (fmt.italic !== undefined) range.setFontStyle(fmt.italic ? "italic" : "normal");
  if (fmt.horizontalAlignment) range.setHorizontalAlignment(fmt.horizontalAlignment);
  if (fmt.verticalAlignment) range.setVerticalAlignment(fmt.verticalAlignment);
  if (fmt.numberFormat) range.setNumberFormat(fmt.numberFormat);
  
  return { formatted: args.range };
}
```

---

### 10. SetBorder

**Purpose:** Set border untuk range

**Args:**
```typescript
{
  sheet: string;
  range: string;
  border: {
    top?: boolean;
    bottom?: boolean;
    left?: boolean;
    right?: boolean;
    vertical?: boolean;    // Internal vertical borders
    horizontal?: boolean;  // Internal horizontal borders
    color?: string;        // Hex color
    style?: "solid" | "dashed" | "dotted";
  };
}
```

---

## Action Types - Category: Charts

### 11. CreateChart

**Purpose:** Membuat chart baru

**Args:**
```typescript
{
  sheet: string;              // Sheet tempat chart ditaruh
  chartType: "COLUMN" | "BAR" | "LINE" | "PIE" | "SCATTER" | "AREA";
  dataRange: string;          // Range data (e.g., "A1:B10")
  title?: string;
  position?: {
    anchorColumn: number;     // Column index (1-based)
    anchorRow: number;        // Row index (1-based)
    offsetX?: number;
    offsetY?: number;
  };
  options?: {
    width?: number;
    height?: number;
    legend?: "top" | "bottom" | "left" | "right" | "none";
    hAxisTitle?: string;
    vAxisTitle?: string;
  };
}
```

**Apps Script Implementation:**
```javascript
function executeCreateChart(args) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(args.sheet);
  const dataRange = sheet.getRange(args.dataRange);
  
  let chartBuilder = sheet.newChart()
    .setChartType(Charts.ChartType[args.chartType])
    .addRange(dataRange);
  
  if (args.title) chartBuilder.setOption('title', args.title);
  if (args.position) {
    chartBuilder.setPosition(
      args.position.anchorRow, 
      args.position.anchorColumn,
      args.position.offsetX || 0,
      args.position.offsetY || 0
    );
  }
  
  // Apply options...
  const chart = chartBuilder.build();
  sheet.insertChart(chart);
  
  return { chartCreated: true };
}
```

---

## Action Types - Category: Data Manipulation

### 12. Sort

**Purpose:** Sort range berdasarkan column

**Args:**
```typescript
{
  sheet: string;
  range: string;
  sortColumn: number;        // 1-based column index
  ascending?: boolean;       // Default: true
}
```

---

### 13. Filter

**Purpose:** Apply filter ke range

**Args:**
```typescript
{
  sheet: string;
  range: string;
  criteria: {
    column: number;          // 1-based
    condition: "equals" | "contains" | "greaterThan" | "lessThan";
    value: any;
  }[];
}
```

---

## Validation Rules

### Backend (Python) Validation

```python
def validate_action(action: dict) -> tuple[bool, str]:
    """Validate action before adding to plan."""
    
    # Required fields
    if 'type' not in action:
        return False, "Action type is required"
    
    if 'args' not in action:
        return False, "Action args are required"
    
    # Type-specific validation
    if action['type'] == 'Write':
        if 'sheet' not in action['args'] or 'range' not in action['args']:
            return False, "Write action requires 'sheet' and 'range'"
        if 'value' not in action['args']:
            return False, "Write action requires 'value'"
    
    # ... other validations
    
    return True, ""
```

### Apps Script Validation

```javascript
function validateAction(action) {
  if (!action.type) {
    throw new Error('Action type is required');
  }
  
  if (!SUPPORTED_ACTION_TYPES.includes(action.type)) {
    throw new Error(`Unsupported action type: ${action.type}`);
  }
  
  // Type-specific validation...
}
```

---

## Action Plan Response Format

```json
{
  "version": "1.0",
  "schemaVersion": "1.0",
  "sessionId": "sess_abc123",
  "status": "completed",
  "actions": [
    { /* action 1 */ },
    { /* action 2 */ }
  ],
  "metadata": {
    "totalActions": 2,
    "estimatedDuration": 1500,
    "destructiveActions": ["act_005"],
    "requiresConfirmation": false
  }
}
```

---

## Next Steps

1. **Implementasi:** Buat `action_schema.py` di backend dengan validation
2. **Testing:** Unit test untuk setiap action type validation
3. **Documentation:** Generate API docs dari schema
4. **Apps Script:** Implement executor untuk minimal 5 action types untuk POC

---

**Document Version:** 1.0  
**Created:** 2025-10-11  
**Status:** Ready for Implementation
