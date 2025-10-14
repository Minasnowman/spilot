# SheetCopilot Apps Script - Deployment Checklist

## Pre-Deployment Checklist

### ✅ Backend Verification

- [ ] **Backend API is running**
  ```bash
  curl https://your-backend-url.com/health
  # Expected: {"status": "healthy"}
  ```

- [ ] **API endpoints are accessible**
  - [ ] `POST /v1/plan` returns 200
  - [ ] `GET /v1/sessions/{id}` returns 200
  - [ ] `POST /v1/respond` returns 200

- [ ] **API Key is configured**
  - [ ] Key is valid and active
  - [ ] Rate limits are appropriate
  - [ ] CORS allows Apps Script origin

- [ ] **LLM is configured**
  - [ ] Gemini API key is set
  - [ ] Fallback providers (OpenAI) are configured
  - [ ] Model responses are tested

### ✅ Apps Script Setup

- [ ] **Files are uploaded**
  - [ ] `Code.gs` (with correct BACKEND_URL)
  - [ ] `ActionExecutor.gs` (all 44+ methods)
  - [ ] `Sidebar.html` (UI complete)

- [ ] **Configuration updated**
  ```javascript
  const CONFIG = {
    BACKEND_URL: 'https://your-actual-backend.com', // ✅ Updated
    API_KEY: 'your-actual-api-key',                  // ✅ Updated
    SIDEBAR_TITLE: 'SheetCopilot Assistant',
    MENU_TITLE: 'SheetCopilot'
  };
  ```

- [ ] **Project saved**
  - All files saved (Ctrl+S)
  - No syntax errors
  - Project name set

### ✅ Authorization & Permissions

- [ ] **Initial authorization completed**
  - Run `onOpen()` manually
  - Grant permissions
  - Accept all scopes

- [ ] **Required scopes granted**
  - ✅ `spreadsheets` - Read/write sheets
  - ✅ `script.container.ui` - Show sidebar

- [ ] **OAuth consent screen configured** (if deploying as add-on)
  - App name: SheetCopilot
  - Support email set
  - Scopes listed
  - Privacy policy URL (optional)

---

## Deployment Steps

### Phase 1: Development Testing (Local)

#### Step 1.1: Deploy to Script Editor
```
1. Open Google Sheets
2. Extensions → Apps Script
3. Upload files (Code.gs, ActionExecutor.gs, Sidebar.html)
4. Update CONFIG in Code.gs
5. Save all files
6. Run onOpen() manually
7. Authorize permissions
8. Refresh spreadsheet
```

**Verification:**
- [ ] Menu "SheetCopilot" appears
- [ ] Clicking "Open Assistant" opens sidebar
- [ ] Sidebar loads without errors

#### Step 1.2: Test Backend Connection
```javascript
// In Apps Script console
testBackendConnection()
```

**Expected Output:**
```json
{
  "success": true,
  "status": "Backend is healthy"
}
```

**If fails:**
- [ ] Check BACKEND_URL is correct
- [ ] Check backend is running
- [ ] Check CORS settings
- [ ] Check network connectivity

#### Step 1.3: Test Basic Flow

**Test Case 1: Simple Write**
```
Instruction: "Write 'Hello World' to cell A1"

Expected:
1. Sidebar sends request to backend
2. Loading indicator appears
3. Action preview shown:
   - write_range({"range": "A1", "value": "Hello World"})
4. Click "✓ Execute"
5. Cell A1 contains "Hello World"
```

- [ ] Test passed
- [ ] Logs show correct method: `executeWriteRange`
- [ ] No errors in console

**Test Case 2: Multiple Actions**
```
Instruction: "Create a new sheet called 'Data', then write 'Test' to A1 in that sheet"

Expected:
1. Action preview shows 2 actions:
   - create_sheet({"sheetName": "Data"})
   - write_range({"range": "Data!A1", "value": "Test"})
2. Dependency resolution works
3. Both actions execute successfully
```

- [ ] Test passed
- [ ] Sheet "Data" created
- [ ] Cell Data!A1 contains "Test"
- [ ] Actions executed in correct order

**Test Case 3: Formatting**
```
Instruction: "Make cell B2 bold and red"

Expected:
1. Action: set_format({"source": "B2", "bold": true, "color": "red"})
2. Cell B2 is bold and red
```

- [ ] Test passed
- [ ] Formatting applied correctly

**Test Case 4: Data Query**
```
Instruction: "How many rows of data do I have in range A1:C10?"

Expected:
1. Action: get_row_count({"range": "A1:C10"})
2. Result returned: {"count": 10}
3. LLM responds with answer
```

- [ ] Test passed
- [ ] Correct count returned

#### Step 1.4: Test Error Handling

**Test Case 5: Invalid Sheet**
```
Instruction: "Delete sheet 'NonExistent'"

Expected:
1. Error caught
2. User-friendly error message shown
3. No crash
```

- [ ] Error handled gracefully
- [ ] Error message displayed

**Test Case 6: Backend Timeout**
```
Simulate: Backend takes >30s to respond

Expected:
1. Timeout message after 30s
2. Option to retry
3. Session can be resumed
```

- [ ] Timeout handled
- [ ] User notified

---

### Phase 2: Integration Testing

#### Step 2.1: Test All 44 Methods

Use test spreadsheet with prepared data:

**Data Operations (12)**
- [ ] write_range - Write "Test" to A1
- [ ] read_range - Read A1:B5
- [ ] copy_paste - Copy A1:B2 to C1
- [ ] cut_paste - Cut C1:D2 to E1
- [ ] auto_fill - Fill A1 (1) down to A5
- [ ] delete_range - Delete B1:B5 (shift up)
- [ ] get_value - Get value from A1
- [ ] get_row_count - Count rows in A1:C10
- [ ] get_column_count - Count columns in A1:C10
- [ ] get_used_range - Get data region
- [ ] clear_range - Clear A1:B5
- [ ] fill_down - Fill "X" down B1:B10

**Sheet Management (6)**
- [ ] create_sheet - Create "TestSheet"
- [ ] delete_sheet - Delete "TestSheet"
- [ ] rename_sheet - Rename "Sheet1" to "Main"
- [ ] switch_sheet - Switch to "Main"
- [ ] get_sheet_names - List all sheets
- [ ] copy_sheet - Duplicate "Main" as "Backup"

**Formatting (10)**
- [ ] set_format - Bold, italic, color
- [ ] set_data_type - Format as currency
- [ ] merge_cells - Merge A1:B2
- [ ] unmerge_cells - Unmerge A1:B2
- [ ] freeze_panes - Freeze row 1
- [ ] unfreeze_panes - Unfreeze
- [ ] set_border - Border around A1:C3
- [ ] set_column_width - Set column A to 150px
- [ ] set_row_height - Set row 1 to 30px
- [ ] auto_fit_columns - Auto-fit A:C

**Analysis (8)**
- [ ] sort_range - Sort A1:C10 by column A
- [ ] filter_range - Filter A1:D20 where B > 100
- [ ] remove_duplicate - Remove duplicates in A1:A20
- [ ] find - Find "Test" in A1:Z100
- [ ] replace - Replace "old" with "new" in B1:B50
- [ ] find_all - Find all "data" in sheet
- [ ] replace_all - Replace all "X" with "Y"
- [ ] count_if - Count cells in A1:A100 where value > 50

**Charts (4)**
- [ ] create_chart - Create line chart from A1:B10
- [ ] set_chart_type - Change to column chart
- [ ] add_trendline - Add trendline (stub)
- [ ] delete_chart - Remove chart

**Pivot (1)**
- [ ] create_pivot_table - Create pivot (basic stub)

#### Step 2.2: Performance Testing

**Test Case: Batch Operations**
```
Instruction: "Fill cells A1 to A100 with sequential numbers"

Expected:
1. Action package with 100 write actions OR 1 smart action
2. Execution time < 10s
3. All cells filled correctly
```

- [ ] Performance acceptable
- [ ] No timeout errors

**Test Case: Large Data**
```
Instruction: "Sort range A1:Z1000 by column A"

Expected:
1. Sorting completes successfully
2. No memory errors
3. Time < 30s
```

- [ ] Large data handled

#### Step 2.3: Concurrent Testing

**Test Case: Multiple Users**
```
Simulate: 3 users using add-on simultaneously on different sheets

Expected:
1. No session conflicts
2. Each user gets correct results
3. Backend handles load
```

- [ ] Concurrent usage works
- [ ] No session mixing

---

### Phase 3: Production Deployment

#### Step 3.1: Deploy as Add-on

**Google Workspace Marketplace** (optional):

1. **Create OAuth Consent Screen**
   - https://console.cloud.google.com/apis/credentials/consent
   - App name: SheetCopilot
   - User support email
   - Scopes: spreadsheets, script.container.ui

2. **Configure Add-on**
   - Apps Script → Deploy → New deployment
   - Type: Add-on
   - Configuration:
     ```
     Name: SheetCopilot
     Description: AI-powered spreadsheet assistant
     Icon: [Upload 128x128 PNG]
     Category: Productivity
     ```

3. **Publish to Marketplace**
   - Submit for review
   - Provide demo video
   - Privacy policy URL
   - Terms of service URL

**Deployment Checklist:**
- [ ] OAuth consent approved
- [ ] Add-on manifest configured
- [ ] Icons uploaded (32x32, 128x128)
- [ ] Screenshots prepared (5 images)
- [ ] Demo video recorded
- [ ] Privacy policy published
- [ ] Terms of service published
- [ ] Support email configured

#### Step 3.2: Monitor Production

**Logging:**
- [ ] Set up Stackdriver logging (Apps Script)
- [ ] Monitor error rates
- [ ] Track usage metrics

**Metrics to Track:**
- Daily active users
- Actions executed per day
- Error rate (%)
- Average latency
- Most used actions

**Health Checks:**
```javascript
// Run every 5 minutes
function healthCheck() {
  const result = testBackendConnection();
  if (!result.success) {
    // Alert admins
    MailApp.sendEmail({
      to: 'admin@example.com',
      subject: 'SheetCopilot Backend Down',
      body: 'Backend health check failed: ' + result.error
    });
  }
}
```

- [ ] Health monitoring active
- [ ] Alerts configured
- [ ] On-call rotation set

---

## Post-Deployment Checklist

### ✅ Documentation

- [ ] README.md published
- [ ] API documentation updated
- [ ] User guide created
- [ ] Video tutorials prepared
- [ ] FAQ document ready

### ✅ Support

- [ ] Support email configured
- [ ] Issue tracker set up (GitHub Issues)
- [ ] Discord/Slack community created
- [ ] Response SLA defined (< 24h)

### ✅ Monitoring

- [ ] Error tracking (Sentry/Rollbar)
- [ ] Analytics (Google Analytics)
- [ ] Usage dashboard (Grafana)
- [ ] Uptime monitoring (UptimeRobot)

### ✅ Backup & Recovery

- [ ] Code backed up in Git
- [ ] Deployment scripts documented
- [ ] Rollback procedure tested
- [ ] Database backups scheduled (if applicable)

---

## Rollback Plan

**If deployment fails:**

1. **Immediate Actions**
   - [ ] Revert to previous Apps Script version
   - [ ] Restore backend to last stable release
   - [ ] Notify users of maintenance

2. **Investigation**
   - [ ] Review error logs
   - [ ] Identify root cause
   - [ ] Test fix in staging

3. **Re-deployment**
   - [ ] Apply fix
   - [ ] Test thoroughly
   - [ ] Deploy during low-usage hours

---

## Success Criteria

### Must Have ✅
- [ ] Add-on loads without errors
- [ ] Backend connectivity works
- [ ] All 44 core methods functional
- [ ] Error handling works
- [ ] User can complete basic tasks
- [ ] < 1% error rate

### Nice to Have 🎯
- [ ] Sub-5s average latency
- [ ] 99.9% uptime
- [ ] Advanced features working (pivot, complex charts)
- [ ] Multi-language support
- [ ] Dark mode UI

---

## Sign-off

**Developer:** ___________________ Date: ___________

**QA Lead:** ___________________ Date: ___________

**Product Owner:** ______________ Date: ___________

---

**Status**: ✅ Ready for Production Deployment
**Version**: 1.0.0
**Last Updated**: 2025-01-XX