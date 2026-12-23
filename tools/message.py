import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel, Field

class MessageCreate(BaseModel):
    messageClass: str = Field(max_length=20)
    messageNumber: int | None = Field(default=None, ge=0, le=999, description="If not sent, the next free number from 001 is used")
    messageText: str = Field(min_length=1, max_length=73, description="Placeholders: &1 to &4")
    transportRequest: str

class MessageUpdate(BaseModel):
    messageClass: str = Field(max_length=20)
    messageNumber: int = Field(ge=0, le=999)
    messageText: str = Field(min_length=1, max_length=73, description="Placeholders: &1 to &4")
    transportRequest: str

class MessageTranslate(BaseModel):
    messageClass: str = Field(max_length=20)
    messageNumber: int = Field(ge=0, le=999)
    messageText: str = Field(min_length=1, max_length=73, description="Translated text, with the same placeholders as the original text")
    language: str = Field(min_length=2, max_length=2, description="Two-letter ISO code, e.g. PT")
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "message_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

async def create_message(message: MessageCreate) -> str:
    """Creates a new message in an existing ABAP message class, in the original language of the message class.

    Existing messages are not overwritten. Use update_message to change them.

    Args:
        message: A MessageCreate object containing the necessary information to create the message.

    Returns:
        A string indicating the result of the creation, including the message number.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, json=message.model_dump(exclude_none=True))

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_message(messageClass: str, messageNumber: int, language: str = "") -> str:
    """Returns the text of a message in one language and the languages in which it is available.

    To read all messages of a message class, use read_message_class.

    Args:
        messageClass: The message class of the message.
        messageNumber: The number of the message (0 to 999).
        language: The two-letter ISO code of the language, e.g. PT (optional). If not provided, the original language is used.

    Returns:
        A string describing the message.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.get(url, params={"message_class": messageClass, "message_number": messageNumber, "language": language, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def update_message(message: MessageUpdate) -> str:
    """Changes the text of an existing message in the original language of its message class.

    To change the text in another language, use translate_message. Existing translations are not changed, so they
    may have to be adjusted too.

    Messages of SAP message classes and generated message classes cannot be changed. If the update is refused,
    inform the user about the reason.

    Args:
        message: A MessageUpdate object containing the necessary information to update the message.

    Returns:
        A string indicating the result of the update.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, json=message.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def translate_message(message: MessageTranslate) -> str:
    """Translates an existing message into another language. An existing translation is replaced.

    The message must have a text in the original language of the message class.

    Args:
        message: A MessageTranslate object containing the necessary information to translate the message.

    Returns:
        A string indicating the result of the translation.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url + "/set_translation?r=" + str(uuid.uuid4()), json=message.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("create_message", create_message),
        ("read_message", read_message),
        ("update_message", update_message),
        ("translate_message", translate_message),
    ]
