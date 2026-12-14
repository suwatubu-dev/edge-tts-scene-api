import os
import uuid
import edge_tts
from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="Edge-TTS Scene API")

class TTSRequest(BaseModel):
    text: str
    voice: str = "th-TH-NiwatNeural"
    rate: str = "+5%"
    pitch: str = "+0Hz"

def cleanup_file(path: str):
    if os.path.exists(path):
        try:
            os.remove(path)
        except Exception:
            pass

async def synthesize_to_file(text: str, voice: str, rate: str, pitch: str) -> str:
    clean_text = (text or "").strip()
    if not clean_text:
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    output_path = f"/tmp/tts_{uuid.uuid4().hex}.mp3"
    communicate = edge_tts.Communicate(
        text=clean_text,
        voice=voice,
        rate=rate,
        pitch=pitch
    )
    await communicate.save(output_path)
    return output_path

@app.get("/")
async def health_check():
    return {"status": "ok", "service": "edge-tts-scene-api"}

@app.post("/tts")
async def tts_post(req: TTSRequest, background_tasks: BackgroundTasks):
    try:
        file_path = await synthesize_to_file(req.text, req.voice, req.rate, req.pitch)
        background_tasks.add_task(cleanup_file, file_path)
        return FileResponse(
            path=file_path,
            media_type="audio/mpeg",
            filename="voiceover.mp3"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tts")
async def tts_get(
    background_tasks: BackgroundTasks,
    text: str = Query(...),
    voice: str = Query("th-TH-NiwatNeural"),
    rate: str = Query("+5%"),
    pitch: str = Query("+0Hz"),
):
    try:
        file_path = await synthesize_to_file(text, voice, rate, pitch)
        background_tasks.add_task(cleanup_file, file_path)
        return FileResponse(
            path=file_path,
            media_type="audio/mpeg",
            filename="voiceover.mp3"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
