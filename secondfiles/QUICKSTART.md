# 🚀 Quick Start - Desktop Setup (Mac Edition)

## ⚡ Super Quick Method (Recommended for Mac)

1. **Download all files** to `~/Desktop/Migration-QA-Tool`
2. **Open Terminal**
3. **Run these commands:**

```bash
cd ~/Desktop/Migration-QA-Tool
chmod +x setup.sh run.sh
./setup.sh
```

4. **Done!** Now use the tool:

```bash
./run.sh https://yoursite.com
```

The `run.sh` script automatically handles the virtual environment for you!

---

## 📋 Step-by-Step Setup

### Step 1: Navigate to the Tool

```bash
cd ~/Desktop/Migration-QA-Tool
```

### Step 2: Run Setup (One Time Only)

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- ✅ Create a virtual environment (to avoid system Python conflicts)
- ✅ Install all required packages (paramiko, pyppeteer)
- ✅ Download Chromium browser for automation

### Step 3: Run the Tool

**Option A: Using the run script (easiest)**
```bash
./run.sh https://example.com
```

**Option B: Manual activation**
```bash
source venv/bin/activate
python migration_qa.py https://example.com
deactivate  # When done
```

---

## 🎯 Daily Usage

After initial setup, just run:

```bash
cd ~/Desktop/Migration-QA-Tool
./run.sh https://dgm1.wpenginepowered.com
```

Replace the URL with your migrated site!

---

## 📁 What Gets Created

```
Migration-QA-Tool/
├── venv/                     # Virtual environment (created by setup.sh)
├── migration_qa.py           # Main script
├── run.sh                    # Convenience runner
├── setup.sh                  # One-time setup
├── requirements.txt          # Dependencies
├── README.md                 # Full docs
├── QUICKSTART.md            # This file
├── config.example.py        # Settings
├── screenshot_*.png         # Generated screenshots
└── qa_report_*.txt         # Generated reports
```

---

## 🔧 Troubleshooting

### "Permission denied" when running scripts
```bash
chmod +x setup.sh run.sh
```

### "Virtual environment not found"
```bash
./setup.sh  # Run setup again
```

### "Python not found"
Install via Homebrew:
```bash
brew install python3
```

### Want to start fresh?
```bash
rm -rf venv
./setup.sh
```

---

## 💡 Why Virtual Environment?

macOS Python (especially on newer versions) is "externally managed" by Homebrew, which prevents installing packages globally. A virtual environment:
- ✅ Keeps your system Python clean
- ✅ Avoids permission issues
- ✅ Lets you install packages safely
- ✅ Is automatically managed by the scripts

---

## 📞 Quick Reference

**First time setup:**
```bash
cd ~/Desktop/Migration-QA-Tool
./setup.sh
```

**Every time you use it:**
```bash
./run.sh https://yoursite.com
```

**That's it!** The scripts handle everything else.
