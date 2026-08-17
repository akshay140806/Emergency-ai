import pathlib
import uvicorn

# Single entrypoint for backend API + frontend static UI
if __name__ == "__main__":
    project_root = pathlib.Path(__file__).parent
    backend_app = project_root / "backend" / "main.py"

    print("\n🚨 GUARDIAN Emergency Response System")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("   App + API: http://localhost:8000")
    print("   Health:    http://localhost:8000/api/health")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")

    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=False)
