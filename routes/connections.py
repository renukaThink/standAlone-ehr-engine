"""
Routes for EHR connection management.
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from schemas.ehr_schemas import EHRConnectionCreate, EHRConnectionResponse
from services.common.ehr_service import EHRService
from models.ehr_connection import EHRConnection
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/connections", tags=["connections"])


@router.post("", response_model=EHRConnectionResponse, status_code=201)
async def create_connection(connection: EHRConnectionCreate):
    """Create a new EHR connection."""
    try:
        result = await EHRService.create_connection(connection)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to create connection: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create connection")


@router.get("/{connection_id}", response_model=EHRConnectionResponse)
async def get_connection(connection_id: str):
    """Get EHR connection by ID."""
    connection = await EHRService.get_connection(connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    return EHRConnectionResponse(
        id=connection.id,
        provider=connection.provider,
        organization_id=connection.organization_id,
        is_active=connection.is_active,
        metadata=connection.metadata,
        created_at=connection.created_at,
        updated_at=connection.updated_at
    )


@router.get("", response_model=List[EHRConnectionResponse])
async def list_connections(organization_id: str = None):
    """List EHR connections, optionally filtered by organization."""
    from config.database import get_database
    
    db = get_database()
    if not db:
        raise HTTPException(status_code=500, detail="Database connection not available")
    
    connections_collection = db.ehr_connections
    query = {"is_active": True}
    if organization_id:
        query["organization_id"] = organization_id
    
    cursor = connections_collection.find(query)
    connections = []
    async for doc in cursor:
        connection = EHRConnectionResponse(
            id=doc["id"],
            provider=doc["provider"],
            organization_id=doc["organization_id"],
            is_active=doc.get("is_active", True),
            metadata=doc.get("metadata", {}),
            created_at=doc["created_at"],
            updated_at=doc["updated_at"]
        )
        connections.append(connection)
    
    return connections

