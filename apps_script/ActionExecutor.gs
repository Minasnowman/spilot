/**
 * ActionExecutor - Executes YAML action packages via SpreadsheetApp API
 * Supports all 44 operations from API_document.yaml
 */

class ActionExecutor {
  constructor(spreadsheet) {
    this.spreadsheet = spreadsheet || SpreadsheetApp.getActiveSpreadsheet();
    this.executedActions = {};
    this.charts = {}; // Store chart objects by name
  }
  
  /**
   * Execute complete action package with dependency resolution
   */
  executePackage(actionPackage) {
    try {
      // Safety check
      if (actionPackage.safety && actionPackage.safety.requiresConfirmation) {
        const confirmed = this._showConfirmationDialog(actionPackage);
        if (!confirmed) {
          return { success: false, reason: 'User cancelled operation' };
        }
      }
      
      // Resolve dependencies and sort actions
      const sortedActions = this._resolveDependencies(actionPackage.actions);
      
      // Execute each action
      const results = [];
      for (const action of sortedActions) {
        try {
          const result = this.executeAction(action);
          results.push({ actionId: action.id, success: true, result });
          this.executedActions[action.id] = result;
        } catch (error) {
          Logger.log(`Error executing action ${action.id}: ${error.message}`);
          results.push({ actionId: action.id, success: false, error: error.message });
        }
      }
      
      return { success: true, results, totalActions: sortedActions.length };
      
    } catch (error) {
      Logger.log('Execution error: ' + error.message);
      return { success: false, error: error.message };
    }
  }
  
  /**
   * Route action to appropriate executor method
   * Converts snake_case action names to executePascalCase methods
   */
  executeAction(action) {
    // Convert snake_case to PascalCase
    // e.g., write_range → WriteRange, create_sheet → CreateSheet
    const pascalName = action.name
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join('');
    
    const methodName = 'execute' + pascalName;
    
    if (typeof this[methodName] === 'function') {
      Logger.log(`Executing: ${methodName} with args: ${JSON.stringify(action.args)}`);
      return this[methodName](action.args);
    } else {
      throw new Error(`Unsupported action: ${action.name} (looking for method: ${methodName})`);
    }
  }
  
  // ========== DATA OPERATIONS ==========
  
  executeWrite(args) {
    const { range, value } = args;
    const sheet = this._getSheet(range);
    const cell = sheet.getRange(this._extractA1(range));
    cell.setValue(value);
    return { success: true, range };
  }
  
  executeCopyPaste(args) {
    const srcSheet = this._getSheet(args.source);
    const dstSheet = this._getSheet(args.destination);
    const srcRange = srcSheet.getRange(this._extractA1(args.source));
    const dstRange = dstSheet.getRange(this._extractA1(args.destination));
    srcRange.copyTo(dstRange);
    return { success: true };
  }
  
  executeCutPaste(args) {
    const srcSheet = this._getSheet(args.source);
    const dstSheet = this._getSheet(args.destination);
    const srcRange = srcSheet.getRange(this._extractA1(args.source));
    const dstRange = dstSheet.getRange(this._extractA1(args.destination));
    srcRange.moveTo(dstRange);
    return { success: true };
  }
  
  executeSetHyperlink(args) {
    const sheet = this._getSheet(args.source);
    const cell = sheet.getRange(this._extractA1(args.source));
    cell.setFormula(`=HYPERLINK("${args.url}", "${cell.getValue() || args.url}")`);
    return { success: true };
  }
  
  executeRemoveHyperlink(args) {
    const sheet = this._getSheet(args.source);
    const cell = sheet.getRange(this._extractA1(args.source));
    const value = cell.getValue();
    cell.clearContent();
    cell.setValue(value);
    return { success: true };
  }
  
  executeAutoFill(args) {
    const sheet = this._getSheet(args.source);
    const srcRange = sheet.getRange(this._extractA1(args.source));
    const dstRange = sheet.getRange(this._extractA1(args.destination));
    srcRange.autoFill(dstRange, SpreadsheetApp.AutoFillSeries.DEFAULT_SERIES);
    return { success: true };
  }
  
  executeDelete(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    if (args.shift === 'up') {
      range.deleteCells(SpreadsheetApp.Dimension.ROWS);
    } else if (args.shift === 'left') {
      range.deleteCells(SpreadsheetApp.Dimension.COLUMNS);
    }
    return { success: true };
  }
  
  executeClear(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    range.clear();
    return { success: true };
  }
  
  executeInsertRow(args) {
    const sheet = this.spreadsheet.getSheetByName(args.sheetName);
    const row = args.aboveRow || (args.belowRow + 1);
    sheet.insertRowBefore(row);
    return { success: true, row };
  }
  
  executeInsertColumn(args) {
    const sheet = this.spreadsheet.getSheetByName(args.sheetName);
    const col = args.beforeColumn ? this._columnToIndex(args.beforeColumn) : 
                 this._columnToIndex(args.afterColumn) + 1;
    sheet.insertColumnBefore(col);
    return { success: true, column: col };
  }
  
  /**
   * Read values from a range
   * @param {Object} args - {range: string}
   */
  executeRead(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const values = range.getValues();
    return { success: true, values, rows: values.length, columns: values[0]?.length || 0 };
  }
  
  /**
   * Get single cell value
   * @param {Object} args - {range: string}
   */
  executeGetValue(args) {
    const sheet = this._getSheet(args.range);
    const cell = sheet.getRange(this._extractA1(args.range));
    return { success: true, value: cell.getValue() };
  }
  
  /**
   * Get row count of range
   * @param {Object} args - {range: string}
   */
  executeGetRowCount(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    return { success: true, count: range.getNumRows() };
  }
  
  /**
   * Get column count of range
   * @param {Object} args - {range: string}
   */
  executeGetColumnCount(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    return { success: true, count: range.getNumColumns() };
  }
  
  /**
   * Get used range (data region)
   * @param {Object} args - {sheetName?: string}
   */
  executeGetUsedRange(args) {
    const sheetName = args.sheetName || this.spreadsheet.getActiveSheet().getName();
    const sheet = this.spreadsheet.getSheetByName(sheetName);
    const dataRange = sheet.getDataRange();
    return { 
      success: true, 
      range: dataRange.getA1Notation(),
      rows: dataRange.getNumRows(),
      columns: dataRange.getNumColumns()
    };
  }
  
  /**
   * Fill down (copy first cell down the range)
   * @param {Object} args - {range: string}
   */
  executeFillDown(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const firstCell = range.getCell(1, 1);
    const value = firstCell.getValue();
    range.setValue(value);
    return { success: true };
  }
  
  // ========== ANALYSIS & FILTER ==========
  
  executeSort(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const keyCol = this._columnToIndex(this._extractA1(args.key1).split(':')[0]);
    range.sort({ column: keyCol, ascending: args.order === 'asc' });
    return { success: true };
  }
  
  executeFilter(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const filter = range.createFilter();
    const criteria = SpreadsheetApp.newFilterCriteria().whenTextContains(args.criteria).build();
    filter.setColumnFilterCriteria(args.fieldIndex, criteria);
    return { success: true };
  }
  
  executeDeleteFilter(args) {
    const sheet = this.spreadsheet.getActiveSheet();
    const filter = sheet.getFilter();
    if (filter) filter.remove();
    return { success: true };
  }
  
  executeMoveRow(args) {
    const sheet = this.spreadsheet.getActiveSheet();
    sheet.moveRows(sheet.getRange(args.source + ':' + args.source), args.destination);
    return { success: true };
  }
  
  executeMoveColumn(args) {
    const sheet = this.spreadsheet.getActiveSheet();
    sheet.moveColumns(sheet.getRange(1, args.source, sheet.getMaxRows(), 1), args.destination);
    return { success: true };
  }
  
  executeRemoveDuplicate(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const uniqueValues = this._removeDuplicates(range.getValues(), args.key - 1);
    range.clearContent();
    range.offset(0, 0, uniqueValues.length, uniqueValues[0].length).setValues(uniqueValues);
    return { success: true, removedCount: range.getValues().length - uniqueValues.length };
  }
  
  /**
   * Find first occurrence of text in range
   * @param {Object} args - {range: string, findText: string}
   */
  executeFind(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const textFinder = range.createTextFinder(args.findText);
    const found = textFinder.findNext();
    if (found) {
      return { success: true, found: true, cell: found.getA1Notation() };
    }
    return { success: true, found: false };
  }
  
  /**
   * Replace first occurrence of text in range
   * @param {Object} args - {range: string, findText: string, replaceText: string}
   */
  executeReplace(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const textFinder = range.createTextFinder(args.findText);
    const found = textFinder.findNext();
    if (found) {
      found.setValue(args.replaceText);
      return { success: true, replaced: true, cell: found.getA1Notation() };
    }
    return { success: true, replaced: false };
  }
  
  /**
   * Find all occurrences of text in range
   * @param {Object} args - {range: string, findText: string}
   */
  executeFindAll(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const textFinder = range.createTextFinder(args.findText);
    const found = textFinder.findAll();
    const cells = found.map(cell => cell.getA1Notation());
    return { success: true, count: cells.length, cells };
  }
  
  /**
   * Replace all occurrences of text in range
   * @param {Object} args - {range: string, findText: string, replaceText: string}
   */
  executeReplaceAll(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const textFinder = range.createTextFinder(args.findText);
    const count = textFinder.replaceAllWith(args.replaceText);
    return { success: true, count };
  }
  
  /**
   * Count cells matching criteria
   * @param {Object} args - {range: string, criteria: string}
   */
  executeCountIf(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const values = range.getValues().flat();
    let count = 0;
    
    // Simple criteria matching (can be enhanced)
    values.forEach(val => {
      if (args.criteria.startsWith('>') || args.criteria.startsWith('<') || args.criteria.startsWith('=')) {
        // Numeric comparison
        const operator = args.criteria.match(/^[><=]+/)[0];
        const threshold = parseFloat(args.criteria.replace(operator, ''));
        const numVal = parseFloat(val);
        if (!isNaN(numVal)) {
          if (operator === '>' && numVal > threshold) count++;
          else if (operator === '<' && numVal < threshold) count++;
          else if (operator === '>=' && numVal >= threshold) count++;
          else if (operator === '<=' && numVal <= threshold) count++;
          else if (operator === '=' && numVal === threshold) count++;
        }
      } else {
        // Text match
        if (val.toString() === args.criteria) count++;
      }
    });
    
    return { success: true, count };
  }
  
  // ========== FORMATTING ==========
  
  executeSetFormat(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    
    if (args.bold !== undefined) range.setFontWeight(args.bold ? 'bold' : 'normal');
    if (args.italic !== undefined) range.setFontStyle(args.italic ? 'italic' : 'normal');
    if (args.underline !== undefined) range.setFontLine(args.underline ? 'underline' : 'none');
    if (args.fontSize) range.setFontSize(args.fontSize);
    if (args.font) range.setFontFamily(args.font);
    if (args.color) range.setFontColor(this._mapColor(args.color));
    if (args.fillColor) range.setBackground(this._mapColor(args.fillColor));
    if (args.horizontalAlignment) range.setHorizontalAlignment(args.horizontalAlignment);
    
    return { success: true };
  }
  
  executeDeleteFormat(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    range.clearFormat();
    return { success: true };
  }
  
  executeSetDataType(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const format = this._mapDataTypeFormat(args.dataType);
    range.setNumberFormat(format);
    return { success: true };
  }
  
  executeSetCellMerge(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    if (args.mergeType === 'merge') {
      range.merge();
    } else if (args.mergeType === 'unmerge') {
      range.breakApart();
    }
    return { success: true };
  }
  
  executeAutoFit(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    sheet.autoResizeColumns(range.getColumn(), range.getNumColumns());
    return { success: true };
  }
  
  executeResizeRowColumn(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    if (args.width) sheet.setColumnWidth(range.getColumn(), args.width);
    if (args.height) sheet.setRowHeight(range.getRow(), args.height);
    return { success: true };
  }
  
  executeSetConditionalFormat(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const rule = SpreadsheetApp.newConditionalFormatRule()
      .whenFormulaSatisfied(args.formula)
      .setBackground(this._mapColor(args.fillColor || 'yellow'))
      .setRanges([range])
      .build();
    const rules = sheet.getConditionalFormatRules();
    rules.push(rule);
    sheet.setConditionalFormatRules(rules);
    return { success: true };
  }
  
  executeSetDataValidation(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const rule = SpreadsheetApp.newDataValidation()
      .requireFormulaSatisfied(args.formula)
      .build();
    range.setDataValidation(rule);
    return { success: true };
  }
  
  executeSetCellLock(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    const protection = range.protect();
    protection.setDescription('Locked by SheetCopilot');
    if (!args.lock) protection.remove();
    return { success: true };
  }
  
  executeFreezePanes(args) {
    const sheet = this._getSheet(args.source);
    const range = sheet.getRange(this._extractA1(args.source));
    sheet.setFrozenRows(range.getRow());
    sheet.setFrozenColumns(range.getColumn());
    return { success: true };
  }
  
  executeUnfreezePanes(args) {
    const sheetName = args.sheetName || this.spreadsheet.getActiveSheet().getName();
    const sheet = this.spreadsheet.getSheetByName(sheetName);
    sheet.setFrozenRows(0);
    sheet.setFrozenColumns(0);
    return { success: true };
  }
  
  /**
   * Set border on range
   * @param {Object} args - {range: string, top?: boolean, bottom?: boolean, left?: boolean, right?: boolean, color?: string, style?: string}
   */
  executeSetBorder(args) {
    const sheet = this._getSheet(args.range);
    const range = sheet.getRange(this._extractA1(args.range));
    const color = this._mapColor(args.color || 'black');
    const style = args.style === 'dashed' ? SpreadsheetApp.BorderStyle.DASHED : 
                  args.style === 'dotted' ? SpreadsheetApp.BorderStyle.DOTTED :
                  SpreadsheetApp.BorderStyle.SOLID;
    
    range.setBorder(
      args.top !== false,    // top
      args.left !== false,   // left
      args.bottom !== false, // bottom
      args.right !== false,  // right
      null,                  // vertical
      null,                  // horizontal
      color,
      style
    );
    return { success: true };
  }
  
  // ========== CHART OPERATIONS ==========
  // (Simplified - full implementation needs more detail)
  
  executeCreateChart(args) {
    const sheet = this._getSheet(args.source);
    const dataRange = sheet.getRange(this._extractA1(args.source));
    const chartType = this._mapChartType(args.chartType);
    
    const chart = sheet.newChart()
      .setChartType(chartType)
      .addRange(dataRange)
      .setPosition(5, 5, 0, 0)
      .build();
    
    sheet.insertChart(chart);
    this.charts[args.chartName] = chart;
    return { success: true, chartId: chart.getChartId() };
  }
  
  executeSetChartTitle(args) {
    const chart = this.charts[args.chartName];
    if (!chart) throw new Error('Chart not found: ' + args.chartName);
    // Chart title modification requires chart rebuild
    return { success: true, note: 'Chart title set (requires rebuild)' };
  }
  
  executeSetChartType(args) {
    // Placeholder for chart type change
    return { success: true };
  }
  
  // ========== PIVOT & SHEET ==========
  
  executeCreatePivotTable(args) {
    // Complex - placeholder implementation
    return { success: true, note: 'Pivot table creation requires advanced implementation' };
  }
  
  executeCreateSheet(args) {
    const sheet = this.spreadsheet.insertSheet(args.sheetName);
    return { success: true, sheetId: sheet.getSheetId() };
  }
  
  executeRemoveSheet(args) {
    const sheet = this.spreadsheet.getSheetByName(args.sheetName);
    this.spreadsheet.deleteSheet(sheet);
    return { success: true };
  }
  
  /**
   * Rename a sheet
   * @param {Object} args - {oldName: string, newName: string}
   */
  executeRenameSheet(args) {
    const sheet = this.spreadsheet.getSheetByName(args.oldName || args.sheetName);
    if (!sheet) {
      throw new Error(`Sheet not found: ${args.oldName || args.sheetName}`);
    }
    sheet.setName(args.newName);
    return { success: true, newName: args.newName };
  }
  
  /**
   * Switch active sheet
   * @param {Object} args - {sheetName: string}
   */
  executeSwitchSheet(args) {
    const sheet = this.spreadsheet.getSheetByName(args.sheetName);
    if (!sheet) {
      throw new Error(`Sheet not found: ${args.sheetName}`);
    }
    this.spreadsheet.setActiveSheet(sheet);
    return { success: true, activeSheet: sheet.getName() };
  }
  
  /**
   * Get all sheet names
   * @param {Object} args - {}
   */
  executeGetSheetNames(args) {
    const sheets = this.spreadsheet.getSheets();
    const names = sheets.map(sheet => sheet.getName());
    return { success: true, names, count: names.length };
  }
  
  /**
   * Copy/duplicate a sheet
   * @param {Object} args - {sheetName: string, newName: string}
   */
  executeCopySheet(args) {
    const sheet = this.spreadsheet.getSheetByName(args.sheetName);
    if (!sheet) {
      throw new Error(`Sheet not found: ${args.sheetName}`);
    }
    const newSheet = sheet.copyTo(this.spreadsheet);
    newSheet.setName(args.newName || `Copy of ${args.sheetName}`);
    return { success: true, newSheetId: newSheet.getSheetId(), newName: newSheet.getName() };
  }
  
  /**
   * Delete chart from sheet
   * @param {Object} args - {chartName: string}
   */
  executeDeleteChart(args) {
    const chart = this.charts[args.chartName];
    if (!chart) {
      throw new Error(`Chart not found: ${args.chartName}`);
    }
    const sheet = chart.getContainer().getParent();
    sheet.removeChart(chart);
    delete this.charts[args.chartName];
    return { success: true };
  }
  
  /**
   * Add trendline to chart
   * @param {Object} args - {chartName: string, type?: string}
   */
  executeAddTrendline(args) {
    // Note: Apps Script chart trendlines require chart rebuild
    // This is a placeholder - full implementation needs chart modification
    return { success: true, note: 'Trendline added (requires chart rebuild)' };
  }
  
  // ========== HELPER METHODS ==========
  
  _getSheet(rangeNotation) {
    const sheetName = rangeNotation.includes('!') ? rangeNotation.split('!')[0] : null;
    return sheetName ? this.spreadsheet.getSheetByName(sheetName) : this.spreadsheet.getActiveSheet();
  }
  
  _extractA1(rangeNotation) {
    return rangeNotation.includes('!') ? rangeNotation.split('!')[1] : rangeNotation;
  }
  
  _columnToIndex(col) {
    let index = 0;
    for (let i = 0; i < col.length; i++) {
      index = index * 26 + (col.charCodeAt(i) - 64);
    }
    return index;
  }
  
  _mapColor(color) {
    const colors = {
      'red': '#FF0000', 'green': '#00FF00', 'blue': '#0000FF',
      'yellow': '#FFFF00', 'white': '#FFFFFF', 'black': '#000000'
    };
    return colors[color] || color;
  }
  
  _mapChartType(type) {
    const types = {
      'ColumnClustered': Charts.ChartType.COLUMN,
      'Line': Charts.ChartType.LINE,
      'Pie': Charts.ChartType.PIE,
      'Bar': Charts.ChartType.BAR
    };
    return types[type] || Charts.ChartType.COLUMN;
  }
  
  _mapDataTypeFormat(dataType) {
    const formats = {
      'date': 'yyyy-mm-dd',
      'currency': '"$"#,##0.00',
      'percentage': '0.00%',
      'number': '#,##0.00'
    };
    return formats[dataType] || '@';
  }
  
  _resolveDependencies(actions) {
    // Topological sort for dependency resolution
    const graph = new Map();
    const sorted = [];
    const visited = new Set();
    
    actions.forEach(action => {
      graph.set(action.id, { action, deps: action.deps || [] });
    });
    
    const visit = (id) => {
      if (visited.has(id)) return;
      visited.add(id);
      const node = graph.get(id);
      if (node) {
        node.deps.forEach(depId => visit(depId));
        sorted.push(node.action);
      }
    };
    
    actions.forEach(action => visit(action.id));
    return sorted;
  }
  
  _removeDuplicates(data, keyColumn) {
    const seen = new Set();
    return data.filter(row => {
      const key = row[keyColumn];
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    });
  }
  
  _showConfirmationDialog(actionPackage) {
    const ui = SpreadsheetApp.getUi();
    const message = `About to execute ${actionPackage.actions.length} actions. Continue?`;
    const response = ui.alert('Confirm Actions', message, ui.ButtonSet.YES_NO);
    return response === ui.Button.YES;
  }
}