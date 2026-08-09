import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "research_assistant")

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DB_NAME]

# Collections
documents_collection = db["documents"]
chats_collection = db["chats"]


async def init_indexes():
    """Create indexes once at startup. Text index enables /search."""
    await documents_collection.create_index(
        [("filename", "text"), ("extracted_text", "text"), ("summary", "text")]
    )
    await documents_collection.create_index("created_at")
