"""FastAPI web demo + Twilio Conversation Relay integration boundary."""
import os, json, hmac, hashlib, base64, asyncio
from urllib.parse import parse_qsl, urlsplit
from xml.etree.ElementTree import Element, SubElement, tostring
from pathlib import Path
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel, Field
from agent import Session, GREET
from model import classify

app=FastAPI(title="Nexus VoiceDesk",version="0.1.0")
base=os.getenv("PUBLIC_BASE_URL","").rstrip("/")
auth=os.getenv("TWILIO_AUTH_TOKEN","")
# Provider configuration is intentionally explicit: do not assume Bengali provider compatibility.
relay_lang=os.getenv("RELAY_LANGUAGE","")
stt=os.getenv("RELAY_STT_PROVIDER","")
speech_model=os.getenv("RELAY_SPEECH_MODEL","")
tts=os.getenv("RELAY_TTS_PROVIDER","")
voice=os.getenv("RELAY_VOICE","")
def configured():
    try:
        u=urlsplit(base)
        return bool(auth and u.scheme=="https" and u.hostname and not u.path and not u.query and not u.fragment and not u.username and all((relay_lang,stt,speech_model,tts,voice)))
    except ValueError: return False

def signature(url, pairs=()):
    suffix="".join(k+v for k,v in sorted(set(pairs)))
    return base64.b64encode(hmac.new(auth.encode(),(url+suffix).encode(),hashlib.sha1).digest()).decode()
def valid_signature(actual,url,pairs=()):
    if not auth or not actual: return False
    # Twilio documents the trailing-slash variant for WSS handshakes.
    candidates=[url,url+"/"] if url.startswith("wss://") else [url]
    return any(hmac.compare_digest(signature(u,pairs),actual) for u in candidates)

@app.get("/",response_class=HTMLResponse)
def home():
    return (Path(__file__).parent/"static"/"index.html").read_text()
@app.get("/healthz")
def health():
    return {"status":"ok","relay_configured":configured(),"live_call_verified":False,"demo_mode":"local rules-based"}
class DemoInput(BaseModel):
    message:str=Field(min_length=1,max_length=500)
    pending:str|None=None

@app.post("/api/demo")
def demo(body:DemoInput):
    # Only allow predefined, non-sensitive categories; no persistent or shared user data.
    if body.pending not in (None,"human_support","order_inquiry"):
        raise HTTPException(400,"Invalid pending category")
    session=Session(pending=body.pending)
    out=session.answer(body.message)
    return {**out,"pending":session.pending,"mode":"simulation"}

@app.post("/voice")
async def voice_hook(request:Request):
    if not configured(): raise HTTPException(503,"Relay not configured")
    if request.url.query: raise HTTPException(400,"Query not supported")
    if "application/x-www-form-urlencoded" not in request.headers.get("content-type",""):
        raise HTTPException(415,"Form required")
    raw=await request.body()
    if len(raw)>16000: raise HTTPException(413)
    try: pairs=parse_qsl(raw.decode(),keep_blank_values=True,max_num_fields=100)
    except (ValueError,UnicodeError): raise HTTPException(400)
    if not valid_signature(request.headers.get("X-Twilio-Signature"),base+"/voice",pairs):
        raise HTTPException(403)
    root=Element("Response"); connect=SubElement(root,"Connect")
    ws="wss://"+urlsplit(base).netloc+"/relay"
    SubElement(connect,"ConversationRelay",{"url":ws,"welcomeGreeting":GREET if relay_lang.startswith("bn") else "Welcome to Nexus VoiceDesk, an AI demo receptionist. How can I help?","language":relay_lang,"transcriptionProvider":stt,"speechModel":speech_model,"ttsProvider":tts,"voice":voice})
    return Response(tostring(root,encoding="unicode"),media_type="application/xml")

@app.websocket("/relay")
async def relay(socket:WebSocket):
    if socket.url.query or not configured() or not valid_signature(socket.headers.get("X-Twilio-Signature"),"wss://"+urlsplit(base).netloc+"/relay"):
        await socket.close(code=1008);return
    await socket.accept()
    session=Session()
    started=False
    try:
        async with asyncio.timeout(240):
            while session.turns<20:
                raw=await socket.receive_text()
                if len(raw)>8000:
                    await socket.close(code=1009);return
                try: msg=json.loads(raw)
                except ValueError: continue
                if not isinstance(msg,dict): continue
                if msg.get("type")=="setup":
                    if started: continue
                    started=True
                elif started and msg.get("type")=="prompt" and msg.get("last") is True and isinstance(msg.get("voicePrompt"),str):
                    utterance=msg["voicePrompt"]
                    # Deterministic answers always take precedence. Optional model only
                    # resolves unknown intent using a local inference service.
                    result=session.answer(utterance)
                    if result["intent"]=="clarify" and not session.pending:
                        label=await classify(utterance)
                        if label:
                            bn=any("\u0980" <= c <= "\u09ff" for c in utterance)
                            translated={"rice":"চাল","oil":"তেল","soap":"সাবান","hours":"সময়","human":"মানুষ","order":"অর্ডার"}.get(label,label) if bn else label
                            session.turns-=1
                            result=session.answer(translated)
                    # English-only fallback must be spoken in the configured language; caller use
                    # bilingual only after supported Bengali STT/TTS is verified.
                    await socket.send_json({"type":"text","token":result["reply"],"last":True,"interruptible":True})
    except (WebSocketDisconnect,TimeoutError): pass
    finally:
        try: await socket.close()
        except RuntimeError: pass

from shop import router as shop_router
app.include_router(shop_router)

from future_agi_demo.web import router as reliability_router
app.include_router(reliability_router)
