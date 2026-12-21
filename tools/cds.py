import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

url = os.getenv("BASE_URL") + "cds_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

class CdsCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str
    source: str

class CdsUpdate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    source: str

async def create_cds_view(cds: CdsCreate) -> str:
    """Creates a new CDS view.

    Args:
        cds: A CdsCreate object containing the necessary information to create the CDS view.

    Returns:
        A message indicating the result of the operation.
    """
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
        try:
            response = await client.post(url, json=cds.model_dump())

            if response.is_error:
                return f"Error: {response.status_code} - {response.reason_phrase}"

            return response.text
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"

async def read_cds_view(name: str) -> str:
    """Returns the source code of a CDS view.

    Args:
        name: The name of the CDS view to look up.

    Returns:
        The source code of the CDS view.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})

            if response.is_error:
                return f"Error: {response.status_code} - {response.reason_phrase}"

            return response.text

        except httpx.RequestError as e:
            return f"Error: {e!r}"

async def search_cds_views(package: str, name: str = "", shortDescription: str = "") -> str:
    """Returns a list of CDS views matching the search criteria.

    Args:
        package: The package of the CDS views to look up (mandatory).
        name: The name (or part of the name) of the CDS view to look up (optional).
        shortDescription: The short description (or part of it) of the CDS view to look up (optional).

    Returns:
        A list of CDS views matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            # The /search is the action to be performed
            response = await client.get(url + "/search", params={"name": name, "package": package, "description": shortDescription, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"        

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def update_cds_view(cds: CdsUpdate) -> str:
    """Updates an existing CDS view.

    Args:
        cds: A CdsUpdate object containing the updated information for the CDS view.

    Returns:
        A message indicating the result of the operation.
    """
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
        try:
            response = await client.put(url, json=cds.model_dump())

            if response.is_error:
                return f"Error: {response.status_code} - {response.reason_phrase}"

            return response.text
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"

async def activate_cds_view(name: str) -> str:
    """Activates a CDS view with inactive changes.

    create_cds_view and update_cds_view already activate the CDS view. Use this tool only if a CDS view
    is inactive, e.g. because a previous activation failed.

    If the activation fails, the reasons are returned.

    Args:
        name: The name of the CDS view (DDL source) to activate.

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
        ("create_cds_view", create_cds_view),
        ("read_cds_view", read_cds_view),
        ("search_cds_views", search_cds_views),
        ("update_cds_view", update_cds_view),
        ("activate_cds_view", activate_cds_view),
    ]