"""
NextTech EHR client implementation.
"""
import httpx
from typing import Dict, Any, List, Optional
from services.ehr_providers.base_ehr_client import BaseEHRClient
from schemas.ehr_schemas import PatientCreate, PatientResponse, AppointmentCreate, AppointmentResponse
from config.settings import settings
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class NextTechClient(BaseEHRClient):
    """NextTech EHR API client."""
    
    def __init__(self, credentials: Dict[str, Any], organization_id: str):
        super().__init__(credentials, organization_id)
        self.base_url = credentials.get("api_base_url") or settings.NEXTTECH_API_BASE_URL or "https://api.nexttech.com"
        self.api_key = credentials.get("api_key") or settings.NEXTTECH_API_KEY
        self.secret = credentials.get("secret") or settings.NEXTTECH_SECRET
        self._http_client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=settings.HTTP_TIMEOUT_SECONDS
        )
        self._access_token = None
    
    def _validate_credentials(self) -> None:
        """Validate NextTech credentials."""
        if not self.api_key or not self.secret:
            raise ValueError("NextTech api_key and secret are required")
    
    async def authenticate(self) -> Dict[str, Any]:
        """Authenticate with NextTech API."""
        try:
            response = await self._http_client.post(
                "/auth/token",
                json={
                    "api_key": self.api_key,
                    "secret": self.secret
                }
            )
            response.raise_for_status()
            token_data = response.json()
            self._access_token = token_data.get("access_token") or token_data.get("token")
            return token_data
        except Exception as e:
            logger.error(f"NextTech authentication failed: {str(e)}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication."""
        if not self._access_token:
            raise ValueError("Access token not available. Call authenticate() first.")
        return {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json",
            "X-API-Key": self.api_key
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
            return self._map_nexttech_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to get NextTech patient: {str(e)}")
            raise
    
    async def create_patient(self, patient: PatientCreate) -> PatientResponse:
        """Create a new patient."""
        try:
            payload = {
                "firstName": patient.first_name,
                "lastName": patient.last_name,
                "dateOfBirth": patient.date_of_birth,
                "gender": patient.gender,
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
            return self._map_nexttech_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to create NextTech patient: {str(e)}")
            raise
    
    async def update_patient(self, patient_id: str, patient_data: Dict[str, Any]) -> PatientResponse:
        """Update an existing patient."""
        try:
            response = await self._http_client.put(
                f"/patients/{patient_id}",
                headers=self._get_headers(),
                json=patient_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_nexttech_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update NextTech patient: {str(e)}")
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
            patients = data.get("data", []) if isinstance(data, dict) else data
            return [self._map_nexttech_patient_to_response(item) for item in patients]
        except Exception as e:
            logger.error(f"Failed to search NextTech patients: {str(e)}")
            raise
    
    async def create_appointment(self, appointment: AppointmentCreate) -> AppointmentResponse:
        """Create a new appointment."""
        try:
            payload = {
                "patientId": appointment.patient_id,
                "providerId": appointment.provider_id,
                "appointmentDate": appointment.appointment_date,
                "appointmentTime": appointment.appointment_time,
                "duration": appointment.duration_minutes,
                "appointmentType": appointment.appointment_type,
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
            return self._map_nexttech_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to create NextTech appointment: {str(e)}")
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
            return self._map_nexttech_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to get NextTech appointment: {str(e)}")
            raise
    
    async def update_appointment(self, appointment_id: str, appointment_data: Dict[str, Any]) -> AppointmentResponse:
        """Update an existing appointment."""
        try:
            response = await self._http_client.put(
                f"/appointments/{appointment_id}",
                headers=self._get_headers(),
                json=appointment_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_nexttech_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update NextTech appointment: {str(e)}")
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
            logger.error(f"Failed to cancel NextTech appointment: {str(e)}")
            raise
    
    async def get_appointments(self, patient_id: Optional[str] = None, start_date: Optional[str] = None,
                              end_date: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[AppointmentResponse]:
        """Get appointments with optional filters."""
        try:
            params = {"limit": limit, "offset": offset}
            if patient_id:
                params["patientId"] = patient_id
            if start_date:
                params["startDate"] = start_date
            if end_date:
                params["endDate"] = end_date
            
            response = await self._http_client.get(
                "/appointments",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            appointments = data.get("data", []) if isinstance(data, dict) else data
            return [self._map_nexttech_appointment_to_response(item) for item in appointments]
        except Exception as e:
            logger.error(f"Failed to get NextTech appointments: {str(e)}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check NextTech connectivity."""
        try:
            await self.authenticate()
            return {"status": "healthy", "provider": "nexttech", "organization_id": self.organization_id}
        except Exception as e:
            return {"status": "unhealthy", "provider": "nexttech", "error": str(e)}
    
    def _map_nexttech_patient_to_response(self, data: Dict[str, Any]) -> PatientResponse:
        """Map NextTech patient data to PatientResponse."""
        return PatientResponse(
            id=str(data.get("id", "")),
            first_name=data.get("firstName", ""),
            last_name=data.get("lastName", ""),
            date_of_birth=data.get("dateOfBirth", ""),
            gender=data.get("gender"),
            email=data.get("email"),
            phone=data.get("phone"),
            address=data.get("address"),
            mrn=data.get("mrn"),
            provider_patient_id=str(data.get("id", "")),
            provider="nexttech",
            organization_id=self.organization_id,
            created_at=datetime.fromisoformat(data.get("createdAt", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("updatedAt", datetime.now().isoformat()))
        )
    
    def _map_nexttech_appointment_to_response(self, data: Dict[str, Any]) -> AppointmentResponse:
        """Map NextTech appointment data to AppointmentResponse."""
        appointment_date = data.get("appointmentDate", "")
        appointment_time = data.get("appointmentTime", "")
        
        return AppointmentResponse(
            id=str(data.get("id", "")),
            patient_id=str(data.get("patientId", "")),
            provider_id=str(data.get("providerId", "")) if data.get("providerId") else None,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            duration_minutes=data.get("duration", 30),
            appointment_type=data.get("appointmentType"),
            reason=data.get("reason"),
            notes=data.get("notes"),
            provider_appointment_id=str(data.get("id", "")),
            provider="nexttech",
            organization_id=self.organization_id,
            status=data.get("status", "scheduled"),
            created_at=datetime.fromisoformat(data.get("createdAt", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("updatedAt", datetime.now().isoformat()))
        )
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._http_client.aclose()

