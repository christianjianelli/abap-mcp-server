import uuid
import httpx
import os

from typing import Literal

from dotenv import load_dotenv

from tools.sap_client import sap_client

load_dotenv()

url = os.getenv("BASE_URL") + "where_used_mcp"

# The search and the determination of the source code lines can take minutes for objects used in many places
SEARCH_TIMEOUT = 300

ObjectType = Literal["CLAS", "INTF", "PROG", "FUNC", "TABL", "DTEL", "DOMA", "TTYP", "DDLS", "MSAG"]

async def search_where_used(objectType: ObjectType, objectName: str, component: str = "", maxResults: int = 50, includeSourceCode: bool = True) -> str:
    """Searches where an ABAP repository object is used (where-used list), with the source code lines of the usages.

    Use this tool before changing or removing an object, to find the code that depends on it. For a method,
    attribute, constant, type or event of a class or interface, use the component parameter.

    The search uses the where-used index of the SAP system. Dynamic usages, e.g. a class name in a character
    string, are not found. The index can be incomplete, especially for SAP standard code, so an empty result does
    not prove that an object is unused.

    Args:
        objectType: The type of the object: CLAS (class), INTF (interface), PROG (program or include), FUNC
            (function module), TABL (database table or structure), DTEL (data element), DOMA (domain), TTYP
            (table type), DDLS (CDS view) or MSAG (message class).
        objectName: The name of the object.
        component: Only for CLAS and INTF: the component whose usages are searched. It must be declared in this
            class or interface. For an inherited component or a component of an interface, use the class or
            interface that declares it.
        maxResults: Maximum number of objects to return (1 to 500).
        includeSourceCode: If false, the source code lines are left out. This is faster for objects used in
            many places.

    Returns:
        The number of objects found and, for each object, the package, the parts (e.g. methods) that contain the
        usages, and the source code lines. The line numbers of a method count from the METHOD statement, not from
        the beginning of the source code returned by read_class. For parts listed without a source
        code line, SAP could not determine it, e.g. for indirect usages. Read the part to find the usage.
    """

    params = {
        "object_type": objectType,
        "object_name": objectName,
        "component": component,
        "max_results": maxResults,
        "source_code": "true" if includeSourceCode else "false",
        "r": str(uuid.uuid4()),
    }

    async with sap_client(timeout=SEARCH_TIMEOUT) as client:

        try:

            response = await client.get(url, params=params)

        except httpx.ReadTimeout:
            return (
                f"Error: The where-used search did not finish within {SEARCH_TIMEOUT} seconds. "
                "Try again with a smaller maxResults or with includeSourceCode set to false."
            )

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("search_where_used", search_where_used),
    ]
