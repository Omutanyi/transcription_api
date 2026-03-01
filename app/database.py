import ssl
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import get_settings
client: AsyncIOMotorClient = None  # type: ignore

settings = get_settings()

async def connect_db():
    global client
    client = AsyncIOMotorClient(
        settings.mongodb_url,
        tls=True,
        tlsAllowInvalidCertificates=True,
        serverSelectionTimeoutMS=30000,
        connectTimeoutMS=20000,
        socketTimeoutMS=20000,
    )
    try:
        print("Attempting to connect to MongoDB...")
        print(f"Using URI: {settings.mongodb_url[:30]}...")
        await client.server_info()
        await client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        raise

async def close_db():
    global client
    if client:
        client.close()

def get_database():
    return client[settings.database_name]
