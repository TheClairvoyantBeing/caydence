import os
from huggingface_hub import snapshot_download
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("HF_TOKEN")

print(f"Token present: {bool(token)}")
if token:
    print(f"Token starts with: {token[:4]}...")

try:
    print("Testing snapshot_download for ResembleAI/chatterbox-turbo...")
    path = snapshot_download(
        repo_id="ResembleAI/chatterbox-turbo",
        token=token if token else True,
        allow_patterns=["*.safetensors", "*.json", "*.txt", "*.pt", "*.model"]
    )
    print(f"✅ Success! Downloaded to: {path}")
    print("Contents:")
    print(os.listdir(path))
except Exception as e:
    print(f"❌ Failed: {e}")
