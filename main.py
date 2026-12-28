from mcp.server.fastmcp import FastMCP
from tools import (
    user_info,
    domain,
    data_element,
    structure,
    database_table,
    table_type,
    cds,
    sql,
    program,
    program_include,
    function_module,
    function_group,
    oo_class,
    oo_interface,
    transport_request,
    message_class,
    message,
    text_pool,
    transaction,
    runtime_error,
    atc,
    where_used,
    abap_activate,
    version,
)

# Initialize FastMCP server
mcp = FastMCP("ABAP")

# Register the User Info tools
for tool_name, tool_function in user_info.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP DDIC domain tools
for tool_name, tool_function in domain.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP DDIC data element tools
for tool_name, tool_function in data_element.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP DDIC structure tools
for tool_name, tool_function in structure.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP DDIC database table tools
for tool_name, tool_function in database_table.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP DDIC table type tools
for tool_name, tool_function in table_type.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP CDS view tools
for tool_name, tool_function in cds.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP SQL tools
for tool_name, tool_function in sql.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP program tools
for tool_name, tool_function in program.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP program include tools
for tool_name, tool_function in program_include.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP function module tools
for tool_name, tool_function in function_module.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP function group tools
for tool_name, tool_function in function_group.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP OO class tools
for tool_name, tool_function in oo_class.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP OO interface tools
for tool_name, tool_function in oo_interface.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP transport request tools
for tool_name, tool_function in transport_request.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP message class tools
for tool_name, tool_function in message_class.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP message tools
for tool_name, tool_function in message.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP text element tools
for tool_name, tool_function in text_pool.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP transaction tools
for tool_name, tool_function in transaction.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP runtime error tools
for tool_name, tool_function in runtime_error.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP Test Cockpit (ATC) tools
for tool_name, tool_function in atc.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP where-used tools
for tool_name, tool_function in where_used.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP object version tools
for tool_name, tool_function in version.get_tools():
    mcp.tool(name=tool_name)(tool_function)

# Register the ABAP Activate tools
for tool_name, tool_function in abap_activate.get_tools():
    mcp.tool(name=tool_name)(tool_function)    

def main():
    # Initialize and run the server
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()