"""Quick script to run the app with HTTPS enabled"""
import os
import subprocess
import sys

# Set HTTPS environment variable
os.environ['USE_HTTPS'] = 'True'

# Check if certificates exist
cert_path = 'certs/cert.pem'
key_path = 'certs/key.pem'

if not os.path.exists(cert_path) or not os.path.exists(key_path):
    print("⚠️  SSL certificates not found!")
    print(f"   Certificate: {cert_path}")
    print(f"   Private Key: {key_path}")
    print("\n📝 Generating certificates...")
    
    try:
        subprocess.run([sys.executable, 'generate_cert.py'], check=True)
        print("\n✓ Certificates generated successfully!")
    except subprocess.CalledProcessError:
        print("\n❌ Failed to generate certificates.")
        print("   Please run: python generate_cert.py")
        sys.exit(1)

print("\n🔒 Starting server with HTTPS...")
print("   Access at: https://localhost:5000")
print("   (or https://YOUR_IP:5000 for network access)\n")

# Import and run the app
from run import app
import run

if __name__ == '__main__':
    # This will use the HTTPS configuration from run.py
    exec(open('run.py').read())

