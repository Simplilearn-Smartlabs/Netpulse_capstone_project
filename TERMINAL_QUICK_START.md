# 🚀 How to Run Netpulse in Terminal

## Step-by-Step Terminal Commands

### Step 1: Open Terminal/Command Prompt

**Option A: PowerShell**
```powershell
# Press: Windows Key + X, then click "Windows PowerShell"
# Or search "PowerShell" in Start menu
```

**Option B: Command Prompt**
```cmd
# Press: Windows Key + R
# Type: cmd
# Press: Enter
```

**Option C: VS Code Terminal**
```
Press: Ctrl + ` (backtick)
Or: View → Terminal
```

---

## Step 2: Navigate to Netpulse Folder

**Copy and paste this command:**

### In PowerShell:
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
```

### In Command Prompt (cmd):
```cmd
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse
```

**What you should see:**
```
PS C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse>
```

---

## Step 3: Start the Server

**Copy and paste this command:**

```powershell
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

**What you should see:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

✅ **Server is running!**

---

## Step 4: Open in Browser

**While the server is running, open a NEW terminal/browser window:**

### Option A: Browser (Recommended)
```
Open browser and go to: http://localhost:8000/docs
```

### Option B: From PowerShell
```powershell
Start-Process "http://localhost:8000/docs"
```

---

## Step 5: Stop the Server

**In the terminal where server is running:**

Press: **Ctrl + C**

You'll see:
```
Shutdown complete
```

---

## 📋 Complete Commands Cheat Sheet

### Start Server (Use This!)
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

### Run Tests (In NEW Terminal Window)
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

### Test API Endpoint (In NEW Terminal Window)
```powershell
# Health check
curl http://localhost:8000/health

# List devices
curl http://localhost:8000/devices

# Create device
curl -X POST http://localhost:8000/devices `
  -H "Content-Type: application/json" `
  -d '{"device_id":"RTR-101","name":"Router","device_type":"router","ip_address":"192.168.1.1","status":"online"}'
```

---

## 🌐 URLs to Access

**While server is running:**

| URL | Purpose |
|-----|---------|
| http://localhost:8000/docs | Swagger UI (Try endpoints here!) |
| http://localhost:8000/openapi.json | OpenAPI specification |
| http://localhost:8000/health | Health check |
| http://localhost:8000/devices | List all devices |
| http://localhost:8000/alerts | List all alerts |

---

## ✅ Full Terminal Session Example

```powershell
# 1. Open PowerShell
# (Ctrl+` in VS Code or search PowerShell)

# 2. Navigate to project
PS C:\Users\bsuraset> cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
PS C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse>

# 3. Start server
PS C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse> C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload

INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete

# 4. Open ANOTHER terminal and run tests
# (Ctrl+Shift+` or click + on terminal tab)

PS C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse> C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py

......................                                           [100%]
======================== 22 passed in 0.96s =========================

# 5. Open browser to http://localhost:8000/docs
# See all endpoints!

# 6. Stop server: Ctrl+C in first terminal
# Shutdown complete
```

---

## 🔧 Troubleshooting

**Q: Command not found**
```
Solution: Copy the full Python path exactly as shown
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe
```

**Q: "Address already in use" port 8000**
```powershell
# Kill existing process on port 8000
Get-Process | Where-Object {$_.ProcessName -eq "python"} | Stop-Process
# Then try again
```

**Q: "Module not found" error**
```
Use the full Python path shown above
(NOT just "python")
```

**Q: Where do I paste commands?**
```
1. Right-click in terminal
2. Select "Paste"
Or use Ctrl+V
```

---

## 📚 Next Steps After Starting

1. **View API Docs:** http://localhost:8000/docs
2. **Test Endpoints:** Click "Try it out" on any endpoint
3. **Run Tests:** In new terminal, run pytest command
4. **Read Documentation:** Open VERIFICATION_REPORT.md
5. **Check Architecture:** Open FINAL_VERIFICATION_SUMMARY.md

---

## 💡 Tips

**Tip 1: Keep Terminal Open**
- Server needs to keep running in terminal
- Open ANOTHER terminal for other commands

**Tip 2: Use VS Code Terminal**
- Press Ctrl+` to open integrated terminal
- Use terminal tabs for multiple commands
- Much easier than separate windows

**Tip 3: Create a Script File**
Instead of typing long commands, create a `.bat` file:

Create file: `start_server.bat`
```batch
@echo off
cd C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

Then just double-click it to start!

---

## ✅ You're Ready!

```
1. Terminal open ✓
2. Navigate to Netpulse ✓
3. Run server ✓
4. Open http://localhost:8000/docs ✓
5. See all endpoints ✓
6. Run tests ✓
7. All 22 tests pass ✓
```

**Happy testing! 🚀**

