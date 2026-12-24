import os

import httpx
from dotenv import load_dotenv

load_dotenv()


def _default_params() -> dict[str, str]:
    """Logon parameters sent with every request. Empty variables are left out."""
    params = {
        "sap-client": os.getenv("SAP_CLIENT", "").strip(),
        "sap-language": os.getenv("LOGON_LANGUAGE", "").strip(),
    }
    return {name: value for name, value in params.items() if value}


def sap_client(timeout: float = 60, **kwargs) -> httpx.AsyncClient:
    """HTTP client for the SAP system, with the credentials and logon parameters set."""
    return httpx.AsyncClient(
        auth=httpx.BasicAuth(
            username=os.getenv("SAP_USERNAME"),
            password=os.getenv("SAP_PASSWORD"),
        ),
        params=_default_params(),
        verify=False,
        timeout=timeout,
        **kwargs,
    )
