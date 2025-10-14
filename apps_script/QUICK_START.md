# 🚀 SheetCopilot - Quick Start Guide

Get SheetCopilot running in your Google Sheets in **under 10 minutes!**

---

## ⚡ Quick Setup (3 Steps)

### Step 1: Deploy Backend (5 min)

#### Option A: Deploy to Railway (Recommended)

1. **Sign up** at [railway.app](https://railway.app)
2. **Click "New Project"** → "Deploy from GitHub repo"
3. **Connect this repo** (SheetCopilot)
4. **Configure environment**:
   ```env
   GEMINI_API_KEY=your_gemini_key_here
   OPENAI_API_KEY=your_openai_key_here (optional)
   BACKEND_MODE=plan_only
   ```
5. **Deploy** → Wait 2-3 min
6. **Copy your URL**: `https://sheetcopilot-production.up.railway.app`

#### Option B: Deploy to Google Cloud Run

```bash
# 1. Build Docker image
docker build -t sheetcopilot .

# 2. Push to Google Container Registry
gcloud builds submit --tag gcr.io/YOUR_PROJECT/sheetcopilot

# 3. Deploy to Cloud Run
gcloud run deploy sheetcopilot \
  --image gcr.io/YOUR_PROJECT/sheetcopilot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your_key_here

# 4. Get your URL
gcloud run services describe sheetcopilot --format="value(status.url)"
```

#### Option C: Local Testing

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set environment variables
export GEMINI_API_KEY=your_key_here
export BACKEND_MODE=plan_only

# 3. Run server
uvicorn agent.api.main:app --host 0.0.0.0 --port 8000

# 4. Your URL: http://localhost:8000
# Note: Use ngrok for public access from Apps Script
```

**Test backend**:
```bash
curl https://your-backend-url.com/health
# Expected: {"status":"healthy"}
```

---

### Step 2: Setup Apps Script (3 min)

1. **Open Google Sheets**
   - Go to [sheets.google.com](https://sheets.google.com)
   - Create new spreadsheet

2. **Open Apps Script**
   - Click `Extensions` → `Apps Script`

3. **Copy Files**
   
   **Delete default Code.gs**, then create 3 files:
   
   **File 1: Code.gs**
   ```javascript
   // Copy entire contents from:
   // apps_script/Code.gs
   ```
   
   **File 2: ActionExecutor.gs**
   ```javascript
   // Copy entire contents from:
   // apps_script/ActionExecutor.gs
   ```
   
   **File 3: Sidebar.html**
   ```html
   <!-- Copy entire contents from:
   apps_script/Sidebar.html -->
   ```

4. **Configure Backend URL**
   
   In `Code.gs`, update lines 7-12:
   ```javascript
   const CONFIG = {
     BACKEND_URL: 'https://your-railway-app.up.railway.app',  // ⬅️ CHANGE THIS
     API_KEY: 'your-secret-api-key',                          // ⬅️ CHANGE THIS
     SIDEBAR_TITLE: 'SheetCopilot Assistant',
     MENU_TITLE: 'SheetCopilot'
   };
   ```

5. **Save All**
   - Press `Ctrl+S` (or `Cmd+S`)
   - Name project: "SheetCopilot"

---

### Step 3: Authorize & Test (2 min)

1. **Run Initial Setup**
   - In Apps Script editor toolbar, select `onOpen` function
   - Click **Run** (▶️ button)
   - A popup will ask for authorization

2. **Grant Permissions**
   - Click **Review Permissions**
   - Choose your Google account
   - Click **Advanced** → **Go to SheetCopilot (unsafe)**
   - Click **Allow**

3. **Refresh Your Sheet**
   - Go back to your Google Sheet
   - Refresh page (F5)
   - You should see **"SheetCopilot"** menu at top

4. **Open Sidebar**
   - Click `SheetCopilot` → `🤖 Open Assistant`
   - Sidebar should open on right

5. **Test It!**
   
   Type in sidebar:
   ```
   Write "Hello World" to cell A1
   ```
   
   Expected:
   - Loading indicator appears
   - Action preview shown: `write_range({"range": "A1", "value": "Hello World"})`
   - Click **"✓ Execute"**
   - Cell A1 now contains "Hello World" ✅

---

## ✅ Success Checklist

After setup, verify:

- [ ] Backend API is running (`/health` endpoint returns 200)
- [ ] Apps Script menu "SheetCopilot" appears in Google Sheets
- [ ] Sidebar opens without errors
- [ ] Test instruction executes successfully
- [ ] Cell A1 contains expected value

If all checked ✅, you're ready to use SheetCopilot!

---

## 📚 Example Instructions to Try

### Beginner

```
1. "Write 'Total Sales' to cell B1"
2. "Make cell B1 bold and blue"
3. "Create a new sheet called 'Data'"
4. "Fill cells A1 to A10 with numbers 1 to 10"
```

### Intermediate

```
5. "Sort the range A1:C20 by column B in ascending order"
6. "Find all cells containing 'TODO' and replace with 'DONE'"
7. "Freeze the first row"
8. "Add a border around cells A1:E5"
```

### Advanced

```
9. "Create a line chart from data in A1:B10"
10. "Copy sheet 'Data' as 'Backup'"
11. "Apply conditional formatting to highlight cells in B2:B100 greater than 100"
12. "Count how many cells in column C have values greater than 50"
```

---

## 🐛 Troubleshooting

### Issue: "Backend connection failed"

**Symptoms**: Error message "Failed to fetch" or "CORS error"

**Solutions**:
1. Check BACKEND_URL is correct (no trailing slash)
2. Verify backend is running: `curl https://your-backend/health`
3. Check CORS settings in backend allow Apps Script origin
4. Try in incognito mode (clear cache)

### Issue: "Menu doesn't appear"

**Symptoms**: No "SheetCopilot" menu after refresh

**Solutions**:
1. Run `onOpen()` manually in Apps Script editor
2. Hard refresh: `Ctrl+Shift+R` (or `Cmd+Shift+R`)
3. Check for JavaScript errors in Apps Script logs
4. Re-authorize permissions

### Issue: "Action failed to execute"

**Symptoms**: Error after clicking "Execute"

**Solutions**:
1. Check Apps Script logs: `View` → `Logs`
2. Verify method name exists in ActionExecutor.gs
3. Check action arguments are valid
4. Try simpler instruction first

### Issue: "Permission denied"

**Symptoms**: "You do not have permission to access..."

**Solutions**:
1. Re-run authorization: `onOpen()` → Authorize
2. Check OAuth scopes are granted:
   - `https://www.googleapis.com/auth/spreadsheets`
   - `https://www.googleapis.com/auth/script.container.ui`
3. Remove app from Google Account permissions and re-authorize

---

## 🔐 Security Notes

### API Key

Generate a strong API key:
```bash
# Linux/Mac
openssl rand -hex 32

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

Add to backend environment:
```env
API_KEY=your_generated_key_here
```

Use same key in Apps Script `CONFIG.API_KEY`.

### HTTPS Required

Backend MUST use HTTPS in production:
- ✅ Railway: HTTPS by default
- ✅ Cloud Run: HTTPS by default
- ❌ localhost: Only for testing (use ngrok for remote access)

---

## 📊 Performance Tips

### Batch Operations

Instead of:
```
"Write 'A' to A1, 'B' to A2, 'C' to A3, ..."
```

Use:
```
"Fill cells A1 to A100 with sequential letters"
```

### Large Data

For >1000 cells, use:
- `batchUpdate` (Apps Script)
- Chunk operations (100 cells per batch)
- Consider direct backend execution (google_backend mode)

---

## 🎓 Learn More

### Documentation
- [Full README](./README.md) - Complete guide
- [Deployment Checklist](./DEPLOYMENT_CHECKLIST.md) - Production deployment
- [Test Examples](./TEST_EXAMPLES.md) - Sample action packages
- [Action Mapping](../PHASE3_ACTION_MAPPING.md) - All 56 methods

### Video Tutorials (Coming Soon)
- [ ] 5-minute quick start
- [ ] Advanced features walkthrough
- [ ] Troubleshooting common issues

### Community
- [ ] Discord server
- [ ] GitHub Discussions
- [ ] Stack Overflow tag: `sheetcopilot`

---

## 🆘 Get Help

**Still stuck?**

1. **Check logs**:
   - Apps Script: `View` → `Logs`
   - Backend: Check Railway/Cloud Run logs

2. **Search Issues**:
   - [GitHub Issues](https://github.com/yourusername/sheetcopilot/issues)

3. **Ask for help**:
   - Create new issue with:
     - Error message
     - Steps to reproduce
     - Apps Script logs
     - Backend logs

4. **Email support**:
   - support@sheetcopilot.com (if available)

---

## 🎉 You're Ready!

Congratulations! You now have an AI-powered spreadsheet assistant.

**Next steps**:
1. ✅ Try all example instructions
2. ✅ Explore 56 available methods
3. ✅ Create complex workflows
4. ✅ Share feedback & suggestions

**Happy automating!** 🚀

---

**Last Updated**: 2025-01-XX  
**Version**: 1.0.0  
**Status**: Production Ready ✅