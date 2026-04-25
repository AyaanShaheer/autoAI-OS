import httpx
import json
import sys

BASE_ARCHITECT = "http://localhost:8001"
BASE_CODEGEN   = "http://localhost:8002"

print("🧠 Step 1: Calling Architect Agent...")
resp = httpx.post(
    f"{BASE_ARCHITECT}/api/v1/architect/design",
    json={
        "idea": "Build me a fraud detection system for fintech that processes 10k transactions per day",
        "target_scale": "medium",
        "constraints": ["no GPU required", "open source only"]
    },
    timeout=60.0
)

if resp.status_code != 200:
    print(f"❌ Architect failed: {resp.status_code} — {resp.text}")
    sys.exit(1)

arch = resp.json()
print(f"✅ Architecture received: {arch['project_name']} ({arch['domain']}, {arch['complexity']})")
print(f"   Models: {[m['algorithm'] for m in arch['models']]}")
print(f"   Tech stack: {arch['tech_stack']}")

print("\n⚙️  Step 2: Calling Code Generator...")
resp2 = httpx.post(
    f"{BASE_CODEGEN}/api/v1/codegen/generate-and-save",
    json={"architecture": arch},
    timeout=30.0
)

if resp2.status_code != 200:
    print(f"❌ CodeGen failed: {resp2.status_code} — {resp2.text}")
    sys.exit(1)

result = resp2.json()
print(f"✅ Files written to: {result['output_dir']}")
print(f"\n📁 Generated files ({len(result['files_written'])}):")
for f in result['files_written']:
    print(f"   {f}")

print(f"\n🚀 Run commands:")
for cmd in result['run_commands']:
    print(f"   {cmd}")

print(f"\n📋 Setup instructions:")
for step in result['setup_instructions']:
    print(f"   {step}")

print("\n🎉 Full pipeline working end-to-end!")
