import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel

class FunctionModuleCreate(BaseModel):
    name: str
    shortDescription: str
    functionGroup: str
    transportRequest: str

class FunctionModuleUpdate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    sourceCode: str

load_dotenv()

url = os.getenv("BASE_URL") + "func_module_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)


async def read_function_module(name: str) -> str:
    """Returns the source code of an ABAP function module.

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
    """Updates an existing ABAP function module.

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
