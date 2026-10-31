"""Deploy Synapse to a Daytona sandbox and print its public preview URL.

Run with the venv at ~/.venvs/synapse (Python 3.14):
    ~/.venvs/synapse/bin/python synapse/deploy.py

Re-running is near-idempotent: it reuses the sandbox named SANDBOX_NAME if it
already exists, re-uploads the code, restarts uvicorn, and reprints the URL.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import dotenv_values

from daytona import (
    CreateSandboxFromSnapshotParams,
    Daytona,
    DaytonaConfig,
    DaytonaNotFoundError,
    FileUpload,
)

SANDBOX_NAME = "synapse-hackathon"
APP_PORT = 8000
SYNAPSE_DIR = Path(__file__).resolve().parent
ENV_PATH = SYNAPSE_DIR / ".env"

EXCLUDED_NAMES = {".env", ".git", "__pycache__", ".DS_Store", "deploy.py"}


def load_env() -> dict[str, str]:
    if not ENV_PATH.exists():
        print(f"Missing {ENV_PATH} — copy .env.example to .env and fill it in.", file=sys.stderr)
        sys.exit(1)

    values = {k: v for k, v in dotenv_values(ENV_PATH).items() if v}
    required = ["DAYTONA_API_KEY", "NEO4J_URI", "NEO4J_USERNAME", "NEO4J_PASSWORD", "SYNAPSE_TOKEN"]
    missing = [k for k in required if k not in values]
    if missing:
        print(f"Missing required vars in .env: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)
    return values


def collect_uploads() -> list[FileUpload]:
    uploads: list[FileUpload] = []
    for path in SYNAPSE_DIR.rglob("*"):
        if path.is_dir():
            continue
        if EXCLUDED_NAMES & set(path.relative_to(SYNAPSE_DIR).parts):
            continue
        remote_path = f"synapse/{path.relative_to(SYNAPSE_DIR).as_posix()}"
        uploads.append(FileUpload(str(path), remote_path))
    return uploads


def get_or_create_sandbox(daytona: Daytona, env_vars: dict[str, str]):
    try:
        sandbox = daytona.get(SANDBOX_NAME)
        print(f"Reusing existing sandbox '{SANDBOX_NAME}' ({sandbox.id})")
        sandbox.update_env(env_vars)
        sandbox.start()
        return sandbox
    except DaytonaNotFoundError:
        pass

    print(f"Creating new sandbox '{SANDBOX_NAME}'...")
    params = CreateSandboxFromSnapshotParams(
        name=SANDBOX_NAME,
        language="python",
        env_vars=env_vars,
        labels={"project": "synapse"},
        public=True,
        auto_stop_interval=0,
    )
    return daytona.create(params, timeout=120)


def main() -> None:
    env_vars = load_env()

    daytona = Daytona(DaytonaConfig(api_key=env_vars["DAYTONA_API_KEY"]))
    sandbox = get_or_create_sandbox(daytona, env_vars)

    uploads = collect_uploads()
    print(f"Uploading {len(uploads)} files to sandbox...")
    sandbox.fs.upload_files(uploads)

    print("Installing dependencies...")
    install = sandbox.process.exec(
        "pip install -r requirements.txt",
        cwd="synapse",
        timeout=300,
    )
    if install.exit_code != 0:
        print(install.result, file=sys.stderr)
        print("pip install failed, aborting.", file=sys.stderr)
        sys.exit(1)

    print("Restarting app...")
    sandbox.process.exec("pkill -f 'uvicorn app:app' || true", cwd="synapse")
    sandbox.process.exec(
        "nohup uvicorn app:app --host 0.0.0.0 --port "
        f"{APP_PORT} > /tmp/synapse.log 2>&1 &",
        cwd="synapse",
        env=env_vars,
    )

    preview = sandbox.get_preview_link(APP_PORT)
    print(f"\nSynapse is live: {preview.url}")


if __name__ == "__main__":
    main()
