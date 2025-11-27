"""
EHR service for managing connections and operations.
"""
from typing import Dict, Any, List, Optional
from config.database import get_database
from models.ehr_connection import EHRConnection
from services.ehr_providers.factory import EHRClientFactory
from services.ehr_providers.base_ehr_client import BaseEHRClient
from schemas.ehr_schemas import (
    PatientCreate, PatientResponse, AppointmentCreate, AppointmentResponse,
    EHRProvider, EHRConnectionCreate, EHRConnectionResponse
)
import logging

logger = logging.getLogger(__name__)


class EHRService:
    """Service for EHR operations."""
    
    @staticmethod
    async def create_connection(connection_data: EHRConnectionCreate, created_by: Optional[str] = None) -> EHRConnectionResponse:
        """Create a new EHR connection."""
        db = get_database()
        if not db:
            raise ValueError("Database connection not available")
        
        connection = EHRConnection(
            provider=connection_data.provider.value,
            organization_id=connection_data.organization_id,
            credentials=connection_data.credentials,
            metadata=connection_data.metadata or {},
            created_by=created_by
        )
        
        # Validate connection by creating a test client
        try:
            client = EHRClientFactory.create_client(
                connection_data.provider,
                connection_data.credentials,
                connection_data.organization_id
            )
            health = await client.health_check()
            if health.get("status") != "healthy":
                raise ValueError(f"Connection validation failed: {health.get('error', 'Unknown error')}")
        except Exception as e:
            logger.error(f"Failed to validate EHR connection: {str(e)}")
            raise ValueError(f"Invalid EHR connection: {str(e)}")
        
        # Store connection
        connections_collection = db.ehr_connections
        await connections_collection.insert_one(connection.to_dict())
        
        return EHRConnectionResponse(
            id=connection.id,
            provider=connection.provider,
            organization_id=connection.organization_id,
            is_active=connection.is_active,
            metadata=connection.metadata,
            created_at=connection.created_at,
            updated_at=connection.updated_at
        )
    
    @staticmethod
    async def get_connection(connection_id: str) -> Optional[EHRConnection]:
        """Get EHR connection by ID."""
        db = get_database()
        if not db:
            return None
        
        connections_collection = db.ehr_connections
        data = await connections_collection.find_one({"id": connection_id, "is_active": True})
        if not data:
            return None
        
        return EHRConnection.from_dict(data)
    
    @staticmethod
    async def get_connection_by_org(organization_id: str, provider: Optional[EHRProvider] = None) -> Optional[EHRConnection]:
        """Get active EHR connection for organization."""
        db = get_database()
        if not db:
            return None
        
        connections_collection = db.ehr_connections
        query = {"organization_id": organization_id, "is_active": True}
        if provider:
            query["provider"] = provider.value
        
        data = await connections_collection.find_one(query)
        if not data:
            return None
        
        return EHRConnection.from_dict(data)
    
    @staticmethod
    async def get_ehr_client(organization_id: str, provider: Optional[EHRProvider] = None) -> BaseEHRClient:
        """
        Get EHR client for organization.
        
        Args:
            organization_id: Organization identifier
            provider: Optional provider filter
            
        Returns:
            EHR client instance
            
        Raises:
            ValueError: If no active connection found
        """
        connection = await EHRService.get_connection_by_org(organization_id, provider)
        if not connection:
            raise ValueError(f"No active EHR connection found for organization: {organization_id}")
        
        provider_enum = EHRProvider(connection.provider)
        return EHRClientFactory.create_client(
            provider_enum,
            connection.credentials,
            connection.organization_id
        )
    
    @staticmethod
    async def create_patient(
        organization_id: str,
        patient: PatientCreate,
        provider: Optional[EHRProvider] = None
    ) -> PatientResponse:
        """Create a patient in EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.create_patient(patient)
    
    @staticmethod
    async def get_patient(
        organization_id: str,
        patient_id: str,
        provider: Optional[EHRProvider] = None
    ) -> PatientResponse:
        """Get a patient from EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.get_patient(patient_id)
    
    @staticmethod
    async def search_patients(
        organization_id: str,
        query: Dict[str, Any],
        limit: int = 50,
        offset: int = 0,
        provider: Optional[EHRProvider] = None
    ) -> List[PatientResponse]:
        """Search patients in EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.search_patients(query, limit, offset)
    
    @staticmethod
    async def create_appointment(
        organization_id: str,
        appointment: AppointmentCreate,
        provider: Optional[EHRProvider] = None
    ) -> AppointmentResponse:
        """Create an appointment in EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.create_appointment(appointment)
    
    @staticmethod
    async def get_appointment(
        organization_id: str,
        appointment_id: str,
        provider: Optional[EHRProvider] = None
    ) -> AppointmentResponse:
        """Get an appointment from EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.get_appointment(appointment_id)
    
    @staticmethod
    async def get_appointments(
        organization_id: str,
        patient_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        provider: Optional[EHRProvider] = None
    ) -> List[AppointmentResponse]:
        """Get appointments from EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.get_appointments(patient_id, start_date, end_date, limit, offset)
    
    @staticmethod
    async def cancel_appointment(
        organization_id: str,
        appointment_id: str,
        provider: Optional[EHRProvider] = None
    ) -> bool:
        """Cancel an appointment in EHR system."""
        client = await EHRService.get_ehr_client(organization_id, provider)
        await client.authenticate()
        return await client.cancel_appointment(appointment_id)

