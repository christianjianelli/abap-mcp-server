import httpx
import os
import uuid
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

class IncludeCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str

class IncludeUpdate(BaseModel):
    name: str
    shortDescription: Optional[str] = ""
    transportRequest: str
    sourceCode: str

load_dotenv()

url = os.getenv("BASE_URL") + "prog_include_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)


async def read_include(name: str) -> str:
    """Returns the source code of an ABAP include.

    The source code is returned in an abap code block, after the name, the description and, if there is exactly
    one, the main program of the include.

    Includes of function groups can be read as well, e.g. LZFG_TESTTOP with the global data of function group
    ZFG_TEST.

    Programs cannot be read with this tool. Use read_program instead.

    Args:
        name: The name of the ABAP include to look up.

    Returns:
        The source code of the ABAP include.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def search_includes(package: str, name: str = "", description: str = "") -> str:
    """Returns a list of ABAP includes matching the search criteria.

    Includes of function groups are not returned. Use read_function_group to find them.

    Args:
        package: The package containing the ABAP include.
        name: The name of the ABAP include to look up.
        description: A description of the ABAP include.

    Returns:
        A list of ABAP includes matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_include(includeCreate: IncludeCreate) -> str:
    """Creates a new ABAP include.

    The include is created without any logic. Afterwards, use update_include to add the source code and
    update_program to add the INCLUDE statement to the main program.

    Args:
        includeCreate: An instance of IncludeCreate containing the include details.

    Returns:
        A message indicating whether the creation was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=includeCreate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text


async def update_include(includeUpdate: IncludeUpdate) -> str:
    """Updates the source code of an existing ABAP include.

    sourceCode replaces the whole include, so it must contain the COMPLETE source code, not only the changed
    parts. Before updating, read the include with read_include. Send only the source code, without the name, the
    description, the main program and the code block markers returned by read_include.

    The updated include is saved as inactive. Afterwards, use check_include_syntax and activate_include.

    Changing or removing existing declarations can break the programs that use the include.

    To keep the current description, leave shortDescription empty.

    Includes of function groups can be updated, except those managed by SAP (e.g. LZFG_TESTUXX) and those that
    contain a function module (e.g. LZFG_TESTU01). Use update_function_module for function modules. Includes of
    classes are not supported.

    Generated includes cannot be updated with this tool. SAP may also refuse the update, e.g. if the include is
    locked by a user or belongs to another system. If the update is refused, inform the user about the reason.

    Args:
        includeUpdate: An instance of IncludeUpdate containing the updated include details.

    Returns:
        A message indicating whether the update was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=includeUpdate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
    
async def activate_include(name: str) -> str:
    """Activates the source code of an ABAP include.

    Syntax errors prevent the activation. Warnings do not, they are returned together with the result.

    If an include of a function group was changed together with other objects of the function group, use
    activate_function_group instead.

    Args:
        name: The name of the ABAP include to look up.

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
    
async def check_include_syntax(name: str) -> str:
    """Perform a syntax check on the source code of an ABAP include.

    The include is checked together with one of its main programs, so it must be used in a program. Messages that
    refer to another object, e.g. the main program, show that object.

    Args:
        name: The name of the ABAP include to check.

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

def get_tools():
    return [
        ("read_include", read_include),
        ("search_includes", search_includes),
        ("create_include", create_include),
        ("update_include", update_include),
        ("activate_include", activate_include),
        ("check_include_syntax", check_include_syntax),
    ]
