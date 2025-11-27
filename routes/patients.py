"""
Routes for patient operations.
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
from schemas.ehr_schemas import (
    PatientCreate, PatientResponse, EHRProvider, ErrorResponse
)
from services.common.ehr_service import EHRService
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/patients", tags=["patients"])


@router.post("", response_model=PatientResponse, status_code=201)
async def create_patient(
    patient: PatientCreate,
    organization_id: str = Query(..., description="Organization identifier"),
    provider: Optional[EHRProvider] = Query(None, description="EHR provider (optional)")
):
    """Create a new patient in the EHR system."""
    try:
        result = await EHRService.create_patient(organization_id, patient, provider)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to create patient: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create patient: {str(e)}")


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    organization_id: str = Query(..., description="Organization identifier"),
    provider: Optional[EHRProvider] = Query(None, description="EHR provider (optional)")
):
    """Get a patient by ID from the EHR system."""
    try:
        result = await EHRService.get_patient(organization_id, patient_id, provider)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get patient: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get patient: {str(e)}")


@router.get("", response_model=List[PatientResponse])
async def search_patients(
    organization_id: str = Query(..., description="Organization identifier"),
    provider: Optional[EHRProvider] = Query(None, description="EHR provider (optional)"),
    first_name: Optional[str] = Query(None, description="First name filter"),
    last_name: Optional[str] = Query(None, description="Last name filter"),
    mrn: Optional[str] = Query(None, description="MRN filter"),
    limit: int = Query(50, ge=1, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """Search for patients in the EHR system."""
    try:
        query: Dict[str, Any] = {}
        if first_name:
            query["first_name"] = first_name
        if last_name:
            query["last_name"] = last_name
        if mrn:
            query["mrn"] = mrn
        
        results = await EHRService.search_patients(
            organization_id, query, limit, offset, provider
        )
        return results
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to search patients: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to search patients: {str(e)}")

