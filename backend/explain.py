"""POST /scan/{scan_id}/explain: plain-English report for a saved scan."""
import json
import os

from fastapi import APIRouter, Depends, HTTPException
from langchain_openai import ChatOpenAI
from sqlalchemy.orm import Session

import rag
from auth import get_current_user
from database import WalletScan, get_db

router = APIRouter()

SYSTEM = (
    "You help a fraud analyst understand a machine learning risk score for a crypto wallet. "
    "Do not change or second-guess the score, and never state that the wallet is fraudulent. "
    "SHAP values show direction and relative weight only: positive raised the score, negative lowered it. "
    "Use only the data and numbered notes given. Cite notes like [1] only when they fit. "
    "Write under 200 words: a summary, the main factors, and what to check manually."
)


def get_llm() -> ChatOpenAI:
    key, model = os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL")
    if not key or not model:
        raise HTTPException(503, "Set LLM_API_KEY and LLM_MODEL in backend/.env")
    return ChatOpenAI(api_key=key, model=model, base_url=os.getenv("LLM_BASE_URL") or None,
                      temperature=0.2, timeout=60)


@router.post("/scan/{scan_id}/explain")
def explain_scan(scan_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    scan = db.query(WalletScan).filter(
        WalletScan.scan_id == scan_id, WalletScan.user_id == user.id).first()
    if not scan:
        raise HTTPException(404, "Scan not found")

    shap = json.loads(scan.shap_data or "{}")
    top = sorted(shap.items(), key=lambda x: abs(x[1]), reverse=True)[:5]
    raised = [name for name, value in top if value > 0]
    llm = get_llm()

    try:
        notes = rag.search("Wallet fraud patterns involving " + ", ".join(raised or ["normal activity"]))
        # No wallet address or user details are sent to the LLM provider.
        data = {
            "blockchain": scan.blockchain,
            "risk_level": scan.risk_level,
            "fraud_probability": round(scan.fraud_probability, 3),
            "transaction_count": scan.transaction_count,
            "avg_value": scan.avg_value,
            "max_value": scan.max_value,
            "transactions_per_day": scan.transaction_frequency,
            "max_transactions_in_one_hour": scan.burst_activity,
            "top_shap_factors": dict(top),
        }
        context = "\n\n".join(f"[{n}] {note['text']}" for n, note in enumerate(notes, 1))
        reply = llm.invoke([("system", SYSTEM),
                            ("human", f"Scan data:\n{json.dumps(data)}\n\nNotes:\n{context}")])
    except Exception as e:
        print(f"Report failed for scan {scan_id}: {e}")
        raise HTTPException(502, "Could not create the report. Check the backend log.")

    return {"report": reply.content,
            "sources": [{"number": n, "title": note["text"].splitlines()[0].lstrip("# ")}
                        for n, note in enumerate(notes, 1)]}
