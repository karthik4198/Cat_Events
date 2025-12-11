# Quick Start with HTTPS

## ✅ Certificates Generated!

Your SSL certificates have been generated. The app will now **automatically use HTTPS** when you run it.

## How to Run

### Option 1: Simple Run (Auto-HTTPS)
```bash
python run.py
```
The app will automatically detect certificates and use HTTPS!

### Option 2: Use Batch File (Windows)
```bash
run_https.bat
```
Double-click this file or run it from command line.

### Option 3: Explicit HTTPS
```bash
set USE_HTTPS=True
python run.py
```

## Access the App

- **Local:** `https://localhost:5000`
- **Network (Mobile):** `https://YOUR_IP:5000`

### Find Your IP Address:
```bash
ipconfig
```
Look for "IPv4 Address" - that's your IP (e.g., 192.168.1.100)

## Browser Warning

When you first access HTTPS, your browser will show a security warning because it's a self-signed certificate. This is **normal for development**.

**To proceed:**
1. Click "Advanced" or "Show Details"
2. Click "Proceed to localhost" or "Continue anyway"
3. This is safe for local development

## Mobile Access

1. Make sure your phone is on the same Wi-Fi network
2. Open browser and go to: `https://YOUR_IP:5000`
3. Accept the certificate warning
4. Camera will now work! 📷

## Troubleshooting

### Still seeing HTTP?
- Make sure certificates exist: Check `certs/cert.pem` and `certs/key.pem`
- Regenerate if needed: `python generate_cert.py`
- Check the console output - it should say "HTTPS enabled"

### Want to use HTTP instead?
```bash
set USE_HTTPS=False
python run.py
```

### Certificates missing?
```bash
python generate_cert.py
```

## That's It!

Your app is now running with HTTPS and ready for mobile camera access! 🎉

