"""
Pydantic schemas for EHR operations.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class EHRProvider(str, Enum):
    """Supported EHR providers."""
    ELATION = "elation"
    ATHENA = "athena"
    NEXTTECH = "nexttech"


class PatientBase(BaseModel):
    """Base patient schema."""
    first_name: str
    last_name: str
    date_of_birth: str
    gender: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict[str, Any]] = None


class PatientCreate(PatientBase):
    """Schema for creating a patient."""
    pass


class PatientResponse(PatientBase):
    """Schema for patient response."""
    id: str
    mrn: Optional[str] = None
    provider_patient_id: Optional[str] = None
    provider: str
    organization_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AppointmentBase(BaseModel):
    """Base appointment schema."""
    patient_id: str
    provider_id: Optional[str] = None
    appointment_date: str
    appointment_time: str
    duration_minutes: int = 30
    appointment_type: Optional[str] = None
    reason: Optional[str] = None
    notes: Optional[str] = None


class AppointmentCreate(AppointmentBase):
    """Schema for creating an appointment."""
    pass


class AppointmentResponse(AppointmentBase):
    """Schema for appointment response."""
    id: str
    provider_appointment_id: Optional[str] = None
    provider: str
    organization_id: str
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EHRConnectionCreate(BaseModel):
    """Schema for creating EHR connection."""
    provider: EHRProvider
    organization_id: str
    credentials: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None


class EHRConnectionResponse(BaseModel):
    """Schema for EHR connection response."""
    id: str
    provider: str
    organization_id: str
    is_active: bool
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EHRQueryParams(BaseModel):
    """Common query parameters for EHR operations."""
    provider: Optional[EHRProvider] = None
    organization_id: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=1000)
    offset: int = Field(default=0, ge=0)


class ErrorResponse(BaseModel):
    """Error response schema."""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None

