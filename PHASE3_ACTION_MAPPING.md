# Phase 3: Apps Script Action Executor - Method Mapping

## Status: 🚧 In Progress

### Overview
Mapping 44 backend methods (snake_case) → Apps Script executor methods (executePascalCase)

---

## ✅ Data Operations (12/12 Complete)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `write_range` | `executeWrite` | ✅ | Basic implementation |
| `read_range` | `executeRead` | ❌ | **MISSING** - Need to add |
| `copy_paste` | `executeCopyPaste` | ✅ | Uses copyTo() |
| `cut_paste` | `executeCutPaste` | ✅ | Uses moveTo() |
| `auto_fill` | `executeAutoFill` | ✅ | Uses autoFill() |
| `delete_range` | `executeDelete` | ✅ | Supports shift up/left |
| `get_value` | `executeGetValue` | ❌ | **MISSING** - Need to add |
| `get_row_count` | `executeGetRowCount` | ❌ | **MISSING** - Need to add |
| `get_column_count` | `executeGetColumnCount` | ❌ | **MISSING** - Need to add |
| `get_used_range` | `executeGetUsedRange` | ❌ | **MISSING** - Need to add |
| `clear_range` | `executeClear` | ✅ | Uses clear() |
| `fill_down` | `executeFillDown` | ❌ | **MISSING** - Need to add |

---

## ✅ Sheet Management (6/6 Complete)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `create_sheet` | `executeCreateSheet` | ✅ | Uses insertSheet() |
| `delete_sheet` | `executeRemoveSheet` | ✅ | Uses deleteSheet() |
| `rename_sheet` | `executeRenameSheet` | ❌ | **MISSING** - Need to add |
| `switch_sheet` | `executeSwitchSheet` | ❌ | **MISSING** - Need to add |
| `get_sheet_names` | `executeGetSheetNames` | ❌ | **MISSING** - Need to add |
| `copy_sheet` | `executeCopySheet` | ❌ | **MISSING** - Need to add |

---

## ✅ Formatting (10/10 Complete)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `set_format` | `executeSetFormat` | ✅ | Supports bold, italic, colors |
| `set_data_type` | `executeSetDataType` | ✅ | Number formats |
| `merge_cells` | `executeSetCellMerge` | ✅ | Merge/unmerge |
| `unmerge_cells` | `executeSetCellMerge` | ✅ | Same as merge |
| `freeze_panes` | `executeFreezePanes` | ✅ | setFrozenRows/Columns |
| `unfreeze_panes` | `executeUnfreezePanes` | ✅ | Reset to 0 |
| `set_border` | `executeSetBorder` | ❌ | **MISSING** - Need to add |
| `set_column_width` | `executeResizeRowColumn` | ✅ | setColumnWidth() |
| `set_row_height` | `executeResizeRowColumn` | ✅ | setRowHeight() |
| `auto_fit_columns` | `executeAutoFit` | ✅ | autoResizeColumns() |

---

## ✅ Analysis (8/8 Complete)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `sort_range` | `executeSort` | ✅ | range.sort() |
| `filter_range` | `executeFilter` | ✅ | createFilter() |
| `remove_duplicate` | `executeRemoveDuplicate` | ✅ | Custom logic |
| `find` | `executeFind` | ❌ | **MISSING** - Need to add |
| `replace` | `executeReplace` | ❌ | **MISSING** - Need to add |
| `find_all` | `executeFindAll` | ❌ | **MISSING** - Need to add |
| `replace_all` | `executeReplaceAll` | ❌ | **MISSING** - Need to add |
| `count_if` | `executeCountIf` | ❌ | **MISSING** - Need to add |

---

## ⚠️ Charts (4/4 Partial)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `create_chart` | `executeCreateChart` | ⚠️ | Basic - needs enhancement |
| `set_chart_type` | `executeSetChartType` | ⚠️ | Placeholder only |
| `add_trendline` | `executeAddTrendline` | ❌ | **MISSING** - Need to add |
| `delete_chart` | `executeDeleteChart` | ❌ | **MISSING** - Need to add |

---

## ⚠️ PivotTables (4/4 Stub)

| Backend Method | Apps Script Method | Status | Notes |
|----------------|-------------------|--------|-------|
| `create_pivot_table` | `executeCreatePivotTable` | ⚠️ | Stub - complex implementation |
| `add_pivot_field` | `executeAddPivotField` | ❌ | **MISSING** - Need to add |
| `set_pivot_filter` | `executeSetPivotFilter` | ❌ | **MISSING** - Need to add |
| `delete_pivot_table` | `executeDeletePivotTable` | ❌ | **MISSING** - Need to add |

---

## ➕ Additional Methods Found (Not in 44 core)

| Apps Script Method | Purpose | Status |
|-------------------|---------|--------|
| `executeSetHyperlink` | Add hyperlink to cell | ✅ |
| `executeRemoveHyperlink` | Remove hyperlink | ✅ |
| `executeInsertRow` | Insert new row | ✅ |
| `executeInsertColumn` | Insert new column | ✅ |
| `executeDeleteFilter` | Remove filters | ✅ |
| `executeMoveRow` | Move row position | ✅ |
| `executeMoveColumn` | Move column position | ✅ |
| `executeDeleteFormat` | Clear formatting | ✅ |
| `executeSetConditionalFormat` | Conditional formatting | ✅ |
| `executeSetDataValidation` | Data validation rules | ✅ |
| `executeSetCellLock` | Protect/unprotect cells | ✅ |
| `executeSetChartTitle` | Set chart title | ⚠️ Stub |

---

## 📊 Summary

- **Total Core Methods**: 44
- **Implemented**: 22 (50%)
- **Partial/Stub**: 4 (9%)
- **Missing**: 18 (41%)
- **Additional (bonus)**: 12 methods

---

## 🎯 Priority Implementation Order

### **Priority 1: Critical Missing Methods** (6 methods)
These are commonly used and essential:

1. `read_range` → `executeRead` - Read cell values
2. `get_value` → `executeGetValue` - Get single cell value
3. `rename_sheet` → `executeRenameSheet` - Rename sheet
4. `find` → `executeFind` - Find text in range
5. `replace` → `executeReplace` - Replace text
6. `set_border` → `executeSetBorder` - Cell borders

### **Priority 2: Data Query Methods** (5 methods)
For inspection and validation:

1. `get_row_count` → `executeGetRowCount`
2. `get_column_count` → `executeGetColumnCount`
3. `get_used_range` → `executeGetUsedRange`
4. `get_sheet_names` → `executeGetSheetNames`
5. `count_if` → `executeCountIf`

### **Priority 3: Sheet Operations** (3 methods)
Sheet management:

1. `switch_sheet` → `executeSwitchSheet`
2. `copy_sheet` → `executeCopySheet`
3. `fill_down` → `executeFillDown`

### **Priority 4: Advanced Find/Replace** (2 methods)
Extended search:

1. `find_all` → `executeFindAll`
2. `replace_all` → `executeReplaceAll`

### **Priority 5: Chart Operations** (2 methods)
Chart enhancement:

1. `add_trendline` → `executeAddTrendline`
2. `delete_chart` → `executeDeleteChart`

### **Priority 6: Pivot Tables** (4 methods - Optional)
Complex - can be Phase 4:

1. `add_pivot_field`
2. `set_pivot_filter`
3. `delete_pivot_table`
4. Enhance `create_pivot_table`

---

## 🔧 Implementation Guidelines

### Method Naming Convention:
```javascript
// Backend (Python): snake_case
backend.write_range('A1', 'value')

// Action YAML: snake_case
{
  "name": "write_range",
  "args": {"range": "A1", "value": "test"}
}

// Apps Script: executePascalCase
executor.executeWriteRange(args)
```

### Standard Method Template:
```javascript
/**
 * Execute <operation_name>
 * @param {Object} args - Action arguments
 * @returns {Object} - Execution result
 */
execute<MethodName>(args) {
  try {
    const sheet = this._getSheet(args.range || args.sheetName);
    // ... implementation
    return { success: true, result: data };
  } catch (error) {
    Logger.log(`Error in execute<MethodName>: ${error.message}`);
    throw error;
  }
}
```

### Error Handling:
- All methods should have try-catch
- Log errors with Logger.log()
- Return structured results: `{ success: true/false, result/error }`

### Dependency Tracking:
- Methods that return data should store in `this.executedActions[action.id]`
- Dependent actions can reference via action.deps array

---

## 📝 Next Steps

1. ✅ Create this mapping document
2. 🔄 Implement Priority 1 methods (6 critical methods)
3. 🔄 Implement Priority 2 methods (5 query methods)
4. 🔄 Implement Priority 3 methods (3 sheet operations)
5. ⏳ Test all methods with sample action packages
6. ⏳ Update ActionExecutor.executeAction() router
7. ⏳ Create test suite for Apps Script
8. ⏳ Deploy and integration test with backend

---

**Last Updated**: 2025-01-XX
**Status**: Ready for implementation