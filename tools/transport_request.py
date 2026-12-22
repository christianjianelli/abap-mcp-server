import httpx
import os
import uuid
from typing import Literal

from dotenv import load_dotenv

load_dotenv()

url = os.getenv("BASE_URL") + "transport_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def create_transport_request(category: Literal["W", "K", "T"], description: str) -> str:
    """Creates a transport request in the SAP system.

    Args:
        category: Transport category: W (Customizing), K (Workbench), or T (Transport of Copies).
        description: Description for the new transport request.

    Returns:
        The result of the creation operation, or an error message.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
        try:
            response = await client.post(
                url,
                json={"category": category, "description": description},
            )
        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_transport_request(transport_request: str) -> str:
    """Returns the description of a transport request.

    Args:
        transport_request: The transport request number to look up.

    Returns:
        A string describing the transport request (description, owner, creation date, etc.).
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"transport": transport_request, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def search_transport_requests(description: str, modifiable: bool = True, released: bool = False, workbench: bool = True, customizing: bool = True, transport_of_copies: bool = True) -> str:
    """Searches for transport requests based on the provided criteria.
    
    Args:
        description: A string to search for in the transport request descriptions.
        modifiable: Whether to include modifiable transport requests in the search results (default: True).
        released: Whether to include released transport requests in the search results (default: False).
        workbench: Whether to include workbench transport requests in the search results (default: True).
        customizing: Whether to include customizing transport requests in the search results (default: True).
        transport_of_copies: Whether to include transport of copies in the search results (default: True).
    
    Returns:
        A string containing the search results, which may include transport request numbers and their descriptions.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
    
        try:

            params = {
                "description": description, 
                "modifiable": "true" if modifiable else "false",
                "released": "true" if released else "false",
                "workbench": "true" if workbench else "false",
                "customizing": "true" if customizing else "false",
                "transport_of_copies": "true" if transport_of_copies else "false",
                "r": str(uuid.uuid4()),
                } 
    
            response = await client.get(url + "/search", params=params)
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def get_current_transport_request(object_type: str, object_name: str) -> str:
    """Returns the current transport request (in modifiable state) for a given object.

    Args:
        object_type: The type of the object (DOMA, DTEL, PROG, REPS, TABL, CLAS, INTF, FUGR, etc.).
        object_name: The name of the object.

    Returns:
        The transport request number associated with the object, or an error message if not found.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url + '/get_current_transport_request', params={"object_type": object_type, "object_name": object_name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text


async def release_transport_request(transport_request: str) -> str:
    """Releases a transport request.

    Args:
        transport_request: The transport request number to release.

    Returns:
        The result of the release operation, either success or failure with an error message.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url + "/release", params={"transport": transport_request, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"    
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def change_transport_request_description(transport_request: str, new_description: str) -> str:
    """Changes the description of a transport request.

    Args:
        transport_request: The transport request number to modify.
        new_description: The new description for the transport request.

    Returns:
        The result of the modification operation, either success or failure with an error message.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url + "/change_description", params={"transport": transport_request, "description": new_description, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"       
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def add_objects_to_transport_of_copies(transport_of_copies: str, source: str) -> str:
    """Adds the objects of a transport request or task to a transport of copies, then sorts and compresses it.

    If the source is a transport request, the objects assigned directly to it and the objects of all its
    tasks are added. If it is a task, only the objects of that task are added. Table keys of table entries
    (e.g. customizing) are copied along. The transport of copies is NOT released by this tool.

    Typical workflow: create_transport_request (category T), then this tool once per source transport
    request or task, then release_transport_request for the transport of copies when the user asks.

    Args:
        transport_of_copies: The target transport of copies. It must be modifiable and belong to the
            current user.
        source: The source workbench, customizing or transport of copies request, or a task. Any status
            and any owner.

    Returns:
        The number of object and table key entries added, or an error message.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url + "/add_objects", params={"transport": transport_of_copies, "source": source, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("create_transport_request", create_transport_request),
        ("read_transport_request", read_transport_request),
        ("search_transport_requests", search_transport_requests),
        ("get_current_transport_request", get_current_transport_request),
        ("release_transport_request", release_transport_request),
        ("change_transport_request_description", change_transport_request_description),
        ("add_objects_to_transport_of_copies", add_objects_to_transport_of_copies),
    ]
