import uuid
import httpx
import os

from dotenv import load_dotenv

from tools.sap_client import sap_client

load_dotenv()

url = os.getenv("BASE_URL") + "atc_mcp"

# The SAP system answers when the check is complete, which can take several minutes
RUN_TIMEOUT = 600

async def run_atc_check(transportRequest: str, checkVariant: str = "") -> str:
    """Runs an ABAP Test Cockpit (ATC) check for all objects of a transport request or task and returns the findings.

    The check can take several minutes. If the time limit is exceeded, get the results later with
    read_atc_results instead of starting the check again.

    Findings suppressed in the source code with pragmas or pseudo comments are not returned. If the result
    contains failed checks, the objects concerned were not completely checked.

    The line numbers refer to the include. For a method of a class, they count from the METHOD statement, not
    from the beginning of the source code returned by read_class.

    Args:
        transportRequest: The transport request or task whose objects are checked.
        checkVariant: The check variant. Default: the default check variant of the SAP system.

    Returns:
        The number of errors, warnings, information messages and failed checks, and the errors and warnings with
        object, position, description, check and source code line (at most 200, errors first).
    """

    payload = {"transportRequest": transportRequest, "checkVariant": checkVariant}

    async with sap_client(timeout=RUN_TIMEOUT) as client:

        try:

            response = await client.post(url, json=payload)

        except httpx.ReadTimeout:
            return (
                f"Error: The ATC check did not finish within {RUN_TIMEOUT} seconds. It may still be running in the "
                "SAP system. Get the results later with read_atc_results and compare the execution time."
            )

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_atc_results(transportRequest: str) -> str:
    """Returns the results of the latest ATC check of a transport request or task, without running it again.

    Only checks started with run_atc_check by the current SAP user, for the same request or task number, are
    found. The result shows the state at the time of the execution. To check later changes, use run_atc_check.

    Args:
        transportRequest: The transport request or task that was checked.

    Returns:
        The execution time and the findings, in the same format as run_atc_check. The source code line is left
        out if the source code was changed after the check.
    """

    params = {"transport_request": transportRequest, "r": str(uuid.uuid4())}

    async with sap_client() as client:

        try:

            response = await client.get(url, params=params)

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("run_atc_check", run_atc_check),
        ("read_atc_results", read_atc_results),
    ]
