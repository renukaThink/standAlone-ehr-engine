"""
Factory for creating EHR client instances.
"""
from typing import Dict, Any
from services.ehr_providers.base_ehr_client import BaseEHRClient
from services.ehr_providers.elation_client import ElationClient
from services.ehr_providers.athena_client import AthenaClient
from services.ehr_providers.nexttech_client import NextTechClient
from schemas.ehr_schemas import EHRProvider
import logging

logger = logging.getLogger(__name__)


class EHRClientFactory:
    """Factory for creating EHR client instances."""
    
    _providers = {
        EHRProvider.ELATION: ElationClient,
        EHRProvider.ATHENA: AthenaClient,
        EHRProvider.NEXTTECH: NextTechClient,
    }
    
    @classmethod
    def create_client(
        cls,
        provider: EHRProvider,
        credentials: Dict[str, Any],
        organization_id: str
    ) -> BaseEHRClient:
        """
        Create an EHR client instance for the specified provider.
        
        Args:
            provider: EHR provider type
            credentials: Provider-specific credentials
            organization_id: Organization identifier
            
        Returns:
            EHR client instance
            
        Raises:
            ValueError: If provider is not supported
        """
        client_class = cls._providers.get(provider)
        if not client_class:
            raise ValueError(f"Unsupported EHR provider: {provider}")
        
        return client_class(credentials, organization_id)
    
    @classmethod
    def get_supported_providers(cls) -> list:
        """Get list of supported EHR providers."""
        return list(cls._providers.keys())

