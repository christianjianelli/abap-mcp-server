import uuid
import httpx
import os

from dotenv import load_dotenv

from tools.sap_client import sap_client

load_dotenv()

url = os.getenv("BASE_URL") + "runtime_error_mcp"

async def search_runtime_errors(dateFrom: str = "", dateTo: str = "", timeFrom: str = "", timeTo: str = "", user: str = "", program: str = "", errorId: str = "", maxRows: int = 50) -> str:
    """Searches for ABAP runtime errors (short dumps, transaction ST22) in the logon client, newest first.

    Use this tool when an ABAP program, or another tool, fails unexpectedly, e.g. with an HTTP error 500. Without
    parameters, the runtime errors of today are returned. For the details of an error, use read_runtime_error.

    The program is the one that was terminated. It can be an SAP program, even if the cause is in a customer
    program that called it. If a filter by program finds nothing, search without it.

    Args:
        dateFrom: Start date, format YYYY-MM-DD. Default: dateTo.
        dateTo: End date, format YYYY-MM-DD. Default: today.
        timeFrom: Time on the start date, format HH:MM or HH:MM:SS, in the time zone of the SAP system.
        timeTo: Time on the end date, format HH:MM or HH:MM:SS, in the time zone of the SAP system.
        user: SAP user, * as wildcard.
        program: Terminated program, * as wildcard: the name of a class, a program or, for function modules, the
            main program of the function group, e.g. SAPLZFG_TEST.
        errorId: Runtime error, e.g. COMPUTE_INT_ZERODIVIDE, * as wildcard.
        maxRows: Maximum number of runtime errors to return (1 to 200).

    Returns:
        A list of runtime errors with ID, date, time, user, error, exception and position in the source code, and
        the current date and time of the SAP system.
    """

    params = {
        "date_from": dateFrom,
        "date_to": dateTo,
        "time_from": timeFrom,
        "time_to": timeTo,
        "user": user,
        "program": program,
        "error_id": errorId,
        "max_rows": maxRows,
        "r": str(uuid.uuid4()),
    }

    async with sap_client() as client:

        try:

            response = await client.get(url, params=params)

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_runtime_error(id: str) -> str:
    """Returns the details of an ABAP runtime error (short dump).

    The source code extracts show the current source code. A warning is returned if it was changed after the
    runtime error. The line numbers refer to the include. For a method of a class, they count from the METHOD
    statement, not from the beginning of the source code returned by read_class.

    The contents of the variables are not returned as a separate section, but the error texts can contain values.

    Args:
        id: The ID of the runtime error, as returned by search_runtime_errors.

    Returns:
        The error, exception, position, error analysis, correction hints, source code extract and ABAP call stack.
        If an SAP program was terminated, also the source code extract of the last customer program (Z* or Y*) in
        the call stack.
    """

    async with sap_client() as client:

        try:

            response = await client.get(url + "/read", params={"id": id, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("search_runtime_errors", search_runtime_errors),
        ("read_runtime_error", read_runtime_error),
    ]
