# HTTPS Setup Guide

This guide explains how to enable HTTPS for the Anniversary Event Application, which is **required for mobile camera access** and provides secure communication.

## Quick Start (Development)

### Option 1: Generate Self-Signed Certificate (Recommended for Testing)

1. **Generate certificates:**
   ```bash
   python generate_cert.py
   ```
   This creates `certs/cert.pem` and `certs/key.pem`

2. **Run with HTTPS:**
   ```bash
   set USE_HTTPS=True
   python run.py
   ```

3. **Access the app:**
   - Open `https://localhost:5000` in your browser
   - You'll see a security warning (this is normal for self-signed certificates)
   - Click "Advanced" → "Proceed to localhost (unsafe)" to continue

### Option 2: Use OpenSSL (Alternative)

```bash
# Create certs directory
mkdir certs

# Generate self-signed certificate
openssl req -x509 -newkey rsa:4096 -nodes -out certs/cert.pem -keyout certs/key.pem -days 365

# When prompted, enter:
# Country: US
# State: Your State
# City: Your City
# Organization: Your Organization
# Common Name: localhost (or your IP address)
```

Then set environment variables:
```bash
set USE_HTTPS=True
set SSL_CERT_PATH=certs/cert.pem
set SSL_KEY_PATH=certs/key.pem
python run.py
```

## Mobile Device Access

### For Local Network Access:

1. **Find your computer's IP address:**
   - Windows: `ipconfig` (look for IPv4 Address)
   - Mac/Linux: `ifconfig` or `ip addr`

2. **Access from mobile device:**
   - Open `https://YOUR_IP:5000` on your mobile device
   - Example: `https://192.168.1.100:5000`

3. **Accept the certificate warning:**
   - Mobile browsers will show a security warning
   - Tap "Advanced" → "Proceed" or "Continue"
   - This is safe for local development

### Important Notes:

- **Self-signed certificates** show warnings but work for development
- **Mobile camera access requires HTTPS** - HTTP will not work
- For production, use a trusted certificate (see below)

## Production HTTPS Setup

### Option 1: Let's Encrypt (Free, Recommended)

1. **Install Certbot:**
   ```bash
   sudo apt-get update
   sudo apt-get install certbot python3-certbot-nginx
   ```

2. **Get certificate:**
   ```bash
   sudo certbot --nginx -d yourdomain.com
   ```

3. **Auto-renewal:**
   Certbot sets up automatic renewal. Test with:
   ```bash
   sudo certbot renew --dry-run
   ```

### Option 2: Using Nginx as Reverse Proxy

See `DEPLOYMENT_GUIDE.txt` for complete nginx configuration with SSL.

### Option 3: Cloud Provider SSL

- **Heroku**: Automatic HTTPS with Let's Encrypt
- **AWS**: Use AWS Certificate Manager (ACM)
- **Google Cloud**: Use Google-managed SSL certificates
- **Azure**: Use App Service certificates

## Environment Variables

```bash
# Enable HTTPS
USE_HTTPS=True

# Certificate paths (optional, defaults to certs/cert.pem and certs/key.pem)
SSL_CERT_PATH=/path/to/cert.pem
SSL_KEY_PATH=/path/to/key.pem

# Port (default: 5000)
PORT=5000
```

## Troubleshooting

### Certificate Not Found Error

**Problem:** `HTTPS requested but certificates not found`

**Solution:**
1. Run `python generate_cert.py` to create certificates
2. Or set `USE_HTTPS=False` to use HTTP (camera won't work on mobile)

### Browser Security Warning

**Problem:** Browser shows "Not Secure" or certificate warning

**Solution:**
- This is normal for self-signed certificates
- Click "Advanced" → "Proceed" to continue
- For production, use a trusted certificate

### Mobile Camera Still Not Working

**Problem:** Camera access denied even with HTTPS

**Solution:**
1. Ensure you're using `https://` not `http://`
2. Check browser permissions for camera access
3. Try a different browser (Chrome, Safari, Firefox)
4. Clear browser cache and try again

### Connection Refused on Mobile

**Problem:** Can't connect from mobile device

**Solution:**
1. Ensure firewall allows port 5000
2. Use your computer's IP address, not `localhost`
3. Ensure both devices are on the same network
4. Try disabling firewall temporarily to test

## Security Best Practices

### Development:
- ✅ Self-signed certificates are OK
- ✅ Local network access is fine
- ⚠️ Don't use in production

### Production:
- ✅ Use Let's Encrypt or trusted CA
- ✅ Enable `SESSION_COOKIE_SECURE = True`
- ✅ Use strong `SECRET_KEY` and `ENCRYPTION_KEY`
- ✅ Enable security headers (see DEPLOYMENT_GUIDE.txt)
- ✅ Use reverse proxy (nginx) for better security

## Testing HTTPS

1. **Check if HTTPS is enabled:**
   - URL should start with `https://`
   - Browser should show a lock icon (or warning for self-signed)

2. **Test camera access:**
   - Open admin scanner page
   - Click "Start Camera"
   - Should request camera permission (not show error)

3. **Verify secure cookies:**
   - Open browser developer tools
   - Check cookies - they should have "Secure" flag when HTTPS is enabled

## Quick Commands

```bash
# Generate certificates
python generate_cert.py

# Run with HTTPS
set USE_HTTPS=True && python run.py

# Run without HTTPS (HTTP only)
python run.py

# Check if certificates exist
dir certs
```

## Need Help?

- Check `TROUBLESHOOTING.txt` for common issues
- Review `DEPLOYMENT_GUIDE.txt` for production setup
- Ensure all dependencies are installed: `pip install -r requirements.txt`

