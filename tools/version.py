import difflib
import httpx
import os
import re
import uuid
from typing import Literal, Optional

from dotenv import load_dotenv

load_dotenv()

url = os.getenv("BASE_URL") + "version_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

ObjectType = Literal["PROG", "CLAS", "INTF", "FUNC", "TABL", "DTEL", "DOMA", "TTYP"]

# abap: source code, text: definition of a dictionary object
CODE_BLOCK_START = re.compile(r"\n```(?:abap|text)\n")
CODE_BLOCK_END = "\n```"


async def get_object_versions(object_type: ObjectType, object_name: str, part: Optional[str] = None) -> str:
    """Returns the version history of an ABAP object: version number, date, author and transport request.

    SAP usually stores a version when a transport request is released, so an object that was never released may
    only have an active version. Besides the stored versions, the list contains the active version and, if there
    are inactive changes, the inactive version.

    The parts of a class have separate versions. Without the part parameter, the parts of the class are returned
    with the number of stored versions. Deleted methods are included if they have stored versions.

    Args:
        object_type: The type of the object: PROG (programs and includes), CLAS (classes), INTF (interfaces),
            FUNC (function modules), TABL (database tables and structures), DTEL (data elements), DOMA (domains) or
            TTYP (table types).
        object_name: The name of the object.
        part: The part of the object. For CLAS: PUBLIC, PROTECTED, PRIVATE (sections of the
            definition), DEFINITIONS, IMPLEMENTATIONS, MACROS, TESTCLASSES (local includes) or the name of a method.
            For TABL: TECHNICAL_SETTINGS (technical settings of a database table), which have separate versions.

    Returns:
        The versions of the object, or the parts of the class.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            params = {"object_type": object_type, "object_name": object_name, "r": str(uuid.uuid4())}

            if part:
                params["part"] = part

            response = await client.get(url, params=params)

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

async def read_object_version(object_type: ObjectType, object_name: str, version: str, part: Optional[str] = None) -> str:
    """Returns the source code of a version of an ABAP object, or the definition of a dictionary object as text.

    Use get_object_versions to find the available versions. To find out what changed between two versions, use
    compare_object_versions instead of reading both versions.

    Args:
        object_type: The type of the object: PROG (programs and includes), CLAS (classes), INTF (interfaces),
            FUNC (function modules), TABL (database tables and structures), DTEL (data elements), DOMA (domains) or
            TTYP (table types).
        object_name: The name of the object.
        version: The version number (e.g. 3), active or inactive.
        part: The part of the object. Required for CLAS: PUBLIC, PROTECTED, PRIVATE (sections of the
            definition), DEFINITIONS, IMPLEMENTATIONS, MACROS, TESTCLASSES (local includes) or the name of a method.
            For TABL: TECHNICAL_SETTINGS (technical settings of a database table), which have separate versions.

    Returns:
        The source code or the definition of the version.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            params = {"object_type": object_type, "object_name": object_name, "version": version, "r": str(uuid.uuid4())}

            if part:
                params["part"] = part

            response = await client.get(url + "/read", params=params)

        except httpx.RequestError as e:
            return f"Error: {e!r}"

        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def _extract_source(text: str) -> Optional[list[str]]:
    """Returns the lines of the code block, or None if the response is a message without source code."""

    text = text.replace("\r\n", "\n")

    start = CODE_BLOCK_START.search(text)

    # The source code itself can contain code block markers, so the last one is the end
    end = text.rfind(CODE_BLOCK_END)

    if start is None or end < start.end() - 1:
        return None

    # Only a line feed ends a line. splitlines() would also split at other characters
    return text[start.end():end].split("\n")

async def compare_object_versions(
    object_type: ObjectType,
    object_name: str,
    version_from: str,
    version_to: str = "active",
    part: Optional[str] = None,
    context_lines: int = 3,
) -> str:
    """Compares two versions of an ABAP object and returns the differences as a unified diff.

    Lines starting with - exist only in version_from, lines starting with + only in version_to. Use
    get_object_versions to find the available versions.

    Args:
        object_type: The type of the object: PROG (programs and includes), CLAS (classes), INTF (interfaces),
            FUNC (function modules), TABL (database tables and structures), DTEL (data elements), DOMA (domains) or
            TTYP (table types).
        object_name: The name of the object.
        version_from: The old version: a version number (e.g. 3), active or inactive.
        version_to: The new version: a version number, active or inactive (default: active).
        part: The part of the object. Required for CLAS: PUBLIC, PROTECTED, PRIVATE (sections of the
            definition), DEFINITIONS, IMPLEMENTATIONS, MACROS, TESTCLASSES (local includes) or the name of a method.
            For TABL: TECHNICAL_SETTINGS (technical settings of a database table), which have separate versions.
        context_lines: The number of unchanged lines shown around each change (default: 3).

    Returns:
        The differences between the versions, or a message if there are none.
    """

    sources = []

    for version in (version_from, version_to):

        text = await read_object_version(object_type, object_name, version, part)

        source = _extract_source(text)

        if source is None:
            return text

        sources.append(source)

    label = f"{object_type} {object_name.upper()}" + (f" {part.upper()}" if part else "")

    diff = list(difflib.unified_diff(
        sources[0],
        sources[1],
        fromfile=f"{label} (version {version_from})",
        tofile=f"{label} (version {version_to})",
        n=max(context_lines, 0),
        lineterm="",
    ))

    if not diff:
        return f"No differences between version {version_from} and version {version_to} of {label}."

    return "```diff\n" + "\n".join(diff) + "\n```"

def get_tools():
    return [
        ("get_object_versions", get_object_versions),
        ("read_object_version", read_object_version),
        ("compare_object_versions", compare_object_versions),
    ]
