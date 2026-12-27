"""Independent read-only reliability demonstration. No real account or order."""
import json
from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel,Field
from future_agi_demo.retail_agent import RetailAgent

router=APIRouter()
here=Path(__file__).parent
class Ask(BaseModel):
    text:str=Field(min_length=1,max_length=400)

@router.get("/reliability",response_class=HTMLResponse)
def page():return (here/"index.html").read_text()

@router.post("/api/reliability/ask")
def ask(data:Ask):
    return JSONResponse(RetailAgent().ask(data.text),headers={"Cache-Control":"no-store"})

@router.get("/api/reliability/evidence")
def evidence():
    data=json.loads((here/"evaluation.json").read_text())
    return JSONResponse(data,headers={"Cache-Control":"public,max-age=300"})
