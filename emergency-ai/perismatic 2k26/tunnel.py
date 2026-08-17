from pyngrok import ngrok, conf
import time

# Start tunnel to port 8000 (where FastAPI + React app runs)
print("\n🚀 Starting public tunnel...")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

try:
    tunnel = ngrok.connect(8000, "http")
    public_url = tunnel.public_url

    print(f"\n✅ YOUR PUBLIC LINK:")
    print(f"\n   🌐  {public_url}")
    print(f"\n   📱  Share this link to access from any device")
    print(f"\n   🔗  API: {public_url}/api/health")
    print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("   Press Ctrl+C to stop the tunnel")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")

    # Keep alive
    while True:
        time.sleep(1)

except KeyboardInterrupt:
    print("\n🛑 Tunnel stopped.")
    ngrok.kill()
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTo get a free ngrok token:")
    print("1. Go to https://ngrok.com/signup")
    print("2. Copy your authtoken")
    print("3. Run: python -c \"from pyngrok import ngrok; ngrok.set_auth_token('YOUR_TOKEN')\"")
    print("4. Then run this script again")
