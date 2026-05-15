import asyncio
import json
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

from app.config import OUTPUT_DIR
from app.models import ConvertRequest, ConvertResponse
from app.services.converter_service import (
    convert_existing_nassa_module,
    stream_convert_nassa_module,
    stream_quick_convert,
)

app = FastAPI(title="NetLogo to Python Converter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Shared SSE helper ────────────────────────────────────────────────────────

_STOP = object()

def _safe_next(gen):
    try:
        return next(gen)
    except StopIteration:
        return _STOP


async def _stream_generator(gen):
    """Wrap a sync (event, data) generator as an async SSE byte stream."""
    loop = asyncio.get_running_loop()
    try:
        while True:
            result = await loop.run_in_executor(None, _safe_next, gen)
            if result is _STOP:
                break
            event, data = result
            if event == "status":
                payload = json.dumps({"type": "status", "message": data})
            elif event == "done":
                payload = json.dumps({"type": "done", **data})
            else:
                continue
            yield f"data: {payload}\n\n"
    except Exception as error:
        yield f"data: {json.dumps({'type': 'error', 'message': str(error)})}\n\n"

# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/")
def health_check():
    return {"status": "ok", "message": "NASSA AI Converter backend is running."}


@app.post("/convert", response_model=ConvertResponse)
def convert_module(request: ConvertRequest):
    try:
        result = convert_existing_nassa_module(
            module_link=request.module_link,
            full_name=request.full_name,
            email=request.email,
            surname=request.surname,
            orcid=request.orcid,
        )
        return ConvertResponse(
            module_id=result["module_id"],
            zip_filename=result["zip_filename"],
            download_url=f"/download/{result['zip_filename']}",
            message="Python implementation generated. Human review is still required before NASSA submission.",
        )
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@app.post("/convert/stream")
async def convert_module_stream(request: ConvertRequest):
    """SSE — streams progress as each NASSA file is generated."""
    gen = stream_convert_nassa_module(
        module_link=request.module_link,
        full_name=request.full_name,
        email=request.email,
        surname=request.surname,
        orcid=request.orcid,
    )

    async def generate():
        async for chunk in _stream_generator(gen):
            # Inject human-readable message into the done event
            if chunk.startswith('data: {"type": "done"'):
                evt = json.loads(chunk[6:])
                evt["message"] = "Python implementation generated. Human review is still required before NASSA submission."
                yield f"data: {json.dumps(evt)}\n\n"
            else:
                yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/quick/stream")
async def quick_convert_stream(file: UploadFile = File(...)):
    """SSE — accepts a .nlogo upload, streams progress, returns a .py file."""
    raw = await file.read()
    nlogo_text = raw.decode("utf-8", errors="replace")
    gen = stream_quick_convert(nlogo_text, file.filename or "model.nlogo")

    return StreamingResponse(
        _stream_generator(gen),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/download/{filename}")
def download_zip(filename: str):
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=file_path, filename=filename, media_type="application/zip")


@app.get("/download/py/{filename}")
def download_py(filename: str):
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path=file_path, filename=filename, media_type="text/x-python")
