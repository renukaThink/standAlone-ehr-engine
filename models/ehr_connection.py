"""
EHR connection model for storing provider credentials and configurations.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId
import uuid


class EHRConnection:
    """EHR connection configuration model."""
    
    def __init__(
        self,
        provider: str,  # "elation", "athena", "nexttech"
        organization_id: str,
        credentials: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
        is_active: bool = True,
        created_by: Optional[str] = None
    ):
        self.id = str(uuid.uuid4())
        self.provider = provider
        self.organization_id = organization_id
        self.credentials = credentials
        self.metadata = metadata or {}
        self.is_active = is_active
        self.created_by = created_by
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def to_dict(self) -> dict:
        """Convert to dictionary for MongoDB."""
        return {
            "id": self.id,
            "provider": self.provider,
            "organization_id": self.organization_id,
            "credentials": self.credentials,
            "metadata": self.metadata,
            "is_active": self.is_active,
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'EHRConnection':
        """Convert from MongoDB document."""
        connection = EHRConnection(
            provider=data["provider"],
            organization_id=data["organization_id"],
            credentials=data["credentials"],
            metadata=data.get("metadata", {}),
            is_active=data.get("is_active", True),
            created_by=data.get("created_by")
        )
        connection.id = data.get("id", str(uuid.uuid4()))
        connection.created_at = data.get("created_at", datetime.now())
        connection.updated_at = data.get("updated_at", datetime.now())
        return connection

