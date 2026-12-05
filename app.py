"""Web server: one page, the app routes, run state in memory.

    .venv/bin/python app.py        # http://127.0.0.1:8765
"""
import json
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from agent import Desk
from bank import FakeBank, OBPBank, load_env

load_env()
ROOT = Path(__file__).parent
SUPPLIERS = json.loads((ROOT / "data/suppliers.json").read_text())
INVOICES = json.loads((ROOT / "data/invoices.json").read_text())


def new_desk():
    bank = OBPBank() if os.environ.get("OBP_CONSUMER_KEY") else FakeBank(SUPPLIERS)
    return Desk(bank, INVOICES, SUPPLIERS)


app = FastAPI(title="TrustRail")
# DNS rebinding: only answer requests addressed to this machine.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.state.desk = new_desk()


@app.middleware("http")
async def same_origin(req: Request, call_next):
    """CSRF: a page on another site can POST here from the operator's browser. Browsers send Origin on POST."""
    origin = req.headers.get("origin")
    if req.method == "POST" and origin and origin != f"http://{req.headers.get('host')}":
        return JSONResponse({"error": "cross-site request refused"}, status_code=403)
    return await call_next(req)


app.mount("/static", StaticFiles(directory=ROOT / "static"))  # self-hosted fonts: the demo must work offline


def desk():
    return app.state.desk


@app.exception_handler(ValueError)
def conflict(_req: Request, e: ValueError):
    return JSONResponse({"error": str(e)}, status_code=409)


@app.get("/")
def page():
    return FileResponse(ROOT / "static/index.html")


@app.get("/api/invoices")
def invoices():
    return desk().snapshot()


@app.post("/api/run")
def run():
    desk().start_run()
    return {"ok": True}


@app.post("/api/invoices/{inv_id}/force")
def force(inv_id: str):
    return desk().force(inv_id)


@app.post("/api/invoices/{inv_id}/reply")
def reply(inv_id: str, body: dict):
    return desk().reply(inv_id, body.get("answer"))


@app.post("/api/invoices/{inv_id}/approve")
def approve(inv_id: str):
    return desk().approve(inv_id)


@app.post("/api/invoices/{inv_id}/confirm")
def confirm(inv_id: str, body: dict):
    return desk().confirm(inv_id, str(body.get("code", "")))


@app.post("/api/reset")
def reset():
    """Reload the four invoices so the demo can run again. The bank keeps its payees and payments."""
    if desk().busy():
        raise ValueError("Wait for the run or payment in progress to finish")
    old = desk()
    app.state.desk = Desk(old.bank, INVOICES, SUPPLIERS) if old.bank.mode == "obp" else new_desk()
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn
    # Own port: 8000 is shared with other local projects.
    uvicorn.run(app, host="127.0.0.1", port=8765)
