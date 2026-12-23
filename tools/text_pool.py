import httpx
import os
import uuid

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from tools.sap_client import sap_client

class TextSymbol(BaseModel):
    key: str = Field(min_length=3, max_length=3, description="Key of the text symbol: letters, digits or underscores, e.g. 001")
    text: str = Field(min_length=1, max_length=132)

class TextElement(BaseModel):
    key: str = Field(min_length=1, max_length=8, description="Key of the text symbol, e.g. 001, or name of the selection screen field, e.g. P_BUKRS")
    text: str = Field(min_length=1, max_length=132, description="Selection texts have at most 30 characters")

class TextElementsCreate(BaseModel):
    program: str = Field(max_length=40)
    textElements: list[TextSymbol] = Field(min_length=1)
    transportRequest: str

class TextElementsUpdate(BaseModel):
    program: str = Field(max_length=40)
    textElements: list[TextElement] = Field(min_length=1)
    transportRequest: str

class TextElementsTranslate(BaseModel):
    program: str = Field(max_length=40)
    language: str = Field(min_length=2, max_length=2, description="Two-letter ISO code, e.g. PT")
    textElements: list[TextElement] = Field(min_length=1, description="Translated texts, with the keys of the original texts")
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "text_pool_mcp"

async def create_text_elements(textElements: TextElementsCreate) -> str:
    """Creates new text symbols (e.g. TEXT-001) in an ABAP program, in the original language of the program.

    Existing text symbols are not overwritten. Use update_text_elements to change them.

    Selection texts are not created with this tool. SAP provides them when a PARAMETERS or SELECT-OPTIONS field is
    added to the program. After activating the program, set their texts with update_text_elements.

    The text symbols are active immediately. Some of them can be refused while the others are created: check the
    result and inform the user about the reasons.

    Args:
        textElements: A TextElementsCreate object containing the program, the text symbols and the transport request.

    Returns:
        A string indicating which text symbols were created and which were refused.
    """

    async with sap_client() as client:

        try:

            response = await client.post(url, json=textElements.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_text_elements(program: str, language: str = "") -> str:
    """Returns the text symbols and the selection texts of an ABAP program in one language.

    In the original language, the selection screen fields without a text are listed too. In other languages, the
    texts that are not translated are listed. The available languages are also returned.

    The program title and the list headings are not included. Classes, function groups and includes are not
    supported.

    Args:
        program: The name of the ABAP program.
        language: The two-letter ISO code of the language, e.g. PT (optional). If not provided, the original language is used.

    Returns:
        A string describing the text elements of the program.
    """

    async with sap_client() as client:

        try:

            response = await client.get(url, params={"program": program, "language": language, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def update_text_elements(textElements: TextElementsUpdate) -> str:
    """Changes text symbols and selection texts of an ABAP program, in the original language of the program.

    The text symbols must exist. Use create_text_elements to create new ones. The text of a selection screen field
    can be set as soon as the program with the field is active, also if the field has no text yet.

    To change texts in another language, use translate_text_elements. Existing translations are not changed, so they
    may have to be adjusted too.

    Texts from the ABAP Dictionary cannot be changed here. Only programs in the customer namespaces Z* and Y* can be
    changed. The changes are active immediately. Some texts can be refused while the others are changed: check the
    result and inform the user about the reasons.

    Args:
        textElements: A TextElementsUpdate object containing the program, the texts and the transport request.

    Returns:
        A string indicating which texts were updated and which were refused.
    """

    async with sap_client() as client:

        try:

            response = await client.put(url, json=textElements.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def translate_text_elements(textElements: TextElementsTranslate) -> str:
    """Translates text symbols and selection texts of an ABAP program into another language.

    Existing translations are replaced. The texts must exist in the original language of the program. The program
    title and the list headings are not translated.

    Args:
        textElements: A TextElementsTranslate object containing the program, the language, the translated texts and the transport request.

    Returns:
        A string indicating which texts were translated, which were refused and which are still not translated.
    """

    async with sap_client() as client:

        try:

            response = await client.put(url + "/set_translation", params={"r": str(uuid.uuid4())}, json=textElements.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("create_text_elements", create_text_elements),
        ("read_text_elements", read_text_elements),
        ("update_text_elements", update_text_elements),
        ("translate_text_elements", translate_text_elements),
    ]
