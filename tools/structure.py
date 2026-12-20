import httpx
import os
import uuid

from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

class Component(BaseModel):
    fieldName: str
    description: str
    shortDescription: str
    dataElement: str
    dataType: str
    length: int
    decimals: int = 0
    refTable: str
    refField: str

class ComponentUpdate(BaseModel):
    fieldName: str
    shortDescription: str
    dataElement: str
    dataType: str
    length: int
    decimals: int = 0
    refTable: str
    refField: str
    deletionFlag: bool = False

class StructureCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str
    components: List[Component]

class StructureUpdate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    components: List[ComponentUpdate]

load_dotenv()

url = os.getenv("BASE_URL") + "structure_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_structure(name: str) -> str:
    """Returns the technical information of a structure and its fields.

    Args:
        name: The name of the structure to look up.

    Returns:
        A string describing the structure (description, fields, etc.).
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def search_structures(package: str, name: str = "", description: str = "") -> str:
    """Returns the technical information of a structure and its fields.

    Args:
        package: The package to which the structure belongs (mandatory).
        name: The name (or part of the name) of the structure to look up (optional).
        description: A description for the structure (optional).

    Returns:
        A string with a list of structures containing their names and descriptions.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "package": package, "description": description, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_structure(structure: StructureCreate) -> str:

    """Creates a new structure in the SAP system based on the provided information.
    
    Args:
        structure: A StructureCreate object containing the necessary information to create the structure.

    Returns:
        A string indicating the result of the creation operation.
    """
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.post(url, json=structure.model_dump())
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def update_structure(structure: StructureUpdate) -> str:

    """Updates an existing structure in the SAP system based on the provided information.

    If components is not empty, it must contain ALL existing fields, in their current order, together with
    your changes. The update is rejected if an existing field is missing. Before updating, read the structure
    with read_structure.

    To delete a field, send it with deletionFlag set to true. Only do this if the user explicitly asked to
    delete the field.

    To keep the fields unchanged (e.g. to change only the description), send an empty components list.

    refTable is the reference table of a currency/quantity field; if empty while refField is set, the
    structure itself is used as reference table.

    Structures with includes (.INCLUDE / .APPEND) or nested structures cannot be updated with this tool.
    Foreign keys and search help assignments of the remaining fields are preserved, but cannot be changed
    with this tool.

    Args:
        structure: A StructureUpdate object containing the necessary information to update the structure.
            components must contain the complete field list, or be empty to keep the existing fields.

    Returns:
        A string indicating the result of the update operation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url, json=structure.model_dump())
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"        
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def activate_structure(name: str) -> str:
    """Activates an ABAP structure with inactive changes.

    create_structure and update_structure already activate the structure. Use this tool only if a structure
    is inactive, e.g. because a previous activation failed.

    If the activation fails, the reasons are returned.

    Args:
        name: The name of the structure to activate.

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
        ("read_structure", read_structure),
        ("search_structures", search_structures),
        ("create_structure", create_structure),
        ("update_structure", update_structure),
        ("activate_structure", activate_structure),
    ]
