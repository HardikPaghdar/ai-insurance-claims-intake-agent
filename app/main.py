import json
from pathlib import Path
from uuid import uuid4
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AI Insurance Claims Intake & Triage Agent")
records = json.loads((Path(__file__).parent / "data.json").read_text())
actions = {}
def assess(item, records):
    fields = dict((k.strip().lower(), v.strip()) for line in item["text"].splitlines() if ":" in line for k,v in [line.split(":",1)])
    missing = sorted({"claim_form","incident_report","photos"} - set(item["documents"]))
    absent = [k for k in ("policy","incident","claimant") if not fields.get(k)]
    duplicate = any(r["id"] != item["id"] and r["text"] == item["text"] for r in records)
    score = min(100, 20*len(missing)+15*len(absent)+20*duplicate+30*item["urgent"])
    return {"id":item["id"],"fields":fields,"missing_documents":missing,"missing_fields":absent,"possible_duplicate":duplicate,"priority":score,"recommendation":"Adjuster review" if duplicate or item["urgent"] else "Request missing evidence" if missing or absent else "Ready for adjuster review","evidence":item["documents"]}

class Review(BaseModel):
    decision: Literal["approved","rejected"]
    reviewer: str = Field(min_length=2)
    note: str = ""

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/api/queue")
def queue():
    return sorted([assess(r,records) for r in records],key=lambda r:r["priority"],reverse=True)

@app.get("/api/records/{record_id}")
def detail(record_id: str):
    for r in records:
        if r["id"] == record_id:
            return assess(r,records)
    raise HTTPException(404,"Record not found")

@app.post("/api/records/{record_id}/actions")
def draft(record_id: str):
    result = detail(record_id)
    key = uuid4().hex
    actions[key] = {"id":key,"assessment":result,"status":"pending_approval","executed":False}
    return actions[key]

@app.get("/api/actions")
def list_actions():
    return list(actions.values())

@app.post("/api/actions/{action_id}/decision")
def decide(action_id: str, review: Review):
    if action_id not in actions:
        raise HTTPException(404,"Action not found")
    action = actions[action_id]
    if action["status"] != "pending_approval":
        raise HTTPException(409,"Already reviewed")
    action.update(status=review.decision,review=review.model_dump())
    return action
