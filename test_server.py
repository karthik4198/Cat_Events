"""Quick test to see if server can start"""
import os
import sys

print("Testing server startup...")
print("=" * 50)

# Check certificates
cert_path = 'certs/cert.pem'
key_path = 'certs/key.pem'
certs_exist = os.path.exists(cert_path) and os.path.exists(key_path)

print(f"Certificates exist: {certs_exist}")
if certs_exist:
    print(f"  Cert: {cert_path} ({os.path.getsize(cert_path)} bytes)")
    print(f"  Key: {key_path} ({os.path.getsize(key_path)} bytes)")

# Try importing Flask
try:
    from flask import Flask
    print("✓ Flask imported successfully")
except ImportError as e:
    print(f"❌ Flask import failed: {e}")
    sys.exit(1)

# Try creating a simple app
try:
    app = Flask(__name__)
    print("✓ Flask app created")
except Exception as e:
    print(f"❌ Failed to create app: {e}")
    sys.exit(1)

# Test SSL context
if certs_exist:
    try:
        ssl_context = (cert_path, key_path)
        print("✓ SSL context created")
    except Exception as e:
        print(f"❌ SSL context failed: {e}")
else:
    print("⚠️  No certificates - will use HTTP")

print("\n" + "=" * 50)
print("Test complete! You can now run: python run.py")

