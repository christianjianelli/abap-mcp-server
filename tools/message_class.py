import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel, Field

class MessageClassCreate(BaseModel):
    name: str = Field(max_length=20)
    shortDescription: str = Field(min_length=1, max_length=60)
    package: str
    transportRequest: str

class MessageClassUpdate(BaseModel):
    name: str = Field(max_length=20)
    shortDescription: str = Field(min_length=1, max_length=60)
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "message_class_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def read_message_class(name: str) -> str:
    """Returns an ABAP message class with all its messages in the original language.

    Args:
        name: The message class to look up.

    Returns:
        A string describing the message class (description, package, original language, current transport request and messages).
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"name": name, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def search_message_classes(package: str, name: str = "", description: str = "") -> str:
    """Search for message classes within a package, optionally filtered by name and description.

    Args:
        package: Package name to limit the search.
        name: Optional message class name filter.
        description: Optional message class description filter.

    Returns:
        A string with the names and descriptions of the matching message classes.
    """

    if not package.strip():
        return "Error: the package is mandatory."

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"package": package, "name": name, "description": description, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def create_message_class(messageClass: MessageClassCreate) -> str:
    """Creates a new ABAP message class without messages. The logon language becomes its original language.

    Use create_message to add messages.

    Args:
        messageClass: A MessageClassCreate object containing the necessary information to create the message class.

    Returns:
        A string indicating the result of the creation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=messageClass.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def update_message_class(messageClass: MessageClassUpdate) -> str:
    """Changes the description of an existing ABAP message class. To change messages, use update_message.

    The update is refused if the logon language is not the original language of the message class. SAP message
    classes and generated message classes cannot be changed either. If the update is refused, inform the user
    about the reason.

    Args:
        messageClass: A MessageClassUpdate object containing the necessary information to update the message class.

    Returns:
        A string indicating the result of the update.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=messageClass.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("read_message_class", read_message_class),
        ("search_message_classes", search_message_classes),
        ("create_message_class", create_message_class),
        ("update_message_class", update_message_class),
    ]
