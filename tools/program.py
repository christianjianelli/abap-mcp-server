import httpx
import os
import uuid
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel

class ProgramCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str

class ProgramUpdate(BaseModel):
    name: str
    shortDescription: Optional[str] = ""
    transportRequest: str
    sourceCode: str

load_dotenv()

url = os.getenv("BASE_URL") + "program_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)


async def read_program(name: str) -> str:
    """Returns the source code of an ABAP program.

    The source code is returned in an abap code block, after the name and the description of the program.

    Includes cannot be read with this tool. Use read_include instead.

    Args:
        name: The name of the ABAP program to look up.

    Returns:
        The source code of the ABAP program.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def search_programs(package: str, name: str = "", description: str = "") -> str:
    """Returns a list of ABAP programs matching the search criteria.

    Includes are not returned. Use search_includes instead.

    Args:
        package: The package containing the ABAP program.
        name: The name of the ABAP program to look up.
        description: A description of the ABAP program.

    Returns:
        A list of ABAP programs matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_program(programCreate: ProgramCreate) -> str:
    """Creates a new ABAP program.

    The program is created without any logic. Afterwards, use update_program to add the source code.

    Args:
        programCreate: An instance of ProgramCreate containing the program details.

    Returns:
        A message indicating whether the creation was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=programCreate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text


async def update_program(programUpdate: ProgramUpdate) -> str:
    """Updates the source code of an existing ABAP program.

    sourceCode replaces the whole program, so it must contain the COMPLETE source code, not only the changed
    parts. Before updating, read the program with read_program. Send only the source code, without the name, the
    description and the code block markers returned by read_program.

    The updated program is saved as inactive. Afterwards, use check_program_syntax and activate_program.

    To keep the current description, leave shortDescription empty.

    Generated programs cannot be updated with this tool. SAP may also refuse the update, e.g. if the program is
    locked by a user or belongs to another system. If the update is refused, inform the user about the reason.

    Args:
        programUpdate: An instance of ProgramUpdate containing the updated program details.

    Returns:
        A message indicating whether the update was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=programUpdate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text
    
async def activate_program(name: str) -> str:
    """Activates the source code of an ABAP program.

    Syntax errors prevent the activation. Warnings do not, they are returned together with the result.

    Args:
        name: The name of the ABAP program to look up.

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
    
async def check_program_syntax(name: str) -> str:
    """Perform a syntax check on the source code of an ABAP program.

    The inactive version is checked, if there is one. Otherwise, the active version is checked.

    Args:
        name: The name of the ABAP program to check.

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
        ("read_program", read_program),
        ("search_programs", search_programs),
        ("create_program", create_program),
        ("update_program", update_program),
        ("activate_program", activate_program),
        ("check_program_syntax", check_program_syntax),
    ]
