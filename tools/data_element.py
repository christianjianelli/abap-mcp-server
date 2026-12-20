import uuid
import httpx
import os

from pydantic import BaseModel, Field
from dotenv import load_dotenv

class DataElementCreate(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str = Field(max_length=60)
    domainName: str | None = Field(default=None, max_length=30, description="Domain that defines the type")
    dataType: str | None = Field(default=None, description="Built-in type, only if there is no domain")
    length: int = Field(default=0, ge=0, description="Only for built-in types")
    decimals: int = Field(default=0, ge=0, description="Only for built-in types")
    labelShort: str = Field(max_length=10)
    labelMedium: str = Field(max_length=20)
    labelLong: str = Field(max_length=40)
    labelHeading: str = Field(max_length=55)
    transportRequest: str
    package: str

class DataElementUpdate(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str | None = Field(default=None, max_length=60)
    domainName: str | None = Field(default=None, max_length=30, description="Domain that defines the type")
    dataType: str | None = Field(default=None, description="Built-in type, replaces the domain")
    length: int | None = Field(default=None, ge=0, description="Only for built-in types")
    decimals: int | None = Field(default=None, ge=0, description="Only for built-in types")
    labelShort: str | None = Field(default=None, max_length=10)
    labelMedium: str | None = Field(default=None, max_length=20)
    labelLong: str | None = Field(default=None, max_length=40)
    labelHeading: str | None = Field(default=None, max_length=55)
    transportRequest: str

class DataElementTranslation(BaseModel):
    name: str = Field(max_length=30)
    shortDescription: str | None = Field(default=None, max_length=60)
    labelShort: str | None = Field(default=None, max_length=10)
    labelMedium: str | None = Field(default=None, max_length=20)
    labelLong: str | None = Field(default=None, max_length=40)
    labelHeading: str | None = Field(default=None, max_length=55)
    language: str
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "data_element_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_data_element(name: str) -> str:
    """Returns the ABAP data element technical information.

    Inactive changes are included. A warning shows that the data element is not active.

    Args:
        name: The data element name to look up.

    Returns:
        A string describing the data element (description, labels, domain, type, length, decimals, search help, etc.).
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def search_data_elements(package: str, name: str = "", description: str = "") -> str:
    """Search for data elements within a package optionally filtered by name.

    Args:
        package: Package name to limit the search.
        name: Optional data element name filter.
        description: Optional data element description filter.
    Returns:
        A string summarizing the matching data elements.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
                
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text
        
async def create_data_element(data_element: DataElementCreate) -> str:
    """Creates and activates a new ABAP data element based on the provided information.

    The type is defined either by a domain (domainName) or by a built-in type (dataType, length and decimals).
    If a domain is sent, dataType, length and decimals are ignored.

    The length is not required for built-in types with a fixed length, e.g. DATS, TIMS or INT4.

    If the activation fails, the data element is saved as inactive and the reasons are returned. Correct it with
    update_data_element.

    Args:
        data_element: A DataElementCreate object containing the details of the data element to create.

    Returns:
        A string indicating success or failure of the creation operation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.post(url, json=data_element.model_dump(exclude_none=True))
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"       
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def update_data_element(data_element: DataElementUpdate) -> str:
    """Updates and activates an existing ABAP data element.

    Only send the fields to be changed. Fields that are not sent are kept unchanged.

    To change the type, send either domainName or dataType (with length and decimals, if required). A built-in
    type replaces the domain of the data element. If a domain is sent, dataType, length and decimals are ignored.

    The labels are changed in the original language of the data element. Existing translations are kept. Use
    translate_data_element to change them.

    If the activation fails, the changes are saved as inactive and the reasons are returned.

    Generated data elements and SAP data elements cannot be updated with this tool, and the type of data elements
    with a reference type cannot be changed. If the update is refused, inform the user about the reason.

    Args:
        data_element: A DataElementUpdate object containing the updated details of the data element.

    Returns:
        A string indicating success or failure of the update operation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url, json=data_element.model_dump(exclude_none=True))
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def translate_data_element(translation: DataElementTranslation) -> str:
    """Translates the short description and the labels of an existing ABAP data element into another language.

    Only the texts that are sent are translated. Existing translations of the other texts are kept. The data
    element must be active.

    The labels must not exceed the maximum lengths defined in the data element. If they do, the translation is
    refused and the maximum lengths are returned.

    Args:
        translation: A DataElementTranslation object containing the translation details. The language is the
            two-letter ISO code, e.g. PT.

    Returns:
        A string indicating success or failure of the translation operation.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url + "/set_translation", json=translation.model_dump(exclude_none=True))
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def get_data_element_translation(name: str, language: str) -> str:
    """Retrieves the translation of an ABAP data element for a specific language.

    Args:
        name: The name of the data element to retrieve the translation for.
        language: The two-letter ISO code of the language, e.g. PT.

    Returns:
        A string containing the translated short description and labels of the data element.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
        try:
    
            response = await client.get(url + "/get_translation", params={"name": name, "language": language, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def activate_data_element(name: str) -> str:
    """Activates an ABAP data element with inactive changes.

    create_data_element and update_data_element already activate the data element. Use this tool only if a data
    element is inactive.

    If the activation fails, the reasons are returned.

    Args:
        name: The name of the data element to activate.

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
        ("read_data_element", read_data_element),
        ("search_data_elements", search_data_elements),
        ("create_data_element", create_data_element),
        ("update_data_element", update_data_element),
        ("activate_data_element", activate_data_element),
        ("translate_data_element", translate_data_element),
        ("get_data_element_translation", get_data_element_translation),
    ]
