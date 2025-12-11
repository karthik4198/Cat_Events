"""Simplified run script to test server startup"""
import os
import sys

print("=" * 60)
print("Starting Anniversary Event App")
print("=" * 60)

# Set environment
os.environ.setdefault('FLASK_ENV', 'development')

# Import and create app
try:
    from app import create_app
    print("✓ App module imported")
    
    app = create_app()
    print("✓ App created")
except Exception as e:
    print(f"❌ Error creating app: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Check certificates
cert_path = 'certs/cert.pem'
key_path = 'certs/key.pem'
certs_exist = os.path.exists(cert_path) and os.path.exists(key_path)

use_https = False
ssl_context = None

if certs_exist:
    use_https = True
    ssl_context = (cert_path, key_path)
    print(f"✓ SSL certificates found - HTTPS enabled")
    print(f"  Certificate: {cert_path}")
    print(f"  Private Key: {key_path}")
else:
    print("⚠️  No SSL certificates - using HTTP")
    print("   (Camera won't work on mobile without HTTPS)")

# Configuration
host = '0.0.0.0'
port = int(os.environ.get('PORT', 5000))
debug = os.environ.get('DEBUG', 'True').lower() == 'true'

print("\n" + "=" * 60)
if use_https:
    print(f"🌐 Server starting with HTTPS")
    print(f"   Local:  https://localhost:{port}")
    print(f"   Network: https://YOUR_IP:{port}")
    print(f"\n⚠️  Browser will show security warning")
    print(f"   Click 'Advanced' → 'Proceed' to continue")
else:
    print(f"🌐 Server starting with HTTP")
    print(f"   Local:  http://localhost:{port}")
    print(f"   Network: http://YOUR_IP:{port}")
print("=" * 60)
print("\nPress CTRL+C to stop the server\n")

# Start server
try:
    app.run(host=host, port=port, debug=debug, ssl_context=ssl_context)
except KeyboardInterrupt:
    print("\n\nServer stopped by user")
except Exception as e:
    print(f"\n❌ Error starting server: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

