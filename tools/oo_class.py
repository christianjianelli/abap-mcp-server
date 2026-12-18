import httpx
import os
import uuid
from typing import Literal, Optional

from dotenv import load_dotenv
from pydantic import BaseModel

class ClassCreate(BaseModel):
    name: str
    shortDescription: str
    transportRequest: str
    package: str

class ClassUpdate(BaseModel):
    name: str
    shortDescription: Optional[str] = ""
    transportRequest: str
    sourceCode: str

load_dotenv()

url = os.getenv("BASE_URL") + "oo_class_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_class(name: str, include: Optional[Literal["definitions", "implementations", "macros", "testclasses"]] = None) -> str:
    """Returns the source code of an ABAP class.

    By default, only the global class is returned. Local classes and types, macros and ABAP Unit test classes
    are stored in separate includes. They may use components of the global class, so read them with the include
    parameter before changing or removing existing components.

    The source code of an include is read-only: never send it to update_class.

    Args:
        name: The name of the ABAP class to look up.
        include: The include to read instead of the global class (optional): definitions (local definitions),
            implementations (local implementations), macros or testclasses.

    Returns:
        The source code of the ABAP class.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            params = {"name": name, "r": str(uuid.uuid4())}

            if include:
                params["include"] = include

            response = await client.get(url, params=params)
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def search_classes(package: str, name: str = "", description: str = "") -> str:
    """Returns a list of ABAP classes matching the search criteria.

    Args:
        package: The package containing the ABAP class.
        name: The name of the ABAP class to look up.
        description: A description of the ABAP class.

    Returns:
        A list of ABAP classes matching the search criteria.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})
       
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def create_class(abapClassCreate: ClassCreate) -> str:
    """Creates a new ABAP class.

    Args:
        abapClass: An instance of ClassCreate containing the class details.

    Returns:
        A message indicating whether the creation was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=abapClassCreate.model_dump())

        
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def update_class(abapClassUpdate: ClassUpdate) -> str:
    """Updates the source code of an existing ABAP class.

    sourceCode replaces the whole global class, so it must contain the COMPLETE source code (definition and
    implementation), not only the changed parts. Before updating, read the class with read_class.

    The updated class is saved as inactive. Afterwards, use check_class_syntax and activate_class.

    To keep the current description, leave shortDescription empty.

    Generated classes and classes of special categories (other than general, exception and test classes)
    cannot be updated with this tool. SAP may also refuse the update, e.g. if the class is locked by a user,
    enhanced, or belongs to another system. If the update is refused, inform the user about the reason.

    Local definitions, local implementations, macros and test classes cannot be changed with this tool. Read
    them with the include parameter of read_class to make sure that your changes do not break them.

    Args:
        abapClassUpdate: An instance of ClassUpdate containing the updated class details.

    Returns:
        A message indicating whether the update was successful or not.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=abapClassUpdate.model_dump())
        
        except httpx.RequestError as e:
            return f"Error: {e!r}"        
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def activate_class(name: str) -> str:
    """Activates the source code of an ABAP class.

    Args:
        name: The name of the ABAP class to look up.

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
        
async def check_class_syntax(name: str) -> str:
    """Perform a syntax check on the source code of an ABAP class.

    Args:
        name: The name of the ABAP class to check.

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
        ("read_class", read_class),
        ("search_classes", search_classes),
        ("create_class", create_class),
        ("update_class", update_class),
        ("activate_class", activate_class),
        ("check_class_syntax", check_class_syntax),
    ]
