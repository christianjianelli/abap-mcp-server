import uuid
import httpx
import os

from pydantic import BaseModel, Field
from dotenv import load_dotenv

from tools.sap_client import sap_client

class ReportTransactionCreate(BaseModel):
    transactionCode: str = Field(min_length=1, max_length=20, description="Transaction code in the customer namespace (Z* or Y*)")
    shortDescription: str = Field(min_length=1, max_length=36, description="Description in the logon language, which becomes the original language")
    program: str = Field(min_length=1, max_length=40, description="Executable program (report)")
    package: str
    transportRequest: str

class DialogTransactionCreate(BaseModel):
    transactionCode: str = Field(min_length=1, max_length=20, description="Transaction code in the customer namespace (Z* or Y*)")
    shortDescription: str = Field(min_length=1, max_length=36, description="Description in the logon language, which becomes the original language")
    program: str = Field(min_length=1, max_length=40, description="Program that contains the screen")
    screenNumber: int = Field(ge=1, le=9999, description="Initial screen, e.g. 100")
    package: str
    transportRequest: str

class TransactionTranslation(BaseModel):
    transactionCode: str = Field(min_length=1, max_length=20)
    shortDescription: str = Field(min_length=1, max_length=36, description="Translated description")
    language: str = Field(min_length=2, max_length=2, description="Two-letter ISO code, e.g. PT")
    transportRequest: str

load_dotenv()

url = os.getenv("BASE_URL") + "transaction_mcp"

async def read_transaction(transactionCode: str) -> str:
    """Returns the definition of an SAP transaction. The transaction is not executed.

    Args:
        transactionCode: The transaction code to look up.

    Returns:
        A string describing the transaction: description, type, program (report and dialog transactions), screen
        (dialog transactions), package, original and available languages, and the current transport request.
        For parameter and variant transactions, the called transaction and the parameters are not returned.
        Object-oriented transactions are not supported.
    """

    async with sap_client() as client:

        try:

            response = await client.get(url, params={"transaction_code": transactionCode, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def search_transactions(package: str, transactionCode: str = "", description: str = "") -> str:
    """Search for transactions within a package, optionally filtered by transaction code and description.

    Args:
        package: The package containing the transactions.
        transactionCode: Optional transaction code filter.
        description: Optional description filter.

    Returns:
        A list of transactions matching the search criteria, with their type and, for report and dialog
        transactions, the program they start.
    """

    async with sap_client() as client:

        try:

            response = await client.get(url, params={"package": package, "transaction_code": transactionCode, "description": description, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def create_report_transaction(transaction: ReportTransactionCreate) -> str:
    """Creates a transaction that starts an executable program (report) with its selection screen.

    To start a screen of a program instead, use create_dialog_transaction.

    The program must exist, be active and be executable. Only transactions in the customer namespaces Z* and Y*
    can be created.

    Args:
        transaction: A ReportTransactionCreate object containing the details of the transaction to create.

    Returns:
        A message indicating whether the creation was successful or not.
    """

    async with sap_client() as client:

        try:

            response = await client.post(url, json=transaction.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def create_dialog_transaction(transaction: DialogTransactionCreate) -> str:
    """Creates a transaction that starts a screen (dynpro) of a program.

    To start an executable program (report) instead, use create_report_transaction.

    The program must exist and be active. The existence of the screen is NOT checked: make sure that the program
    has this screen, otherwise the transaction cannot be started. Only transactions in the customer namespaces Z*
    and Y* can be created.

    Args:
        transaction: A DialogTransactionCreate object containing the details of the transaction to create.

    Returns:
        A message indicating whether the creation was successful or not.
    """

    payload = transaction.model_dump()

    # The screen number has 4 digits in SAP, e.g. 0100
    payload["screenNumber"] = f"{transaction.screenNumber:04d}"

    async with sap_client() as client:

        try:

            response = await client.post(url, json=payload)

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def translate_transaction(translation: TransactionTranslation) -> str:
    """Translates the short description of an existing transaction into another language.

    Only transactions in the customer namespaces Z* and Y* can be translated. The description in the original
    language cannot be changed with this tool.

    Args:
        translation: A TransactionTranslation object containing the translation details.

    Returns:
        A message indicating whether the translation was successful or not.
    """

    async with sap_client() as client:

        try:

            response = await client.put(url + "/set_translation", json=translation.model_dump())

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def get_transaction_translation(transactionCode: str, language: str) -> str:
    """Retrieves the translated short description of a transaction for a specific language.

    Args:
        transactionCode: The transaction code to retrieve the translation for.
        language: The two-letter ISO code of the language, e.g. PT.

    Returns:
        A string containing the translated short description of the transaction.
    """

    async with sap_client() as client:

        try:

            response = await client.get(url + "/get_translation", params={"transaction_code": transactionCode, "language": language, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("read_transaction", read_transaction),
        ("search_transactions", search_transactions),
        ("create_report_transaction", create_report_transaction),
        ("create_dialog_transaction", create_dialog_transaction),
        ("translate_transaction", translate_transaction),
        ("get_transaction_translation", get_transaction_translation),
    ]
