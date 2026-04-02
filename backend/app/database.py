from pymongo import MongoClient
from pymongo.collection import Collection
from app.config import get_settings


settings = get_settings()
client = MongoClient(settings.mongodb_uri)
db = client[settings.mongodb_db]


class Collections:
    users: Collection = db["users"]
    tokens: Collection = db["tokens"]
    transactions: Collection = db["transactions"]
    logs: Collection = db["logs"]


def ensure_indexes() -> None:
    Collections.users.create_index("email", unique=True)
    Collections.tokens.create_index("token", unique=True)
    Collections.transactions.create_index("transaction_id", unique=True)
    Collections.logs.create_index("time")
