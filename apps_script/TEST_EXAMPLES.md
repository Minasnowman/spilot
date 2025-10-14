# SheetCopilot Apps Script - Test Examples

## Manual Testing Action Packages

These are example action packages you can use to test the ActionExecutor directly.

---

## How to Test

### Method 1: Via Backend API

1. Open sidebar in Google Sheets
2. Type instruction
3. Wait for action preview
4. Click "✓ Execute"

### Method 2: Manual Execution (Apps Script Console)

```javascript
// 1. Open Apps Script editor (Extensions → Apps Script)
// 2. Open Execution log (View → Logs)
// 3. Run this function:

function testActionExecution() {
  const actionPackage = {
    "version": "1.0",
    "actions": [
      {
        "id": "action_001",
        "name": "write_range",
        "args": {
          "range": "A1",
          "value": "Test"
        },
        "deps": []
      }
    ]
  };
  
  const executor = new ActionExecutor(SpreadsheetApp.getActiveSpreadsheet());
  const result = executor.executePackage(actionPackage);
  Logger.log(JSON.stringify(result, null, 2));
}
```

---

## Test Cases

### 1. Data Operations

#### Test 1.1: Write Single Cell
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_001",
      "name": "write_range",
      "args": {
        "range": "A1",
        "value": "Hello World"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Cell A1 contains "Hello World"

---

#### Test 1.2: Write Range (2D Array)
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_002",
      "name": "write_range",
      "args": {
        "range": "A1:B2",
        "value": [
          ["Name", "Score"],
          ["Alice", 95]
        ]
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- A1: "Name", B1: "Score"
- A2: "Alice", B2: 95

---

#### Test 1.3: Read Range
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_003",
      "name": "read_range",
      "args": {
        "range": "A1:B5"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
```json
{
  "success": true,
  "values": [[...], [...], ...],
  "rows": 5,
  "columns": 2
}
```

---

#### Test 1.4: Copy & Paste
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_004",
      "name": "copy_paste",
      "args": {
        "source": "A1:B2",
        "destination": "D1:E2"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Content from A1:B2 copied to D1:E2

---

#### Test 1.5: Auto Fill Series
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_005",
      "name": "write_range",
      "args": {
        "range": "A1",
        "value": 1
      },
      "deps": []
    },
    {
      "id": "action_006",
      "name": "auto_fill",
      "args": {
        "source": "A1",
        "destination": "A1:A10"
      },
      "deps": ["action_005"]
    }
  ]
}
```

**Expected Result:**
- A1:A10 filled with series: 1, 2, 3, ..., 10

---

### 2. Sheet Management

#### Test 2.1: Create Sheet
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_007",
      "name": "create_sheet",
      "args": {
        "sheetName": "TestSheet"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- New sheet "TestSheet" created

---

#### Test 2.2: Rename Sheet
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_008",
      "name": "rename_sheet",
      "args": {
        "oldName": "TestSheet",
        "newName": "Data"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Sheet "TestSheet" renamed to "Data"

---

#### Test 2.3: Get Sheet Names
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_009",
      "name": "get_sheet_names",
      "args": {},
      "deps": []
    }
  ]
}
```

**Expected Result:**
```json
{
  "success": true,
  "names": ["Sheet1", "Data", "TestSheet"],
  "count": 3
}
```

---

### 3. Formatting

#### Test 3.1: Set Format (Bold + Color)
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_010",
      "name": "write_range",
      "args": {
        "range": "A1",
        "value": "Important"
      },
      "deps": []
    },
    {
      "id": "action_011",
      "name": "set_format",
      "args": {
        "source": "A1",
        "bold": true,
        "color": "red",
        "fontSize": 14
      },
      "deps": ["action_010"]
    }
  ]
}
```

**Expected Result:**
- A1 contains "Important" in bold red text, 14pt

---

#### Test 3.2: Merge Cells
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_012",
      "name": "write_range",
      "args": {
        "range": "A1",
        "value": "Merged Header"
      },
      "deps": []
    },
    {
      "id": "action_013",
      "name": "set_cell_merge",
      "args": {
        "source": "A1:D1",
        "mergeType": "merge"
      },
      "deps": ["action_012"]
    }
  ]
}
```

**Expected Result:**
- A1:D1 merged with "Merged Header"

---

#### Test 3.3: Set Border
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_014",
      "name": "set_border",
      "args": {
        "range": "A1:C3",
        "top": true,
        "bottom": true,
        "left": true,
        "right": true,
        "color": "black",
        "style": "solid"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Black solid border around A1:C3

---

#### Test 3.4: Freeze Panes
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_015",
      "name": "freeze_panes",
      "args": {
        "source": "A2"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Row 1 frozen (header row stays visible when scrolling)

---

### 4. Analysis

#### Test 4.1: Sort Range
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_016",
      "name": "sort_range",
      "args": {
        "source": "A2:C10",
        "key1": "A",
        "order": "asc"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Range A2:C10 sorted by column A (ascending)

---

#### Test 4.2: Find & Replace
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_017",
      "name": "replace_all",
      "args": {
        "range": "A1:Z100",
        "findText": "old_value",
        "replaceText": "new_value"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- All occurrences of "old_value" replaced with "new_value"

---

#### Test 4.3: Count If
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_018",
      "name": "count_if",
      "args": {
        "range": "B2:B100",
        "criteria": ">50"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
```json
{
  "success": true,
  "count": 15
}
```

---

### 5. Charts

#### Test 5.1: Create Chart
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_019",
      "name": "create_chart",
      "args": {
        "source": "A1:B10",
        "chartType": "Line",
        "chartName": "SalesChart"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Line chart created from data in A1:B10

---

### 6. Complex Multi-Action Test

#### Test 6.1: Create Dashboard
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_020",
      "name": "create_sheet",
      "args": {
        "sheetName": "Dashboard"
      },
      "deps": []
    },
    {
      "id": "action_021",
      "name": "switch_sheet",
      "args": {
        "sheetName": "Dashboard"
      },
      "deps": ["action_020"]
    },
    {
      "id": "action_022",
      "name": "write_range",
      "args": {
        "range": "Dashboard!A1",
        "value": "Sales Dashboard"
      },
      "deps": ["action_021"]
    },
    {
      "id": "action_023",
      "name": "set_format",
      "args": {
        "source": "Dashboard!A1",
        "bold": true,
        "fontSize": 18,
        "color": "blue"
      },
      "deps": ["action_022"]
    },
    {
      "id": "action_024",
      "name": "freeze_panes",
      "args": {
        "source": "Dashboard!A2"
      },
      "deps": ["action_023"]
    }
  ],
  "safety": {
    "requiresConfirmation": false
  }
}
```

**Expected Result:**
1. Sheet "Dashboard" created
2. Sheet switched to Dashboard
3. A1 contains "Sales Dashboard"
4. A1 formatted: bold, 18pt, blue
5. Row 1 frozen

---

## Error Handling Tests

### Test E1: Invalid Sheet Name
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_error_01",
      "name": "delete_sheet",
      "args": {
        "sheetName": "NonExistentSheet"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Error caught
- User-friendly message: "Sheet not found: NonExistentSheet"
- No crash

---

### Test E2: Invalid Range
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_error_02",
      "name": "write_range",
      "args": {
        "range": "XYZ999999",
        "value": "Test"
      },
      "deps": []
    }
  ]
}
```

**Expected Result:**
- Error caught
- Message: "Invalid range notation"
- No crash

---

## Performance Tests

### Test P1: Batch Write (100 cells)
```javascript
function testBatchWrite() {
  const actions = [];
  for (let i = 1; i <= 100; i++) {
    actions.push({
      id: `action_${i}`,
      name: 'write_range',
      args: {
        range: `A${i}`,
        value: i
      },
      deps: []
    });
  }
  
  const actionPackage = {
    version: '1.0',
    actions: actions
  };
  
  const startTime = new Date().getTime();
  const executor = new ActionExecutor(SpreadsheetApp.getActiveSpreadsheet());
  const result = executor.executePackage(actionPackage);
  const endTime = new Date().getTime();
  
  Logger.log(`Executed ${actions.length} actions in ${endTime - startTime}ms`);
  Logger.log(`Average: ${(endTime - startTime) / actions.length}ms per action`);
}
```

**Expected Result:**
- All 100 cells filled
- Total time < 20s
- Average < 200ms per action

---

## Safety Tests

### Test S1: Destructive Operation Requires Confirmation
```json
{
  "version": "1.0",
  "actions": [
    {
      "id": "action_safe_01",
      "name": "delete_sheet",
      "args": {
        "sheetName": "Important Data"
      },
      "deps": []
    }
  ],
  "safety": {
    "requiresConfirmation": true,
    "potentialDestructiveOps": ["delete_sheet"]
  }
}
```

**Expected Result:**
- Confirmation dialog appears
- User can cancel
- Only executes if confirmed

---

## Integration Test Script

```javascript
/**
 * Run all basic tests
 */
function runAllTests() {
  const tests = [
    testWriteRead,
    testSheetManagement,
    testFormatting,
    testAnalysis,
    testCharts
  ];
  
  const results = [];
  
  tests.forEach(test => {
    try {
      const result = test();
      results.push({ test: test.name, passed: true, result });
      Logger.log(`✓ ${test.name} passed`);
    } catch (error) {
      results.push({ test: test.name, passed: false, error: error.message });
      Logger.log(`✗ ${test.name} failed: ${error.message}`);
    }
  });
  
  const passed = results.filter(r => r.passed).length;
  const total = results.length;
  
  Logger.log(`\n========== TEST RESULTS ==========`);
  Logger.log(`Passed: ${passed}/${total} (${(passed/total*100).toFixed(1)}%)`);
  
  return results;
}

function testWriteRead() {
  const executor = new ActionExecutor(SpreadsheetApp.getActiveSpreadsheet());
  
  // Write
  executor.executeAction({
    id: 'test_write',
    name: 'write_range',
    args: { range: 'A1', value: 'TestValue' }
  });
  
  // Read
  const result = executor.executeAction({
    id: 'test_read',
    name: 'read_range',
    args: { range: 'A1' }
  });
  
  if (result.values[0][0] !== 'TestValue') {
    throw new Error('Write/Read mismatch');
  }
  
  return 'Write/Read working correctly';
}

function testSheetManagement() {
  const executor = new ActionExecutor(SpreadsheetApp.getActiveSpreadsheet());
  
  // Create
  executor.executeAction({
    id: 'test_create',
    name: 'create_sheet',
    args: { sheetName: 'TestAutoSheet' }
  });
  
  // Rename
  executor.executeAction({
    id: 'test_rename',
    name: 'rename_sheet',
    args: { oldName: 'TestAutoSheet', newName: 'RenamedSheet' }
  });
  
  // Delete
  executor.executeAction({
    id: 'test_delete',
    name: 'delete_sheet',
    args: { sheetName: 'RenamedSheet' }
  });
  
  return 'Sheet management working correctly';
}

// Add more test functions...
```

---

## Usage in Sidebar

To use these tests via the sidebar UI, type natural language instructions:

### Example Instructions

1. **"Write 'Hello' to cell A1"**
   → Generates `write_range` action

2. **"Create a new sheet called 'Data' and write the headers 'Name', 'Age', 'Score' in row 1"**
   → Generates `create_sheet` + `write_range` actions

3. **"Sort the range A2:C100 by column B in descending order"**
   → Generates `sort_range` action

4. **"Make the header row (A1:E1) bold with blue background"**
   → Generates `set_format` action

5. **"Find all cells containing 'TODO' and replace with 'DONE'"**
   → Generates `replace_all` action

6. **"Create a line chart from data in A1:B20"**
   → Generates `create_chart` action

---

## Debugging

### View Execution Logs

```javascript
// Apps Script Editor → View → Logs

// Example log output:
[20-01-21 10:30:15:123] Executing: executeWriteRange with args: {"range":"A1","value":"Hello"}
[20-01-21 10:30:15:234] ✓ executeWriteRange successful
[20-01-21 10:30:15:345] Executing: executeSetFormat with args: {"source":"A1","bold":true}
[20-01-21 10:30:15:456] ✓ executeSetFormat successful
```

### Common Issues

1. **Method not found**: Check action name spelling (snake_case)
2. **Permission error**: Re-authorize via `onOpen()`
3. **Timeout**: Large operations may exceed time limit
4. **Invalid range**: Check A1 notation syntax

---

**Status**: ✅ Ready for Testing
**Last Updated**: 2025-01-XX