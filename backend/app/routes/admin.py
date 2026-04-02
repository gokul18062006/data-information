from fastapi import APIRouter
from app.database import Collections


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/transactions")
def list_transactions(limit: int = 50):
    data = list(Collections.transactions.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit))
    return {"count": len(data), "transactions": data}


@router.get("/logs")
def list_logs(limit: int = 100):
    data = list(Collections.logs.find({}, {"_id": 0}).sort("time", -1).limit(limit))
    return {"count": len(data), "logs": data}
