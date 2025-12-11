"""Run the Flask application"""
import os
from app import create_app, db
from app.models import User, Verifier, AgendaItem, Performance, Activity, Vote, FoodLog

# Get configuration from environment or use default
config_name = os.environ.get('FLASK_ENV', 'development')

app = create_app(config_name)

@app.shell_context_processor
def make_shell_context():
    """Make models available in flask shell"""
    return {
        'db': db,
        'User': User,
        'Verifier': Verifier,
        'AgendaItem': AgendaItem,
        'Performance': Performance,
        'Activity': Activity,
        'Vote': Vote,
        'FoodLog': FoodLog
    }

# Initialize verifier accounts on startup
with app.app_context():
    if not Verifier.query.first():
        # Create 10 verifier accounts (V001-V010)
        for i in range(1, 11):
            verifier = Verifier(
                verifier_id=f'V{i:03d}',
                pin=f'{1000 + i}',
                name=f'Verifier {i}'
            )
            db.session.add(verifier)
        
        db.session.commit()
        print("✓ Verifier accounts initialized")

if __name__ == '__main__':
    # In production, the host should accept external connections
    debug_mode = os.environ.get('DEBUG', 'True').lower() == 'true'
    port = int(os.environ.get('PORT', 5000))
    # Allow connections from other devices on the network
    host = '0.0.0.0'
    
    # HTTPS Configuration - Auto-detect if certificates exist
    cert_path = os.environ.get('SSL_CERT_PATH', 'certs/cert.pem')
    key_path = os.environ.get('SSL_KEY_PATH', 'certs/key.pem')
    
    # Check if certificates exist
    certs_exist = os.path.exists(cert_path) and os.path.exists(key_path)
    
    # Use HTTPS if explicitly requested OR if certificates exist (auto-enable by default)
    use_https_env = os.environ.get('USE_HTTPS', '').lower()
    use_https = False
    ssl_context = None
    
    if use_https_env == 'true':
        # Explicitly requested HTTPS
        use_https = True
    elif use_https_env == 'false':
        # Explicitly disabled HTTPS
        use_https = False
    elif certs_exist:
        # Auto-enable HTTPS if certificates exist (default behavior)
        use_https = True
        print("\nSSL certificates found. Auto-enabling HTTPS...")
        print("   (Set USE_HTTPS=False to disable and use HTTP instead)")
    
    if use_https:
        if certs_exist:
            ssl_context = (cert_path, key_path)
            print(f"\n[OK] HTTPS enabled with certificates:")
            print(f"  Certificate: {cert_path}")
            print(f"  Private Key: {key_path}")
            print(f"\n[INFO] Server running at: https://{host}:{port}")
            print(f"   (or https://localhost:{port} for local access)")
            print(f"   For mobile: https://YOUR_IP:{port}")
        else:
            print(f"\n[WARNING] HTTPS requested but certificates not found!")
            print(f"   Certificate: {cert_path}")
            print(f"   Private Key: {key_path}")
            print(f"\n   Generating certificates automatically...")
            try:
                import subprocess
                import sys
                # Generate certificates
                result = subprocess.run([sys.executable, 'generate_cert.py'], 
                                      capture_output=True, text=True, check=True)
                print(result.stdout)
                # Verify certificates were created
                if os.path.exists(cert_path) and os.path.exists(key_path):
                    ssl_context = (cert_path, key_path)
                    print(f"[OK] Certificates generated successfully!")
                    print(f"\n[INFO] Server running at: https://{host}:{port}")
                    print(f"   (or https://localhost:{port} for local access)")
                    print(f"   For mobile: https://YOUR_IP:{port}")
                else:
                    raise Exception("Certificate files not found after generation")
            except subprocess.CalledProcessError as e:
                print(f"[ERROR] Failed to generate certificates:")
                print(f"   {e.stderr if e.stderr else 'Unknown error'}")
                print(f"\n   Please run manually: python generate_cert.py")
                print(f"   Falling back to HTTP...")
                use_https = False
            except Exception as e:
                print(f"[ERROR] Failed to generate certificates: {e}")
                print(f"\n   Please run: python generate_cert.py")
                print(f"   Falling back to HTTP...")
                use_https = False
    
    if not use_https:
        print(f"\n[INFO] Server running at: http://{host}:{port}")
        print(f"   (or http://localhost:{port} for local access)")
        print(f"\n[NOTE] To enable HTTPS (required for mobile camera access):")
        print(f"   Run: python generate_cert.py")
        print(f"   Then restart the server (certificates will auto-enable HTTPS)")
        print(f"   Or set USE_HTTPS=True explicitly")
    
    # Start the server with error handling
    try:
        if ssl_context:
            print(f"\n[START] Starting Flask server with HTTPS...")
            print(f"   If the page doesn't load, check:")
            print(f"   1. Browser shows security warning - click 'Advanced' -> 'Proceed'")
            print(f"   2. Try: https://127.0.0.1:{port} instead of localhost")
            print(f"   3. Check firewall isn't blocking port {port}")
        else:
            print(f"\n[START] Starting Flask server...")
        
        app.run(debug=debug_mode, host=host, port=port, ssl_context=ssl_context)
    except OSError as e:
        if "Address already in use" in str(e) or "address is already in use" in str(e).lower():
            print(f"\n[ERROR] Error: Port {port} is already in use!")
            print(f"   Another application is using port {port}")
            print(f"   Solution: Close the other app or change PORT environment variable")
        elif "Permission denied" in str(e).lower():
            print(f"\n[ERROR] Error: Permission denied on port {port}")
            print(f"   Solution: Try a different port (e.g., set PORT=8080)")
        else:
            print(f"\n[ERROR] Error starting server: {e}")
            if ssl_context:
                print(f"\n[NOTE] Trying without HTTPS (HTTP mode)...")
                print(f"   Set USE_HTTPS=False to disable HTTPS")
                try:
                    app.run(debug=debug_mode, host=host, port=port, ssl_context=None)
                except Exception as e2:
                    print(f"❌ Failed to start server: {e2}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        if ssl_context:
            print(f"\n💡 Try running without HTTPS:")
            print(f"   set USE_HTTPS=False")
            print(f"   python run.py")

