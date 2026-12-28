[![License](https://img.shields.io/github/license/christianjianelli/abap-mcp-server)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)

# ABAP AI tools - ABAP MCP Server

Let AI assistants such as GitHub Copilot, Claude Code and Codex work directly with your SAP development system: read and write ABAP code, manage dictionary objects, compare versions, handle transports and more.

This repository is the client side of the solution: a lightweight MCP server written in Python that runs on your computer. It makes the REST endpoints of the [ABAP AI tools - MCP tools](https://github.com/christianjianelli/yaai_mcp) available to any client that supports the Model Context Protocol (MCP). It is part of the [ABAP AI tools](https://github.com/christianjianelli/yaai) ecosystem.

Once it is set up, you can ask your assistant things like:

- "Read class `ZCL_ORDER_API` and explain what it does."
- "Create a domain and a data element for the order status, with the fixed values Open, Released and Closed."
- "What changed in program `ZORDER_REPORT` between the active version and the previous one?"
- "Activate all objects in my transport request."

> [!WARNING]
> These tools can change code and dictionary objects, modify table data and release transport requests. Use them in development systems only, and read [Security](#security) before you start.

## Contents

- [How it works](#how-it-works)
- [Available tools](#available-tools)
- [Getting started](#getting-started)
- [Configure your MCP client](#configure-your-mcp-client)
- [Security](#security)
- [Troubleshooting](#troubleshooting)
- [Help and feedback](#help-and-feedback)
- [License](#license)

## How it works

```mermaid
sequenceDiagram

    participant C as MCP Client (Codex, Copilot, ...)
    participant S as ABAP MCP Server (Python)
    participant F as MCP Function (Python)
    participant I as SAP ICF Service
    participant A as ABAP AI tools MCP
    participant SAP as SAP System

    C->>S: Tool Request
    S->>F: Invoke Tool
    F->>I: HTTP Request
    I->>A: Route Request
    A->>SAP: Execute ABAP Logic

    SAP-->>A: Response
    A-->>I: Response
    I-->>F: HTTP Response
    F-->>S: Tool Response
    S-->>C: MCP Response
```

| Component | Role |
|---|---|
| **abap-mcp-server** (this repository) | Python MCP server that runs on your computer and is started by the MCP client |
| [yaai](https://github.com/christianjianelli/yaai) | Base package, with the ICF service `/sap/yaai` and the REST handler |
| [yaai_mcp](https://github.com/christianjianelli/yaai_mcp) | REST endpoints, one class per tool area |
| [yaai_fc](https://github.com/christianjianelli/yaai_fc) | Classes that carry out the work in the SAP system |

## Available tools

There are no tools to delete objects. Delete them in the SAP system.

### ABAP code

| Object | Read | Search | Create | Update | Check | Activate |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Class | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Interface | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Program | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Include | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Function group | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Function module | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

### ABAP Dictionary and CDS

| Object | Read | Search | Create | Update | Translate | Activate |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Domain, including fixed values and value ranges | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Data element, with built-in type or domain | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Structure | ✓ | ✓ | ✓ | ✓ | | ✓ |
| Database table | ✓ | ✓ | ✓ | ✓ | | ✓ |
| Table type | ✓ | ✓ | ✓ | ✓ | | ✓ |
| CDS view | ✓ | ✓ | ✓ | ✓ | | ✓ |

### Messages

| Object | Read | Search | Create | Update | Translate |
|---|:-:|:-:|:-:|:-:|:-:|
| Message class | ✓ | ✓ | ✓ | ✓ | |
| Message | ✓ | | ✓ | ✓ | ✓ |

The description of a message class can only be changed if the logon language is its original language.

### Text elements

| Object | Read | Create | Update | Translate |
|---|:-:|:-:|:-:|:-:|
| Text symbol of a program | ✓ | ✓ | ✓ | ✓ |
| Selection text of a program | ✓ | | ✓ | ✓ |

Only programs in the customer namespaces `Z*` and `Y*` can be changed. SAP provides the selection texts when a field is added to the selection screen; set them with the update after activating the program. Texts from the ABAP Dictionary, program titles and list headings cannot be changed.

### Transactions

| Object | Read | Search | Create | Translate |
|---|:-:|:-:|:-:|:-:|
| Transaction (report or dialog) | ✓ | ✓ | ✓ | ✓ |
| Transaction (parameter or variant) | ✓ | ✓ | | ✓ |

Only transactions in the customer namespaces `Z*` and `Y*` can be created or translated. The program must exist and, for report transactions, be executable. The existence of the screen of a dialog transaction is not checked. For parameter and variant transactions, only the description and the type are shown, not the called transaction and its parameters. Object-oriented transactions are not supported.

### Runtime errors

| Object | Read | Search |
|---|:-:|:-:|
| Runtime error (short dump) | ✓ | ✓ |

Shows the runtime errors of the logon client, as in transaction `ST22`: error, exception, position, error analysis, correction hints, source code extract and call stack. The contents of the variables are not shown as a separate section, but the error texts can contain values. The access is controlled by `YAAI_MCP` only; the authorization for transaction `ST22` is not checked.

### ABAP Test Cockpit (ATC)

| Object | Run a check | Read the latest results |
|---|:-:|:-:|
| Transport request or task | ✓ | ✓ |

Checks all objects of a transport request or task, with the default check variant of the system or the one you choose. Errors and warnings are listed with their position, description, check and source code line (at most 200, errors first); information messages are only counted. Checks that could not be executed are reported. Only the results of checks started with these tools by the same SAP user are found.

A check can take several minutes. The server waits up to 10 minutes for it; if your MCP client has a shorter time limit for tools, increase it or read the results later.

### Where-used list

| Object | Search |
|---|:-:|
| Class or interface, or one of its components (method, attribute, constant, type, event) | ✓ |
| Program, include, function module | ✓ |
| Database table, structure, data element, domain, table type, CDS view | ✓ |
| Message class | ✓ |

Shows the objects that use an object, with the package, the method or other part, and the source code lines (default: at most 50 objects, maximum 500). Components must be declared in the class or interface itself, not inherited. Function groups are not supported; search for their function modules.

The search uses the where-used index of the SAP system. Dynamic usages are not found, and the index can be incomplete, especially for SAP standard code.

### Activation, versions, transports, SQL and user

| Area | What you can do |
|---|---|
| Mass activation | Activate a list of objects or all objects in a transport request, and list the supported object types |
| Version history | List the versions of an object, read any of them (source code, or the definition of a dictionary object as text) and compare two versions as a unified diff. Supports programs, includes, classes, interfaces, function modules, tables, structures, data elements, domains and table types |
| Transport requests | Create, read, search, change the description, release, find the current modifiable request of an object, and add the objects of a request or task to a transport of copies |
| SQL | SELECT, INSERT, UPDATE and DELETE on [whitelisted tables](#sql-tools-security) |
| Current user | Get the username configured for the SAP connection |

The parts of a class (sections, methods, local includes) and the technical settings of a database table have separate versions, as in the SAP version management.

## Getting started

### 1. Check the requirements

- An SAP development system with ABAP 7.52 or higher
- Python 3.10 or higher
- [uv](https://docs.astral.sh/uv/getting-started/installation/), to use the client examples as written. If you don't use uv, see [How the client starts the server](#prerequisite-how-the-client-starts-the-server)

### 2. Install the ABAP packages

Install the packages in the SAP system in this order:

1. [yaai](https://github.com/christianjianelli/yaai) - ABAP AI tools
2. [yaai_fc](https://github.com/christianjianelli/yaai_fc) - Function Calling Library
3. [yaai_mcp](https://github.com/christianjianelli/yaai_mcp) - MCP tools

Then [check the REST service](https://github.com/christianjianelli/yaai_mcp#3-check-the-rest-service) and give your SAP user the [authorization for the tools](#authorizations).

<a id="installation"></a>

### 3. Install the server

1. Clone the repository:

```bash
git clone https://github.com/christianjianelli/abap-mcp-server.git
cd abap-mcp-server
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

3. Install the Python dependencies:

```bash
pip install -r requirements.txt
```

### 4. Configure the SAP connection

Create a `.env` file in the project root and configure the connection to your ABAP backend:

```env
BASE_URL=https://vhcalnplci.dummy.nodomain:44300/sap/yaai/
SAP_USERNAME=<your-username>
SAP_PASSWORD=<your-password>
SAP_CLIENT=<your-client>
LOGON_LANGUAGE=<your-logon-language>
```

`BASE_URL` is used as the prefix for the individual MCP tool endpoints. Update the host (https://vhcalnplci.dummy.nodomain) and port (44300) to match your ABAP server.

`SAP_CLIENT` (for example `001`) and `LOGON_LANGUAGE` (for example `EN`) are optional. They are sent with every request as `sap-client` and `sap-language`. If a variable is missing or empty, its parameter is not sent and the SAP system determines the value.

### 5. Connect your MCP client

Follow the instructions for your client in [Configure your MCP client](#configure-your-mcp-client).

To test the connection, ask your assistant: "Read the domain `MANDT`."

## Configure your MCP client
 
The server runs over **stdio**: the MCP client starts `main.py` itself, so you don't run it by hand. Each client only needs to know the command that starts it.
 
### Prerequisite: how the client starts the server
 
The examples below use [uv](https://docs.astral.sh/uv/getting-started/installation/), which runs `main.py` with the `.venv` in the project folder:
 
```bash
uv --directory /path/to/abap-mcp-server run main.py
```
 
If you don't use uv, point the client straight at the Python of the virtual environment you created in [Install the server](#installation):
 
- macOS/Linux: `/path/to/abap-mcp-server/.venv/bin/python /path/to/abap-mcp-server/main.py`
- Windows: `D:\Python\abap-mcp-server\.venv\Scripts\python.exe D:\Python\abap-mcp-server\main.py`
 
Test the command once in a terminal before you add it to a client. If it starts and waits silently, it works (stop it with Ctrl+C).
 
### SAP credentials
 
The server reads `BASE_URL`, `SAP_USERNAME`, `SAP_PASSWORD`, `SAP_CLIENT` and `LOGON_LANGUAGE` from the `.env` file in the project folder, whatever folder the client starts it from, so you don't need to repeat them in the client configuration.
 
You can also pass them as environment variables from the client (shown below). Variables set by the client take precedence over `.env`. Don't put the password in a configuration file that is committed to Git (for example a project `.mcp.json` or `.codex/config.toml`).
 
### GitHub Copilot for Eclipse

Click on the Configure Tools button in the Copilot chat window or click on the Copilot menu -> Edit Preferences -> find the MCP Servers section.

<p>
  <img src="docs/images/github_copilot_eclipse_config_button.png" alt="Github Copilot Configure Tools button" width="300px">
</p>

Edit the MCP server JSON file as shown in the example below. Change the directory path in the args array to the folder on your computer where `main.py` file is located.

 ```json
{
  "servers": {
    "abap-mcp-server": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "--directory",
        "D:\\Python\\abap-mcp-server",
        "run",
        "main.py"
      ]
    }
  }
}
 ```

<p>
  <img src="docs/images/github_copilot_eclipse_config.png" alt="Github Copilot in Eclipse preferences" width="500px">
</p>

After completing the configuration, ask Copilot to list the tools it has access to

<p>
  <img src="docs/images/github_copilot_eclipse_mcp_tools_config_check.png" alt="Github Copilot MCP tools access check" width="400px">
</p>

or ask Copilot to use one of the tools

<p>
  <img src="docs/images/github_copilot_chat_domain_tools_use.png" alt="Github Copilot MCP tool use" width="400px">
</p>

<p>
  <img src="docs/images/github_copilot_chat_domain_tool_response.png" alt="Github Copilot MCP tool response" width="400px">
</p>
 
### Claude Code
 
Add the server with the `claude mcp add` command. Everything after `--` is the command that starts the server.
 
```bash
# Available in all your projects
claude mcp add --scope user abap-mcp-server -- uv --directory /path/to/abap-mcp-server run main.py
```
 
On Windows:
 
```powershell
claude mcp add --scope user abap-mcp-server -- uv --directory D:\Python\abap-mcp-server run main.py
```
 
Scopes:
 
| Scope | Where it is stored | Who gets it |
|-------|--------------------|-------------|
| `local` (default) | `~/.claude.json`, under the current project | Only you, only in this project |
| `user` | `~/.claude.json` | Only you, in every project |
| `project` | `.mcp.json` in the project root | Everyone who clones the project |
 
To share the server with your team through the project, create `.mcp.json` in the project root:
 
```json
{
  "mcpServers": {
    "abap-mcp-server": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "/path/to/abap-mcp-server", "run", "main.py"]
    }
  }
}
```
 
Optional: pass the connection settings from Claude Code instead of `.env`:
 
```bash
claude mcp add --scope user \
  --env BASE_URL=https://vhcalnplci.dummy.nodomain:44300/sap/yaai/ \
  --env SAP_USERNAME=<your-username> \
  --env SAP_PASSWORD=<your-password> \
  abap-mcp-server -- uv --directory /path/to/abap-mcp-server run main.py
```
 
Check the connection:
 
```bash
claude mcp list
```
 
or type `/mcp` inside a Claude Code session. `abap-mcp-server` should be listed as connected, with its tools.
 
Claude Code asks for permission the first time each tool is used. You can allow read tools permanently, but consider keeping the approval prompt for tools that change the system (create/update objects, SQL INSERT/UPDATE/DELETE, transport release).
 
### Codex
 
Add the server with the `codex mcp add` command:
 
```bash
codex mcp add abap-mcp-server -- uv --directory /path/to/abap-mcp-server run main.py
```
 
Or edit `~/.codex/config.toml` directly (or `.codex/config.toml` in a trusted project). This file is shared by the Codex CLI, the IDE extension and the ChatGPT desktop app.
 
```toml
[mcp_servers.abap-mcp-server]
command = "uv"
args = ["--directory", "/path/to/abap-mcp-server", "run", "main.py"]
# SAP calls such as mass activation can take a while
tool_timeout_sec = 120
startup_timeout_sec = 30
 
# Optional: instead of .env
# [mcp_servers.abap-mcp-server.env]
# BASE_URL = "https://vhcalnplci.dummy.nodomain:44300/sap/yaai/"
# SAP_USERNAME = "<your-username>"
# SAP_PASSWORD = "<your-password>"
```
 
On Windows, write paths in TOML with single quotes so backslashes are taken literally:
 
```toml
args = ["--directory", 'D:\Python\abap-mcp-server', "run", "main.py"]
```
 
Check the connection:
 
```bash
codex mcp list
```
 
or type `/mcp` inside the Codex TUI. Restart Codex after editing `config.toml`.

## Security

- **Use development systems only.** Never transport the ABAP packages to a production system.
- **Use a user with limited authorizations.** All requests run with the SAP user configured in `SAP_USERNAME`.
- **Protect the password.** It is stored in plain text in `.env`. Don't commit it to Git.
- **Use a trusted network.** The server does not verify the TLS certificate of the SAP system.
- **Keep approval prompts on.** Let your MCP client ask before it runs tools that change the system, especially SQL changes and transport releases.

### Authorizations

Every tool that calls the SAP system requires an authorization for the authorization object `YAAI_MCP`. The check is done centrally in class `YCL_AAI_REST_HANDLER`, for the SAP user configured in `SAP_USERNAME`.

The object has only the field `ACTVT` (activity). The authorization is valid for all tools, it cannot be restricted to single tools:

| Activity | Description | Operations |
|----------|-------------|------------|
| `01` | Create | Create objects, messages and transport requests, run ATC checks, SQL INSERT |
| `02` | Change | Update, translate and activate objects, change and release transport requests, SQL UPDATE and DELETE |
| `03` | Display | Read and search, where-used list, syntax check, ATC results, version history, SQL queries |

Add the object to a role in transaction `PFCG`, generate the profile and assign the role to the user. A user with activity `03` only has read-only access. Without the required activity, the tools return the error 403.

This check does not replace the standard SAP authorizations (e.g. `S_DEVELOP` and `S_TRANSPRT`), which the user still needs. The SQL tools additionally require the whitelists described below.

### SQL tools security

The SQL tools never accept raw SQL text. Conditions and values are sent as structured data, validated against the ABAP Dictionary and escaped in the SAP system.

A table can only be accessed if it is on the whitelist of the operation. The whitelists are selection options (type `S`) in table `TVARVC` (transaction `STVARV`):

- `YAAI_MCP_SQL_READ_WHITELIST`
- `YAAI_MCP_SQL_INSERT_WHITELIST`
- `YAAI_MCP_SQL_UPDATE_WHITELIST`
- `YAAI_MCP_SQL_DELETE_WHITELIST`

The entries are evaluated as an ABAP range:

| Sign | Option | Low | High | Effect |
|------|--------|-----|------|--------|
| `I` | `EQ` | `SFLIGHT` | | Allows a single table |
| `I` | `CP` | `Z*` | | Allows all tables that match the pattern |
| `I` | `BT` | `ZA` | `ZC` | Allows all names from `ZA` to `ZC` in alphabetical order (`ZC_ORDERS` is not included) |
| `E` | `EQ` | `USR02` | | Excludes a table, even if another entry allows it |

Wildcards require the option `CP`. With `EQ`, `Z*` is taken literally. If a whitelist does not exist or has no entry with sign `I`, access is denied.

Changes to `TVARVC` itself are always rejected.

Limits: a query returns at most 1000 records (default 100). UPDATE and DELETE require at least one condition and change at most 100 records per call.

## Troubleshooting

- **Server does not start / shows as failed**: run the start command manually in a terminal. Most errors are a wrong path, uv not on the `PATH`, or dependencies not installed in `.venv`.
- **`TypeError` about `NoneType` and `str` at startup**: `BASE_URL` is missing. Check `.env` or the environment variables.
- **HTTP 401**: wrong SAP user or password.
- **HTTP 403 with "No authorization for the ABAP MCP tools"**: the SAP user has no authorization for object `YAAI_MCP` with the activity shown in the message. See [Authorizations](#authorizations).
- **Other HTTP 403/404**: the ICF service under `BASE_URL` is not active or the path is wrong (check transaction `SICF`). The SQL tools also return 403 if the table is not on the whitelist.
- **Timeouts**: increase the client's tool timeout (Codex: `tool_timeout_sec`). The server itself waits up to 60 seconds for the SAP system.

## Help and feedback

Found a bug, have a question or want to suggest an improvement? Please open a [GitHub issue](https://github.com/christianjianelli/abap-mcp-server/issues). Describe what you were trying to do and what happened instead.

See the [changelog](changelog.txt) for recent changes.

## License

Released under the [MIT License](LICENSE). The software is provided "as is", without warranty of any kind.
