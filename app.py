import asyncio
import os
import threading
from flask import Flask
from aytgcalls import AyClient, AyCreds

# .env file load karein (local testing ke liye)
from dotenv import load_dotenv
load_dotenv()

# ================= CONFIG =================
API_ID = int(os.environ.get("API_ID", 0))
API_HASH = os.environ.get("API_HASH", "")
STRING_SESSION = os.environ.get("STRING_SESSION", "")
TARGET_CHAT_ID = int(os.environ.get("TARGET_CHAT_ID", -1004441985121))

os.environ["API_ID"] = str(API_ID)
os.environ["API_HASH"] = API_HASH
os.environ["STRING_SESSION"] = STRING_SESSION

# ... baaki code same rahega

# ================= Flask Health Check (Render ke liye zaroori) =================
app = Flask(__name__)

@app.route('/')
def health():
    return "VC Bot is Running", 200

def run_flask():
    # Render PORT environment variable deta hai, default 10000
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

# ================= VC Join Logic =================
async def vc_loop():
    print("VC Loop shuru ho raha hai...")
    client = AyClient(AyCreds.from_env())
    await client.start()
    print(f"✅ UserBot login ho gaya. Target: {TARGET_CHAT_ID}")

    while True:
        try:
            # VC join karne ki koshish
            await client.join(TARGET_CHAT_ID)
            print("🎤 VC join request bhej di gayi.")
            # Agar successfully join ho gaya, toh thodi der wait karo
            await asyncio.sleep(60)
        except Exception as e:
            print(f"❌ VC join error: {e}")
            # Error aane par 30 second baad retry karo
            await asyncio.sleep(30)

def run_vc():
    # Naya event loop create karke chalana, kyunki Flask ke thread mein loop nahi hota
    asyncio.run(vc_loop())

# ================= Main =================
if __name__ == "__main__":
    # VC thread start karo
    vc_thread = threading.Thread(target=run_vc, daemon=True)
    vc_thread.start()
    
    # Flask ko main thread mein chalao (Render isi ko detect karega)
    run_flask()
