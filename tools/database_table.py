import httpx
import os
import uuid

from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

class Component(BaseModel):
    fieldName: str
    keyFlag: bool = False
    notNull: bool = False
    shortDescription: str
    dataElement: str
    dataType: str
    length: int
    decimals: int = 0
    refTable: str
    refField: str

class ComponentUpdate(BaseModel):
    fieldName: str
    keyFlag: bool = False
    notNull: bool = False
    shortDescription: str
    dataElement: str
    dataType: str
    length: int
    decimals: int = 0
    refTable: str
    refField: str    
    deletionFlag: bool = False

class DatabaseTableCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str
    components: List[Component]

class DatabaseTableUpdate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    components: List[ComponentUpdate]

load_dotenv()

url = os.getenv("BASE_URL") + "db_table_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_database_table(name: str) -> str:
    """Returns the technical information of a database table and its fields.

    Args:
        name: The name of the database table to look up.

    Returns:
        The technical information of the database table and its fields.
    """
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:
        
        try:
    
            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text
    
async def search_database_tables(package: str, name: str = "", description: str = "") -> str:
    """Returns the technical information of a database table and its fields.

    Args:
        package: The package to which the database table belongs (mandatory).
        name: The name (or part of the name) of the database table to look up (optional).
        description: A description for the database table (optional).

    Returns:
        A string with a list of database tables containing their names and descriptions.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"name": name, "package": package, "description": description, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def create_database_table(table: DatabaseTableCreate) -> str:
    """Creates a database table in the SAP ABAP system based on the provided technical information.

    The table name can have at most 16 characters.

    Args:
        table: A DatabaseTableCreate object containing the technical information of the database table to be created.

    Returns:
        A string indicating the success or failure of the database table creation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.post(url, json=table.model_dump())
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
        
async def update_database_table(table: DatabaseTableUpdate) -> str:
    """Updates a database table in the SAP ABAP system based on the provided technical information.

    If components is not empty, it must contain ALL existing fields, in their current order, together with
    your changes. The update is rejected if an existing field is missing. Before updating, read the table
    with read_database_table.

    To delete a field, send it with deletionFlag set to true. Its data will be lost, so only do this if the
    user explicitly asked to delete the field.

    To keep the fields unchanged (e.g. to change only the description), send an empty components list.

    Set keyFlag to true for every key field, otherwise the field is removed from the primary key.

    Set notNull to true for every field that is currently NOT NULL, otherwise the flag is removed from the field.
    
    Tables with includes (.INCLUDE / .APPEND) or nested structures cannot be updated with this tool.

    Foreign keys and search help assignments of the remaining fields are preserved, but cannot be changed
    with this tool.

    Args:
        table: A DatabaseTableUpdate object containing the technical information of the database table to be updated.
            components must contain the complete field list, or be empty to keep the existing fields.

    Returns:
        A string indicating the success or failure of the database table update.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.put(url, json=table.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def activate_database_table(name: str) -> str:
    """Activates an ABAP database table with inactive changes.

    create_database_table and update_database_table already activate the database table. Use this tool only if a database table
    is inactive, e.g. because a previous activation failed.

    If the activation fails, the reasons are returned.

    Args:
        name: The name of the database table to activate.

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
        ("read_database_table", read_database_table),
        ("search_database_tables", search_database_tables),
        ("create_database_table", create_database_table),
        ("update_database_table", update_database_table),
        ("activate_database_table", activate_database_table),
    ]
