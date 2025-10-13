/**
 * SheetCopilot Add-on - Main Entry Point
 * Handles menu integration, sidebar UI, and backend API communication
 */

// ========== CONFIGURATION ==========
const CONFIG = {
  BACKEND_URL: 'YOUR_BACKEND_URL_HERE', // e.g., https://your-api.com
  API_KEY: 'YOUR_API_KEY_HERE',
  SIDEBAR_TITLE: 'SheetCopilot Assistant',
  MENU_TITLE: 'SheetCopilot'
};

/**
 * onOpen trigger - Adds SheetCopilot menu when spreadsheet opens
 */
function onOpen() {
  const ui = SpreadsheetApp.getUi();
  ui.createMenu(CONFIG.MENU_TITLE)
    .addItem('🤖 Open Assistant', 'showSidebar')
    .addSeparator()
    .addItem('📋 View Action History', 'showHistory')
    .addItem('⚙️ Settings', 'showSettings')
    .addToUi();
  
  Logger.log('SheetCopilot menu initialized');
}

/**
 * Show sidebar UI
 */
function showSidebar() {
  try {
    const html = HtmlService.createHtmlOutputFromFile('Sidebar')
      .setTitle(CONFIG.SIDEBAR_TITLE)
      .setWidth(350);
    SpreadsheetApp.getUi().showSidebar(html);
    Logger.log('Sidebar opened successfully');
  } catch (error) {
    Logger.log('Error opening sidebar: ' + error.message);
    SpreadsheetApp.getUi().alert('Failed to open sidebar: ' + error.message);
  }
}

/**
 * Show action history dialog
 */
function showHistory() {
  const history = PropertiesService.getDocumentProperties().getProperty('action_history') || '[]';
  const actions = JSON.parse(history);
  
  let htmlContent = '<h3>Recent Actions</h3><ul>';
  actions.forEach(action => {
    htmlContent += `<li><b>${action.name}</b> - ${action.timestamp}</li>`;
  });
  htmlContent += '</ul>';
  
  const html = HtmlService.createHtmlOutput(htmlContent)
    .setWidth(400)
    .setHeight(300);
  SpreadsheetApp.getUi().showModalDialog(html, 'Action History');
}

/**
 * Show settings dialog (placeholder)
 */
function showSettings() {
  SpreadsheetApp.getUi().alert('Settings', 'Settings feature coming soon!', SpreadsheetApp.getUi().ButtonSet.OK);
}

// ========== API COMMUNICATION ==========

/**
 * Send instruction to backend planner
 * Returns sessionId for polling
 */
function planInstruction(instruction) {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = spreadsheet.getActiveSheet();
    const activeRange = sheet.getActiveRange();
    
    // Build context
    const context = {
      spreadsheetId: spreadsheet.getId(),
      spreadsheetName: spreadsheet.getName(),
      activeSheet: sheet.getName(),
      selectedRange: activeRange ? activeRange.getA1Notation() : 'A1',
      totalSheets: spreadsheet.getSheets().length,
      locale: Session.getActiveUserLocale(),
      timezone: Session.getScriptTimeZone()
    };
    
    // API request payload
    const payload = {
      instruction: instruction,
      spreadsheetId: context.spreadsheetId,
      sheetContext: context,
      locale: context.locale,
      timezone: context.timezone
    };
    
    // Send POST request
    const options = {
      method: 'post',
      contentType: 'application/json',
      headers: {
        'X-Api-Key': CONFIG.API_KEY,
        'X-Timestamp': new Date().getTime().toString()
      },
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    };
    
    const response = UrlFetchApp.fetch(CONFIG.BACKEND_URL + '/v1/plan', options);
    const result = JSON.parse(response.getContentText());
    
    if (response.getResponseCode() === 200) {
      Logger.log('Plan request successful. SessionID: ' + result.sessionId);
      return result;
    } else {
      throw new Error('Backend error: ' + result.error);
    }
    
  } catch (error) {
    Logger.log('Error in planInstruction: ' + error.message);
    return { error: error.message, status: 'failed' };
  }
}

/**
 * Poll backend for session status and action package
 */
function pollSession(sessionId) {
  try {
    const options = {
      method: 'get',
      headers: {
        'X-Api-Key': CONFIG.API_KEY
      },
      muteHttpExceptions: true
    };
    
    const response = UrlFetchApp.fetch(
      CONFIG.BACKEND_URL + '/v1/sessions/' + sessionId,
      options
    );
    
    const result = JSON.parse(response.getContentText());
    
    if (response.getResponseCode() === 200) {
      Logger.log('Session poll successful. Status: ' + result.status);
      return result;
    } else {
      throw new Error('Poll error: ' + result.error);
    }
    
  } catch (error) {
    Logger.log('Error in pollSession: ' + error.message);
    return { error: error.message, status: 'failed' };
  }
}

/**
 * Send clarification response
 */
function respondToClarification(sessionId, answer) {
  try {
    const payload = {
      sessionId: sessionId,
      answer: answer
    };
    
    const options = {
      method: 'post',
      contentType: 'application/json',
      headers: {
        'X-Api-Key': CONFIG.API_KEY
      },
      payload: JSON.stringify(payload),
      muteHttpExceptions: true
    };
    
    const response = UrlFetchApp.fetch(
      CONFIG.BACKEND_URL + '/v1/respond',
      options
    );
    
    return JSON.parse(response.getContentText());
    
  } catch (error) {
    Logger.log('Error in respondToClarification: ' + error.message);
    return { error: error.message, status: 'failed' };
  }
}

// ========== ACTION EXECUTION ==========

/**
 * Execute action package received from backend
 */
function executeActions(actionPackage) {
  try {
    // Initialize executor
    const executor = new ActionExecutor(SpreadsheetApp.getActiveSpreadsheet());
    
    // Execute the package
    const result = executor.executePackage(actionPackage);
    
    // Log to history
    if (result.success) {
      saveToHistory({
        name: 'ExecutePackage',
        timestamp: new Date().toISOString(),
        totalActions: actionPackage.actions.length,
        status: 'success'
      });
    }
    
    return result;
    
  } catch (error) {
    Logger.log('Error in executeActions: ' + error.message);
    return { success: false, error: error.message };
  }
}

/**
 * Save action to document properties
 */
function saveToHistory(action) {
  try {
    const props = PropertiesService.getDocumentProperties();
    const history = JSON.parse(props.getProperty('action_history') || '[]');
    
    history.push(action);
    
    // Keep only last 50 actions
    if (history.length > 50) {
      history.shift();
    }
    
    props.setProperty('action_history', JSON.stringify(history));
  } catch (error) {
    Logger.log('Error saving to history: ' + error.message);
  }
}

// ========== UTILITY FUNCTIONS ==========

/**
 * Get current spreadsheet context for sidebar
 */
function getSpreadsheetContext() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getActiveSheet();
  
  return {
    spreadsheetId: ss.getId(),
    spreadsheetName: ss.getName(),
    activeSheet: sheet.getName(),
    sheets: ss.getSheets().map(s => s.getName()),
    lastModified: ss.getLastUpdated(),
    locale: Session.getActiveUserLocale()
  };
}

/**
 * Test connection to backend
 */
function testBackendConnection() {
  try {
    const response = UrlFetchApp.fetch(CONFIG.BACKEND_URL + '/health', {
      method: 'get',
      muteHttpExceptions: true
    });
    
    return {
      success: response.getResponseCode() === 200,
      status: response.getContentText()
    };
  } catch (error) {
    return {
      success: false,
      error: error.message
    };
  }
}