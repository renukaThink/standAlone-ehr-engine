"""
AthenaHealth EHR client implementation.
"""
import httpx
from typing import Dict, Any, List, Optional
from services.ehr_providers.base_ehr_client import BaseEHRClient
from schemas.ehr_schemas import PatientCreate, PatientResponse, AppointmentCreate, AppointmentResponse
from config.settings import settings
from datetime import datetime
import logging
import base64

logger = logging.getLogger(__name__)


class AthenaClient(BaseEHRClient):
    """AthenaHealth EHR API client."""
    
    def __init__(self, credentials: Dict[str, Any], organization_id: str):
        super().__init__(credentials, organization_id)
        self.base_url = credentials.get("api_base_url") or settings.ATHENA_API_BASE_URL or "https://api.athenahealth.com"
        self.api_key = credentials.get("api_key") or settings.ATHENA_API_KEY
        self.secret = credentials.get("secret") or settings.ATHENA_SECRET
        self.version = credentials.get("version") or settings.ATHENA_VERSION
        self.practice_id = credentials.get("practice_id", "")
        self._http_client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=settings.HTTP_TIMEOUT_SECONDS
        )
        self._access_token = None
    
    def _validate_credentials(self) -> None:
        """Validate AthenaHealth credentials."""
        if not self.api_key or not self.secret:
            raise ValueError("AthenaHealth api_key and secret are required")
        if not self.practice_id:
            raise ValueError("AthenaHealth practice_id is required")
    
    async def authenticate(self) -> Dict[str, Any]:
        """Authenticate with AthenaHealth OAuth2."""
        try:
            auth_string = f"{self.api_key}:{self.secret}"
            auth_bytes = auth_string.encode('ascii')
            auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
            
            response = await self._http_client.post(
                f"/oauth2/v1/token",
                headers={
                    "Authorization": f"Basic {auth_b64}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                data={"grant_type": "client_credentials", "scope": "system/READ"}
            )
            response.raise_for_status()
            token_data = response.json()
            self._access_token = token_data["access_token"]
            return token_data
        except Exception as e:
            logger.error(f"AthenaHealth authentication failed: {str(e)}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication."""
        if not self._access_token:
            raise ValueError("Access token not available. Call authenticate() first.")
        return {
            "Authorization": f"Bearer {self._access_token}",
            "Content-Type": "application/json"
        }
    
    async def get_patient(self, patient_id: str) -> PatientResponse:
        """Retrieve a patient by ID."""
        try:
            response = await self._http_client.get(
                f"/{self.version}/{self.practice_id}/patients/{patient_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to get AthenaHealth patient: {str(e)}")
            raise
    
    async def create_patient(self, patient: PatientCreate) -> PatientResponse:
        """Create a new patient."""
        try:
            payload = {
                "firstname": patient.first_name,
                "lastname": patient.last_name,
                "dob": patient.date_of_birth,
                "sex": patient.gender,
                "email": patient.email,
                "mobilephone": patient.phone,
            }
            if patient.address:
                payload.update({
                    "address1": patient.address.get("line1", ""),
                    "city": patient.address.get("city", ""),
                    "state": patient.address.get("state", ""),
                    "zip": patient.address.get("zip", "")
                })
            
            response = await self._http_client.post(
                f"/{self.version}/{self.practice_id}/patients",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_patient_to_response(data[0] if isinstance(data, list) else data)
        except Exception as e:
            logger.error(f"Failed to create AthenaHealth patient: {str(e)}")
            raise
    
    async def update_patient(self, patient_id: str, patient_data: Dict[str, Any]) -> PatientResponse:
        """Update an existing patient."""
        try:
            response = await self._http_client.put(
                f"/{self.version}/{self.practice_id}/patients/{patient_id}",
                headers=self._get_headers(),
                json=patient_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_patient_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update AthenaHealth patient: {str(e)}")
            raise
    
    async def search_patients(self, query: Dict[str, Any], limit: int = 50, offset: int = 0) -> List[PatientResponse]:
        """Search for patients."""
        try:
            params = {"limit": limit, "offset": offset}
            params.update(query)
            
            response = await self._http_client.get(
                f"/{self.version}/{self.practice_id}/patients",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            patients = data.get("patients", []) if isinstance(data, dict) else data
            return [self._map_athena_patient_to_response(item) for item in patients]
        except Exception as e:
            logger.error(f"Failed to search AthenaHealth patients: {str(e)}")
            raise
    
    async def create_appointment(self, appointment: AppointmentCreate) -> AppointmentResponse:
        """Create a new appointment."""
        try:
            payload = {
                "patientid": appointment.patient_id,
                "providerid": appointment.provider_id,
                "appointmentdate": appointment.appointment_date,
                "appointmenttime": appointment.appointment_time,
                "duration": appointment.duration_minutes,
                "appointmenttypeid": appointment.appointment_type,
                "reason": appointment.reason,
                "notes": appointment.notes
            }
            
            response = await self._http_client.post(
                f"/{self.version}/{self.practice_id}/appointments",
                headers=self._get_headers(),
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_appointment_to_response(data[0] if isinstance(data, list) else data)
        except Exception as e:
            logger.error(f"Failed to create AthenaHealth appointment: {str(e)}")
            raise
    
    async def get_appointment(self, appointment_id: str) -> AppointmentResponse:
        """Retrieve an appointment by ID."""
        try:
            response = await self._http_client.get(
                f"/{self.version}/{self.practice_id}/appointments/{appointment_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_appointment_to_response(data[0] if isinstance(data, list) else data)
        except Exception as e:
            logger.error(f"Failed to get AthenaHealth appointment: {str(e)}")
            raise
    
    async def update_appointment(self, appointment_id: str, appointment_data: Dict[str, Any]) -> AppointmentResponse:
        """Update an existing appointment."""
        try:
            response = await self._http_client.put(
                f"/{self.version}/{self.practice_id}/appointments/{appointment_id}",
                headers=self._get_headers(),
                json=appointment_data
            )
            response.raise_for_status()
            data = response.json()
            return self._map_athena_appointment_to_response(data)
        except Exception as e:
            logger.error(f"Failed to update AthenaHealth appointment: {str(e)}")
            raise
    
    async def cancel_appointment(self, appointment_id: str) -> bool:
        """Cancel an appointment."""
        try:
            response = await self._http_client.delete(
                f"/{self.version}/{self.practice_id}/appointments/{appointment_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Failed to cancel AthenaHealth appointment: {str(e)}")
            raise
    
    async def get_appointments(self, patient_id: Optional[str] = None, start_date: Optional[str] = None,
                              end_date: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[AppointmentResponse]:
        """Get appointments with optional filters."""
        try:
            params = {"limit": limit, "offset": offset}
            if patient_id:
                params["patientid"] = patient_id
            if start_date:
                params["startdate"] = start_date
            if end_date:
                params["enddate"] = end_date
            
            response = await self._http_client.get(
                f"/{self.version}/{self.practice_id}/appointments",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            data = response.json()
            appointments = data.get("appointments", []) if isinstance(data, dict) else data
            return [self._map_athena_appointment_to_response(item) for item in appointments]
        except Exception as e:
            logger.error(f"Failed to get AthenaHealth appointments: {str(e)}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check AthenaHealth connectivity."""
        try:
            await self.authenticate()
            return {"status": "healthy", "provider": "athena", "organization_id": self.organization_id}
        except Exception as e:
            return {"status": "unhealthy", "provider": "athena", "error": str(e)}
    
    def _map_athena_patient_to_response(self, data: Dict[str, Any]) -> PatientResponse:
        """Map AthenaHealth patient data to PatientResponse."""
        return PatientResponse(
            id=str(data.get("patientid", "")),
            first_name=data.get("firstname", ""),
            last_name=data.get("lastname", ""),
            date_of_birth=data.get("dob", ""),
            gender=data.get("sex"),
            email=data.get("email"),
            phone=data.get("mobilephone") or data.get("homephone"),
            address={
                "line1": data.get("address1", ""),
                "city": data.get("city", ""),
                "state": data.get("state", ""),
                "zip": data.get("zip", "")
            } if any(data.get(k) for k in ["address1", "city", "state", "zip"]) else None,
            mrn=data.get("mrn"),
            provider_patient_id=str(data.get("patientid", "")),
            provider="athena",
            organization_id=self.organization_id,
            created_at=datetime.fromisoformat(data.get("createddate", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("lastupdated", datetime.now().isoformat()))
        )
    
    def _map_athena_appointment_to_response(self, data: Dict[str, Any]) -> AppointmentResponse:
        """Map AthenaHealth appointment data to AppointmentResponse."""
        appointment_date = data.get("appointmentdate", "")
        appointment_time = data.get("appointmenttime", "")
        
        return AppointmentResponse(
            id=str(data.get("appointmentid", "")),
            patient_id=str(data.get("patientid", "")),
            provider_id=str(data.get("providerid", "")) if data.get("providerid") else None,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            duration_minutes=data.get("duration", 30),
            appointment_type=data.get("appointmenttype"),
            reason=data.get("reason"),
            notes=data.get("notes"),
            provider_appointment_id=str(data.get("appointmentid", "")),
            provider="athena",
            organization_id=self.organization_id,
            status=data.get("status", "scheduled"),
            created_at=datetime.fromisoformat(data.get("createddate", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("lastupdated", datetime.now().isoformat()))
        )
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self._http_client.aclose()

