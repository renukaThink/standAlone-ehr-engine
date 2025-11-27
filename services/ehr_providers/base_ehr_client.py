"""
Base EHR client interface for all provider implementations.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from schemas.ehr_schemas import PatientCreate, PatientResponse, AppointmentCreate, AppointmentResponse


class BaseEHRClient(ABC):
    """Abstract base class for EHR provider clients."""
    
    def __init__(self, credentials: Dict[str, Any], organization_id: str):
        """
        Initialize EHR client.
        
        Args:
            credentials: Provider-specific credentials
            organization_id: Organization identifier
        """
        self.credentials = credentials
        self.organization_id = organization_id
        self._validate_credentials()
    
    @abstractmethod
    def _validate_credentials(self) -> None:
        """Validate provider credentials."""
        pass
    
    @abstractmethod
    async def authenticate(self) -> Dict[str, Any]:
        """Authenticate with EHR provider and return token/session."""
        pass
    
    @abstractmethod
    async def get_patient(self, patient_id: str) -> PatientResponse:
        """Retrieve a patient by ID."""
        pass
    
    @abstractmethod
    async def create_patient(self, patient: PatientCreate) -> PatientResponse:
        """Create a new patient."""
        pass
    
    @abstractmethod
    async def update_patient(self, patient_id: str, patient_data: Dict[str, Any]) -> PatientResponse:
        """Update an existing patient."""
        pass
    
    @abstractmethod
    async def search_patients(self, query: Dict[str, Any], limit: int = 50, offset: int = 0) -> List[PatientResponse]:
        """Search for patients."""
        pass
    
    @abstractmethod
    async def create_appointment(self, appointment: AppointmentCreate) -> AppointmentResponse:
        """Create a new appointment."""
        pass
    
    @abstractmethod
    async def get_appointment(self, appointment_id: str) -> AppointmentResponse:
        """Retrieve an appointment by ID."""
        pass
    
    @abstractmethod
    async def update_appointment(self, appointment_id: str, appointment_data: Dict[str, Any]) -> AppointmentResponse:
        """Update an existing appointment."""
        pass
    
    @abstractmethod
    async def cancel_appointment(self, appointment_id: str) -> bool:
        """Cancel an appointment."""
        pass
    
    @abstractmethod
    async def get_appointments(self, patient_id: Optional[str] = None, start_date: Optional[str] = None, 
                              end_date: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[AppointmentResponse]:
        """Get appointments with optional filters."""
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Check EHR provider connectivity and health."""
        pass

