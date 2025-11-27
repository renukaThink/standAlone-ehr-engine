"""
Database connection and configuration.
"""
from motor.motor_asyncio import AsyncIOMotorClient
from config.settings import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database connection manager."""
    
    client: Optional[AsyncIOMotorClient] = None
    database = None


db = Database()


async def connect_to_mongo():
    """Create database connection with connection pool settings."""
    try:
        db.client = AsyncIOMotorClient(
            settings.MONGODB_URI,
            maxPoolSize=100,
            minPoolSize=10,
            maxIdleTimeMS=45000,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=10000,
        )
        # Extract database name from URI or use default
        database_name = settings.MONGODB_URI.split("/")[-1].split("?")[0]
        db.database = db.client[database_name]
        
        # Test connection
        await db.client.admin.command('ping')
        logger.info(f"Connected to MongoDB: {database_name} (pool: max=100, min=10)")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {str(e)}")
        raise


async def close_mongo_connection():
    """Close database connection."""
    if db.client:
        db.client.close()
        logger.info("Disconnected from MongoDB")


def get_database():
    """Get database instance."""
    return db.database

