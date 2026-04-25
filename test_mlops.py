import httpx, json, time

print("🧠 Step 1: Architect Agent → architecture...")
arch = httpx.post("http://localhost:8001/api/v1/architect/design",
    json={"idea": "fraud detection for fintech", "target_scale": "medium"},
    timeout=60).json()
print(f"✅ {arch['project_name']}")

print("\n⚙️  Step 2: Code Generator → files...")
result = httpx.post("http://localhost:8002/api/v1/codegen/generate-and-save",
    json={"architecture": arch}, timeout=30).json()
project_dir = result["output_dir"]
print(f"✅ Files at: {project_dir}")

print("\n🏋️  Step 3: Model Trainer → train + register...")
job = httpx.post("http://localhost:8004/api/v1/trainer/run",
    json={
        "project_name": arch["project_name"],
        "project_dir": project_dir,
        "mlflow_tracking_uri": "http://localhost:5000"
    },
    timeout=300).json()

print(f"✅ Job: {job['job_id']} | Status: {job['status']}")
if job.get("metrics"):
    print(f"   Metrics: {job['metrics']}")
if job.get("model_uri"):
    print(f"   Model URI: {job['model_uri']}")
if job.get("error"):
    print(f"   ⚠️  Error: {job['error'][:300]}")

print(f"\n🌐 View in MLflow UI: http://localhost:5000")
print("🎉 MLOps pipeline complete!")
