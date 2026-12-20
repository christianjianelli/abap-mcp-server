import httpx
import os
import uuid

from pydantic import BaseModel, Field
from typing import List
from dotenv import load_dotenv

class FixedValue(BaseModel):
    value: str = Field(max_length=10, description="Single value, or lower limit of a value range")
    description: str = Field(max_length=60)
    upperLimit: str = Field(default="", max_length=10, description="Upper limit, only for value ranges")

class FixedValueTranslation(BaseModel):
    value: str = Field(max_length=10, description="Existing fixed value (lower limit for value ranges)")
    description: str = Field(max_length=60, description="Translated description")

class DomainCreate(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str = Field(max_length=60)
    dataType: str
    length: int = Field(default=0, ge=0)
    decimals: int = Field(default=0, ge=0)
    caseSensitive: bool = False
    transportRequest: str
    package: str
    fixedValues: List[FixedValue] | None = None

class DomainUpdate(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str | None = Field(default=None, max_length=60)
    dataType: str | None = None
    length: int | None = Field(default=None, ge=0)
    decimals: int | None = Field(default=None, ge=0)
    caseSensitive: bool | None = None
    transportRequest: str
    fixedValues: List[FixedValue] | None = None

class DomainTranslate(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str | None = Field(default=None, max_length=60)
    language: str
    transportRequest: str
    fixedValues: List[FixedValueTranslation] | None = None

load_dotenv()

url = os.getenv("BASE_URL") + "domain_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_domain(name: str) -> str:
    """Returns the ABAP domain technical information.

    Inactive changes are included. A warning shows that the domain is not active.

    Args:
        name: The domain name to look up.

    Returns:
        A string describing the domain (description, type, length, decimals, value table, fixed values, etc.).
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def search_domains(package: str, name: str = "", description: str = "") -> str:
    """Search for domains within a package optionally filtered by name.

    Args:
        package: Package name to limit the search.
        name: Optional domain name filter.
        description: Optional domain description filter.

    Returns:
        A string summarizing the matching domains.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_domain(domain: DomainCreate) -> str:
    """Creates and activates a new ABAP domain based on the provided definition.

    The length is not required for types with a fixed length, e.g. DATS, TIMS or INT4.

    If the activation fails, the domain is saved as inactive and the reasons are returned. Correct it with
    update_domain.

    Args:
        domain: A DomainCreate object containing all necessary information to create the domain.

    Returns:
        A string indicating success or failure of the domain creation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.post(url, json=domain.model_dump())
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"       
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def update_domain(domain: DomainUpdate) -> str:
    """Updates and activates an existing ABAP domain.

    Only send the fields to be changed. Fields that are not sent are kept unchanged.

    If fixedValues is sent, it replaces ALL existing fixed values, so it must contain the complete list,
    including the upper limits of value ranges. Before changing fixed values, read the domain with read_domain.
    An empty list removes all fixed values. Only do this if the user explicitly asked for it.

    If the activation fails, the changes are saved as inactive and the reasons are returned.

    Generated domains, SAP domains and domains with fixed value appends cannot be updated with this tool. If the
    update is refused, inform the user about the reason.

    Args:
        domain: A DomainUpdate object containing all necessary information to update the domain.

    Returns:
        A string indicating success or failure of the domain update.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url, json=domain.model_dump(exclude_none=True))

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def translate_domain(domain: DomainTranslate) -> str:
    """Translates the short description and fixed value descriptions of an existing ABAP domain into another language.

    Only the texts that are sent are translated. The domain must be active.

    Args:
        domain: A DomainTranslate object containing all necessary information for the translation. The language
            is the two-letter ISO code, e.g. PT.

    Returns:
        A string indicating success or failure of the domain translation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url + "/set_translation?r=" + str(uuid.uuid4()), json=domain.model_dump(exclude_none=True))
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def get_domain_translation(name: str, language: str) -> str:
    """Retrieves the translation of a domain's short description and fixed value descriptions into a specific language.

    Args:
        name: The domain name.
        language: The two-letter ISO code of the language, e.g. PT.

    Returns:
        A string containing the translated information.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url + "/get_translation", params={"name": name, "language": language, "r": str(uuid.uuid4())})
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def activate_domain(name: str) -> str:
    """Activates an ABAP domain with inactive changes.

    create_domain and update_domain already activate the domain. Use this tool only if a domain is inactive.

    If the activation fails, the reasons are returned.

    Args:
        name: The name of the domain to activate.

    Returns:
        A message indicating whether the activation was successful or not.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url + "/activate", params={"name": name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("read_domain", read_domain),
        ("search_domains", search_domains),
        ("create_domain", create_domain),
        ("update_domain", update_domain),
        ("activate_domain", activate_domain),
        ("translate_domain", translate_domain),
        ("get_domain_translation", get_domain_translation),
    ]
    
    