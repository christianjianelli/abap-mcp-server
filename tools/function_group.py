import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel

class FunctionGroupCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str

class FunctionGroupUpdate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "func_group_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)


async def read_function_group(name: str) -> str:
    """Returns the description, package and source code of an ABAP function group.

    The source code is the main program of the function group, which contains only INCLUDE statements. Use
    search_function_modules to find the function modules and read_function_module to read them.

    Args:
        name: The name of the ABAP function group to look up.

    Returns:
        The description, package and source code of the ABAP function group.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
    
async def search_function_groups(package: str, name: str = "", description: str = "") -> str:
    """Returns a list of ABAP function groups matching the search criteria.

    Args:
        package: The package containing the ABAP function group.
        name: The name of the ABAP function group to look up.
        description: A description of the ABAP function group.

    Returns:
        A list of ABAP function groups matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
    
async def create_function_group(functionGroupCreate: FunctionGroupCreate) -> str:
    """Creates a new ABAP function group.

    The function group is created without function modules. Afterwards, use create_function_module to add them.

    Args:
        functionGroupCreate: An instance of FunctionGroupCreate containing the function group details.

    Returns:
        A message indicating whether the creation was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=functionGroupCreate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text    
    
async def update_function_group(functionGroupUpdate: FunctionGroupUpdate) -> str:
    """Updates the description of an existing ABAP function group.

    Only the description can be updated. To change the source code of a function module, use
    update_function_module.

    The change may be saved as inactive. Afterwards, use activate_function_group.

    Generated function groups cannot be updated with this tool. SAP may also refuse the update, e.g. if the
    function group is locked by a user or belongs to another system. If the update is refused, inform the user
    about the reason.

    Args:
        functionGroupUpdate: An instance of FunctionGroupUpdate containing the updated function group details.

    Returns:
        A message indicating whether the update was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=functionGroupUpdate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text    
    
async def check_function_group_syntax(name: str) -> str:
    """Perform a syntax check on the source code of an ABAP function group.

    The function modules and includes of the function group are checked as well, including inactive changes.
    Messages that refer to one of them show that object.

    Args:
        name: The name of the ABAP function group to check.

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
    
async def activate_function_group(name: str) -> str:
    """Activates an ABAP function group.

    All inactive objects of the function group that were changed by the current user are activated, e.g. function
    modules. Use it to activate several new function modules together.

    Syntax errors prevent the activation. Warnings do not, they are returned together with the result.

    Args:
        name: The name of the ABAP function group to activate.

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
        ("read_function_group", read_function_group),
        ("search_function_groups", search_function_groups),
        ("create_function_group", create_function_group),
        ("update_function_group", update_function_group),
        ("check_function_group_syntax", check_function_group_syntax),
        ("activate_function_group", activate_function_group),
    ]
