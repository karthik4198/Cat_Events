# HTTPS Troubleshooting Guide

## ✅ Your Setup is Correct!

Your certificates are generated and valid. If the webpage isn't opening, try these steps:

## Step 1: Make Sure You're Using HTTPS (Not HTTP)

**❌ WRONG:**
```
http://localhost:5000
```

**✅ CORRECT:**
```
https://localhost:5000
```

Notice the **s** in **https**!

## Step 2: Check Server is Running

When you run `python run.py`, you should see:
```
✓ HTTPS enabled with certificates
🌐 Server running at: https://0.0.0.0:5000
```

If you see this, the server IS running!

## Step 3: Browser Security Warning

When you first open `https://localhost:5000`, your browser will show a warning like:

**Chrome/Edge:**
- "Your connection is not private"
- Click "Advanced"
- Click "Proceed to localhost (unsafe)"

**Firefox:**
- "Warning: Potential Security Risk Ahead"
- Click "Advanced"
- Click "Accept the Risk and Continue"

**This is NORMAL for self-signed certificates!**

## Step 4: Try Different URLs

If `https://localhost:5000` doesn't work, try:

1. **https://127.0.0.1:5000**
2. **https://0.0.0.0:5000** (usually won't work in browser)
3. Check your IP: `ipconfig` then try `https://YOUR_IP:5000`

## Step 5: Check What Error You See

### "This site can't be reached" or "Connection refused"
- Server might not be running
- Check the terminal/console for errors
- Try restarting the server

### "Your connection is not private" (with Advanced button)
- This is the security warning - click Advanced → Proceed
- This is EXPECTED for self-signed certificates

### "ERR_SSL_PROTOCOL_ERROR"
- Make sure you're using `https://` not `http://`
- Try clearing browser cache
- Try a different browser

### "ERR_CONNECTION_REFUSED"
- Server is not running
- Port might be blocked by firewall
- Another app might be using port 5000

## Step 6: Test Server is Actually Running

1. Run: `python run.py`
2. Look for: "Running on https://..."
3. If you see that, server IS running
4. The issue is likely browser access

## Step 7: Try HTTP Mode (Temporary Test)

To verify the server works (but camera won't work):

```bash
set USE_HTTPS=False
python run.py
```

Then try: `http://localhost:5000`

If this works, the issue is with HTTPS/SSL. If this doesn't work, the issue is with the server itself.

## Step 8: Check Firewall

Windows Firewall might be blocking port 5000:

1. Open Windows Defender Firewall
2. Click "Allow an app through firewall"
3. Make sure Python is allowed
4. Or temporarily disable firewall to test

## Step 9: Check Port is Available

Another app might be using port 5000:

```bash
netstat -ano | findstr :5000
```

If you see output, another app is using the port. Change the port:

```bash
set PORT=8080
python run.py
```

Then use: `https://localhost:8080`

## Quick Test Commands

```bash
# Test 1: Check certificates
dir certs

# Test 2: Test server setup
python test_server.py

# Test 3: Run server
python run.py

# Test 4: Run with explicit HTTPS
set USE_HTTPS=True
python run.py

# Test 5: Run without HTTPS (to test server works)
set USE_HTTPS=False
python run.py
```

## Still Not Working?

1. **Check the console output** - what error messages do you see?
2. **What browser are you using?** - Try Chrome, Firefox, or Edge
3. **What exact URL are you typing?** - Must be `https://localhost:5000`
4. **Is the server actually running?** - Check the terminal window

## Common Mistakes

❌ Using `http://` instead of `https://`
❌ Not clicking "Advanced" on security warning
❌ Server not actually running
❌ Wrong port number
❌ Firewall blocking connection

## Need More Help?

Share:
1. The exact URL you're trying
2. The error message you see
3. The console output from `python run.py`
4. Your browser name and version

