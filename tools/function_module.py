import httpx
import os
import uuid
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

class FunctionModuleCreate(BaseModel):
    name: str
    shortDescription: str
    functionGroup: str
    transportRequest: str

class FunctionModuleUpdate(BaseModel):
    name: str
    shortDescription: Optional[str] = ""
    transportRequest: str
    sourceCode: str

load_dotenv()

url = os.getenv("BASE_URL") + "func_module_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)


async def read_function_module(name: str) -> str:
    """Returns the source code of an ABAP function module.

    The source code is returned in an abap code block, after the name, the description, the function group and
    the type of the function module. Inactive changes are included.

    Args:
        name: The name of the ABAP function module to look up.

    Returns:
        The source code of the ABAP function module.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def search_function_modules(package: str, name: str = "", description: str = "") -> str:
    """Returns a list of ABAP function modules matching the search criteria.

    Args:
        package: The package containing the ABAP function module.
        name: The name of the ABAP function module to look up.
        description: A description of the ABAP function module.

    Returns:
        A list of ABAP function modules matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_function_module(functionModuleCreate: FunctionModuleCreate) -> str:
    """Creates a new ABAP function module.

    Args:
        functionModuleCreate: An instance of FunctionModuleCreate containing the function module details.

    Returns:
        A message indicating whether the creation was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=functionModuleCreate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def update_function_module(functionModuleUpdate: FunctionModuleUpdate) -> str:
    """Updates the source code of an existing ABAP function module.

    sourceCode replaces the whole function module, so it must contain the COMPLETE source code, from FUNCTION to
    ENDFUNCTION, not only the changed parts. Before updating, read the function module with read_function_module.
    Send only the source code, without the header and the code block markers returned by read_function_module.

    The parameters and exceptions are part of the FUNCTION statement (IMPORTING, EXPORTING, CHANGING, TABLES,
    EXCEPTIONS or RAISING). Do not send them as a comment block (*"). Changing or removing existing parameters
    can break the programs that call the function module.

    The updated function module is saved as inactive. Afterwards, use check_function_module_syntax and
    activate_function_module.

    To keep the current description, leave shortDescription empty.

    Function modules of generated function groups cannot be updated with this tool. SAP may also refuse the
    update, e.g. if the function module is locked by a user or belongs to another system. If the update is
    refused, inform the user about the reason.

    Args:
        functionModuleUpdate: An instance of FunctionModuleUpdate containing the updated function module details.

    Returns:
        A message indicating whether the update was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=functionModuleUpdate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
    
async def check_function_module_syntax(name: str) -> str:
    """Perform a syntax check on the source code of an ABAP function module.

    The whole function group is checked. Messages that refer to another object of the function group show that
    object.

    SAP may add blank lines when a function module is saved. The line numbers refer to the source code returned by
    read_function_module, not to the source code sent to update_function_module.

    Args:
        name: The name of the ABAP function module to check.

    Returns:
        A message indicating whether the source code is syntactically correct or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url + "/check", params={"name": name, "r": str(uuid.uuid4())})
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text    
    
async def activate_function_module(name: str) -> str:
    """Activates the source code of an ABAP function module.

    Syntax errors prevent the activation. Warnings do not, they are returned together with the result.

    If the function group contains several new function modules that were never activated, SAP refuses to activate
    them one by one. Use activate_function_group instead.

    Args:
        name: The name of the ABAP function module to look up.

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
        ("read_function_module", read_function_module),
        ("search_function_modules", search_function_modules),
        ("create_function_module", create_function_module),
        ("update_function_module", update_function_module),
        ("check_function_module_syntax", check_function_module_syntax),
        ("activate_function_module", activate_function_module),
    ]
