"""python -m astralmood  →  sobe a API em http://localhost:8000 (lê backend/.env se existir)."""
import os
from pathlib import Path

env = Path(__file__).resolve().parents[1] / ".env"
if env.exists():
    for line in env.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

import uvicorn  # noqa: E402

uvicorn.run("astralmood.api:app", host="127.0.0.1", port=int(os.getenv("PORT", "8000")), reload=False)
