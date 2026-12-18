import httpx
import json
import os
import uuid

from typing import Dict, List, Literal, Optional, Union
from dotenv import load_dotenv
from pydantic import BaseModel, model_validator

Scalar = Union[bool, int, float, str]

class Condition(BaseModel):
    field: str
    operator: Literal["=", "<>", "<", "<=", ">", ">=", "LIKE", "NOT LIKE", "IN"] = "="
    value: Union[Scalar, List[Scalar]]

    @model_validator(mode="after")
    def check_value(self):
        if (self.operator == "IN") != isinstance(self.value, list):
            raise ValueError("A list of values is required for IN and only allowed for IN.")
        if self.value == []:
            raise ValueError("IN requires at least one value.")
        return self

load_dotenv()

url = os.getenv("BASE_URL") + "sql_mcp"
username = os.getenv("SAP_USERNAME")
password = os.getenv("SAP_PASSWORD")
auth = httpx.BasicAuth(username=username, password=password)

def _to_text(value: Scalar) -> str:
    # ABAP booleans are 'X' and ' '
    if isinstance(value, bool):
        return "X" if value else ""
    return str(value)

def _conditions_to_json(conditions: List[Condition]) -> str:
    """Serializes the conditions into the structure expected by the ABAP class YCL_AAI_FC_SQL_EXECUTOR."""
    items = []
    for condition in conditions:
        value = condition.value
        items.append({
            "field": condition.field,
            "operator": condition.operator,
            "value": [_to_text(v) for v in value] if isinstance(value, list) else _to_text(value)
        })
    return json.dumps(items) if items else ""

def _values_to_text(values: Dict[str, Optional[Scalar]]) -> Dict[str, Optional[str]]:
    # Sent as text, so that no precision is lost when the JSON is deserialized
    return {field: None if value is None else _to_text(value) for field, value in values.items()}

async def execute_sql_query(fieldlist: str, table: str, conditions: List[Condition] = [], max_rows: int = 100) -> str:
    """Executes a SQL query on the SAP system and returns the results.

    Args:
        fieldlist: A comma-separated list of fields to select (e.g. "FIELD1, FIELD2") or "*" for all fields. SQL expressions are not supported.
        table: The name of the table to query. Table names should be in uppercase.
        conditions: The conditions to filter the results, combined with AND (e.g. [{"field": "FIELD1", "operator": "=", "value": "A"}, {"field": "FIELD2", "operator": "IN", "value": ["B", "C"]}]). Raw SQL is not supported. Do not filter by client.
        max_rows: The maximum number of records to return (1 to 1000). If more records exist, "truncated" is true in the result.

    Returns:
        A string containing the results of the query, or an error message if the query fails.
    """
    
    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:
    
            response = await client.get(url, params={"fieldlist": fieldlist, "table": table, "where": _conditions_to_json(conditions), "max_rows": max_rows, "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text
        
async def execute_sql_insert(table: str, data: Dict[str, Optional[Scalar]]) -> str:
    """Executes a SQL INSERT statement on the SAP system and returns the result.

    Args:
        table: The name of the table to insert into. Table names should be in uppercase.
        data: A dictionary containing the field names as keys and their corresponding values. Field names should be in uppercase. Dates must have the format YYYYMMDD and times HHMMSS. Values that do not fit the field are rejected.

    Returns:
        A string containing the result of the INSERT statement, or an error message if the statement fails.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.post(url, params={"table": table, "r": str(uuid.uuid4())}, json=_values_to_text(data))

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
            
        return response.text
        
async def execute_sql_update(table: str, values: Dict[str, Scalar], conditions: List[Condition]) -> str:
    """Executes a SQL UPDATE statement on the SAP system and returns the result.

    Args:
        table: The name of the table to update. Table names should be in uppercase.
        values: The fields to update and their new values (e.g. {"FIELD1": "value1", "FIELD2": "value2"}). Values can have at most 255 characters.
        conditions: The conditions to select the records to update, combined with AND (e.g. [{"field": "FIELD1", "operator": "=", "value": "A"}]). At least one is required. Raw SQL is not supported. At most 100 records can be updated per call.

    Returns:
        A string containing the result of the UPDATE statement, or an error message if the statement fails.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.put(url, params={"table": table, "values": json.dumps(_values_to_text(values)), "where": _conditions_to_json(conditions), "r": str(uuid.uuid4())})
    
        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"
        
        return response.text

async def execute_sql_delete(table: str, conditions: List[Condition]) -> str:
    """Executes a SQL DELETE statement on the SAP system and returns the result.

    Args:
        table: The name of the table to delete from. Table names should be in uppercase.
        conditions: The conditions to select the records to delete, combined with AND (e.g. [{"field": "FIELD1", "operator": "=", "value": "A"}]). At least one is required. Raw SQL is not supported. At most 100 records can be deleted per call.

    Returns:
        A string containing the result of the DELETE statement, or an error message if the statement fails.
    """

    async with httpx.AsyncClient(auth=auth, verify=False, timeout=60) as client:

        try:

            response = await client.delete(url, params={"table": table, "where": _conditions_to_json(conditions), "r": str(uuid.uuid4())})

        except httpx.RequestError as e:
            return f"Error: {e!r}"
        
        if response.is_error:
            return f"Error: {response.status_code} - {response.reason_phrase}"

        return response.text

def get_tools():
    return [
        ("execute_sql_query", execute_sql_query),
        ("execute_sql_insert", execute_sql_insert),
        ("execute_sql_update", execute_sql_update),
        ("execute_sql_delete", execute_sql_delete)
    ]
