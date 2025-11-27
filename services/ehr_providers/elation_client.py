"""
ElationHealth EHR client implementation.
"""
import httpx
from typing import Dict, Any, List, Optional
from services.ehr_providers.base_ehr_client import BaseEHRClient
from schemas.ehr_schemas import PatientCreate, PatientResponse, AppointmentCreate, AppointmentResponse
from config.settings import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ElationClient(BaseEHRClient):
    """ElationHealth EHR API client."""
    
    def __init__(self, credentials: Dict[str, Any], organization_id: str):
        super().__init__(credentials, organization_id)
        self.base_url = credentials.get("api_base_url") or settings.ELATION_API_BASE_URL or "https://api.elationhealth.com"
        self.client_id = credentials.get("client_id") or settings.ELATION_CLIENT_ID
        self.client_secret = credentials.get("client_secret") or settings.ELATION_CLIENT_SECRET
        self.access_token = credentials.get("access_token") or settings.ELATION_ACCESS_TOKEN
        self._http_client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=settings.HTTP_TIMEOUT_SECONDS
        )
    
    def _validate_credentials(self) -> None:
        """Validate ElationHealth credentials."""
        if not self.client_id or not self.client_secret:
            raise ValueError("ElationHealth client_id and client_secret are required")
    
    async def authenticate(self) -> Dict[str, Any]:
        """Authenticate with ElationHealth OAuth2."""
        try:
            response = await self._http_client.post(
                "/oauth2/token",
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "scope": "read write"
                }
            )
            response.raise_for_status()
            token_data = response.json()
            self.access_token = token_data["access_token"]
            return token_data
        except Exception as e:
            logger.error(f"ElationHealth authentication failed: {str(e)}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication."""
        if not self.access_token:
            raise ValueError("Access token not available. Call authenticate() first.")
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    async def get_patient(self, patient_id: str) -> PatientResponse:
        """Retrieve a patient by ID."""
        try:
            response = await self._http_client.get(
                f"/patients/{patient_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to get ElationHealth patient: {str(e)}")
            raise
    
    async def create_patient(self, patient: PatientCreate) -> PatientResponse:
        """Create a new patient."""
        try:
            payload = {
                "first_name": patient.first_name,
                "last_name": patient.last_name,
                "dob": patient.date_of_birth,
                "sex": patient.gender,
                "email": patient.email,
                "phone": patient.phone,
            }
            if patient.address:
                payload["address"] = patient.address
            
            response = await self._http_client.post(
                "/patients",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to create ElationHealth patient: {str(e)}")
            raise
    
    async def update_patient(self, patient_id: str, patient_data: Dict[str, Any]) -> PatientResponse:
        """Update an existing patient."""
        try:
            response = await self._http_client.patch(
                f"/patients/{patient_id}",
                headers=self._get_headers(),
                json=patient_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update ElationHealth patient: {str(e)}")
            raise
    
    async def search_patients(self, query: Dict[str, Any], limit: int = 50, offset: int = 0) -> List[PatientResponse]:
        """Search for patients."""
        try:
            params = {"limit": limit, "offset": offset}
            params.update(query)
            
            response = await self._http_client.get(
                "/patients",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            return [self._map_elation_patient_to_response(item) for item in data.get("results", [])]
        except Exception as e:
            logger.error(f"Failed to search ElationHealth patients: {str(e)}")
            raise
    
    async def create_appointment(self, appointment: AppointmentCreate) -> AppointmentResponse:
        """Create a new appointment."""
        try:
            payload = {
                "patient": appointment.patient_id,
                "provider": appointment.provider_id,
                "start_date": f"{appointment.appointment_date}T{appointment.appointment_time}",
                "duration": appointment.duration_minutes,
                "appointment_type": appointment.appointment_type,
                "reason": appointment.reason,
                "notes": appointment.notes
            }
            
            response = await self._http_client.post(
                "/appointments",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to create ElationHealth appointment: {str(e)}")
            raise
    
    async def get_appointment(self, appointment_id: str) -> AppointmentResponse:
        """Retrieve an appointment by ID."""
        try:
            response = await self._http_client.get(
                f"/appointments/{appointment_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to get ElationHealth appointment: {str(e)}")
            raise
    
    async def update_appointment(self, appointment_id: str, appointment_data: Dict[str, Any]) -> AppointmentResponse:
        """Update an existing appointment."""
        try:
            response = await self._http_client.patch(
                f"/appointments/{appointment_id}",
                headers=self._get_headers(),
                json=appointment_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_elation_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update ElationHealth appointment: {str(e)}")
            raise
    
    async def cancel_appointment(self, appointment_id: str) -> bool:
        """Cancel an appointment."""
        try:
            response = await self._http_client.delete(
                f"/appointments/{appointment_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Failed to cancel ElationHealth appointment: {str(e)}")
            raise
    
    async def get_appointments(self, patient_id: Optional[str] = None, start_date: Optional[str] = None,
                              end_date: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[AppointmentResponse]:
        """Get appointments with optional filters."""
        try:
            params = {"limit": limit, "offset": offset}
            if patient_id:
                params["patient"] = patient_id
            if start_date:
                params["start_date"] = start_date
            if end_date:
                params["end_date"] = end_date
            
            response = await self._http_client.get(
                "/appointments",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            return [self._map_elation_appointment_to_response(item) for item in data.get("results", [])]
        except Exception as e:
            logger.error(f"Failed to get ElationHealth appointments: {str(e)}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check ElationHealth connectivity."""
        try:
            await self.authenticate()
            return {"status": "healthy", "provider": "elation", "organization_id": self.organization_id}
        except Exception as e:
            return {"status": "unhealthy", "provider": "elation", "error": str(e)}
    
    def _map_elation_patient_to_response(self, data: Dict[str, Any]) -> PatientResponse:
        """Map ElationHealth patient data to PatientResponse."""
        return PatientResponse(
            id=str(data.get("id", "")),
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            date_of_birth=data.get("dob", ""),
            gender=data.get("sex"),
            email=data.get("email"),
            phone=data.get("phone"),
            address=data.get("address"),
            mrn=data.get("mrn"),
            provider_patient_id=str(data.get("id", "")),
            provider="elation",
            organization_id=self.organization_id,
            created_at=datetime.fromisoformat(data.get("created_date", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("modified_date", datetime.now().isoformat()))
        )
    
    def _map_elation_appointment_to_response(self, data: Dict[str, Any]) -> AppointmentResponse:
        """Map ElationHealth appointment data to AppointmentResponse."""
        start_datetime = data.get("start_date", "")
        appointment_date = start_datetime.split("T")[0] if "T" in start_datetime else start_datetime
        appointment_time = start_datetime.split("T")[1] if "T" in start_datetime else ""
        
        return AppointmentResponse(
            id=str(data.get("id", "")),
            patient_id=str(data.get("patient", "")),
            provider_id=str(data.get("provider", "")) if data.get("provider") else None,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            duration_minutes=data.get("duration", 30),
            appointment_type=data.get("appointment_type"),
            reason=data.get("reason"),
            notes=data.get("notes"),
            provider_appointment_id=str(data.get("id", "")),
            provider="elation",
            organization_id=self.organization_id,
            status=data.get("status", "scheduled"),
            created_at=datetime.fromisoformat(data.get("created_date", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("modified_date", datetime.now().isoformat()))
        )
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._http_client.aclose()

