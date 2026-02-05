# 🔥 URGENT FIX - Pull Latest Changes

## Your Issue

You have an **old version** of the `dgt` directory. You need to pull the latest changes that fix the hardcoded paths!

---

## ✅ SOLUTION - Run These Commands

```bash
# Navigate to your dgt directory
cd ~/path/to/dgt

# Pull the latest fixes from GitHub
git pull origin main

# Now run deployment
./deploy.sh
```

---

## Alternative: Fresh Clone (Recommended)

If you want to start completely fresh:

```bash
# Remove old directory
rm -rf ~/path/to/dgt

# Clone fresh copy with fixes
git clone https://github.com/travisedwarddayton-ui/dgt.git
cd dgt

# Deploy
./deploy.sh
```

---

## What Happened

- ✅ I pushed fixes to GitHub (commit `bb90952`)
- ❌ Your local `dgt` folder still has the old version
- ✅ Need to `git pull` to get the fixes

---

## Verify You Have the Fix

After pulling, check line 83:

```bash
sed -n '80,90p' deploy.sh
```

**Should show:**
```bash
echo "This may take 5-10 minutes..."
echo ""

gcloud run deploy ${SERVICE_NAME} \
    --source . \
```

**Should NOT show:**
```bash
cd ${APP_DIR}  # ← This line should NOT exist!
```

---

## Quick Commands

```bash
cd ~/path/to/dgt
git pull origin main
./deploy.sh
```

**That's it!**
