> built 2026-12-25 20:27 UTC from fbe8c4e (main) · ayn 0.0.14. Details: build_info.json

# index.html.md

# AYN - Agents You Need

**The meta-framework for AI agent interoperability**

Think “pip + Docker Hub + Postman” for AI agents.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## 🎯 Vision

AYN solves the agent discovery and integration problem by providing:

1. **Unified Search** across GitHub, HuggingFace, and awesome lists
2. **Standard Controller Interface** for invoking any agent
3. **HTTP/REST Export** via FastAPI and LangServe
4. **MCP Support** for Model Context Protocol integration
5. **Custom Actions** for ChatGPT and Claude

> **Status: early.** The registry, the controller interface and the FastAPI/ChatGPT exports work. The MCP export builds a data model (`MCPServer`) that serves real MCP through `server.to_fastmcp()` (tools only, schemas advertised as given and not validated; `pip install 'ayn[mcp]'`, built with `py2mcp`; `.run()` for stdio); its `to_json_rpc_handler()` is only a dict-to-dict handler for four methods (no `initialize`, no transport). **The GitHub, Hugging Face and awesome-list searchers are not implemented** (they raise `NotImplementedError`, and `AgentRegistry.search` warns and skips them), and **the CrewAI/LangChain/AutoGen controllers are placeholders** that echo their input like the generic controller. See the roadmap below. Today `registry.search` finds agents you registered yourself.

## 🚀 Quick Start

```python
from ayn import (
    AgentFramework,
    AgentMetadata,
    AgentRegistry,
    BaseAgentController,
    export_agent_full_stack,
)

# 1. Register an agent, then search (searchers=[]: only your own, kept in ~/.ayn/registry)
registry = AgentRegistry(searchers=[])
registry["data-prep"] = AgentMetadata(
    name="data-prep",
    description="Data preparation agent",
    framework=AgentFramework.CUSTOM,
)
results = registry.search("data preparation")

# 2. Create controller
controller = BaseAgentController.from_metadata(results[0])

# 3. Use the agent
result = controller.invoke({"data": [1, 2, 3]})

# 4. Export with all integrations (needs `pip install 'ayn[fastapi]'`)
artifacts = export_agent_full_stack(
    controller, results[0], export_fastapi=True, export_mcp=True, export_chatgpt=True
)
```

## 📦 Installation

```bash
# Basic installation
pip install ayn

# With FastAPI support
pip install ayn[fastapi]

# With LangServe support
pip install ayn[langserve]

# Full installation
pip install ayn[all]
```

## 📚 Documentation

- **[Getting Started]()** - Quick introduction and setup
- **[README]()** - Complete documentation
- **[API Reference]()** - Detailed API documentation
- **[Quick Reference]()** - Common patterns and snippets
- **[Implementation Roadmap]()** - Future development plans

## 🏗️ Architecture

```default
┌─────────────────────────────────────────────────────────────┐
│                      AYN Framework                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Search     │  │  Controller  │  │    Export    │    │
│  │   Registry   │  │  Interface   │  │    Layer     │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│         │                  │                  │            │
│  ┌──────▼──────┐  ┌────────▼────────┐  ┌─────▼─────┐    │
│  │  GitHub     │  │  BaseAgent      │  │  FastAPI  │    │
│  │  HuggingFace│  │  Controller     │  │  LangServe│    │
│  │  AwesomeLists│ └─────────────────┘  └───────────┘    │
│  └─────────────┘                                          │
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  MCP Layer   │  │   Actions    │  │  Frameworks  │    │
│  │  Tools       │  │   ChatGPT    │  │  CrewAI      │    │
│  │  Resources   │  │   Claude     │  │  LangChain   │    │
│  │  Prompts     │  │   Gemini     │  │  AutoGen     │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## 🎓 Examples

See the [examples/]() directory for complete working examples:

- **[basic_usage.py]()** - Basic registry and controller usage
- **[fastapi_deployment.py]()** - Deploy as HTTP API
- **[mcp_integration.py]()** - MCP protocol integration
- **[tutorial.py]()** - Comprehensive tutorial

## 🗺️ Roadmap

### Phase 1: Core ✅ (Complete)

- ✅ Agent metadata and registry
- ✅ Standard controller interface
- ✅ FastAPI export
- ✅ MCP server support (tools, over stdio or HTTP, through `to_fastmcp()`)
- ✅ ChatGPT/Claude actions

### Phase 2: Search (In Progress)

- ⏳ GitHub API integration
- ⏳ HuggingFace search
- ⏳ Awesome list parsing
- ⏳ Caching and indexing

### Phase 3: Installation (TODO)

- ⬜ Dependency management (uv/pipx)
- ⬜ Docker support
- ⬜ Environment isolation
- ⬜ Version management

### Phase 4: Frameworks (TODO)

- ⬜ CrewAI integration
- ⬜ LangChain/LangGraph integration
- ⬜ AutoGen integration
- ⬜ SmolAgents integration

See [AYN_IMPLEMENTATION_ROADMAP.md]() for detailed plans.

## 🤝 Contributing

Contributions welcome! Key areas:

1. **Searchers**: Implement real API integrations
2. **Controllers**: Add framework-specific controllers
3. **Export**: Additional export formats
4. **Tools**: MCP tools and resources
5. **Documentation**: Examples and guides

## 📄 License

MIT License - see [LICENSE]() file

## 🙏 Acknowledgments

Built on top of:

- **FastAPI** for HTTP APIs
- **LangServe** for LangChain integration
- **Model Context Protocol** (Anthropic)

---

**AYN** - Making AI agents discoverable, interoperable, and deployable. 🚀


# api.html.md

# API reference

| [`ayn`](_autosummary/ayn.html.md#module-ayn)   | ayn - Agents You Need   |
|-------------------------------------------------------------------|-------------------------|


# _autosummary/ayn.html.md

# ayn

ayn - Agents You Need

A meta-framework for discovering, installing, and integrating reusable AI agents.
Acts as the ‘pip + Docker Hub + Postman’ for AI agents.

Core Features:

1. Search & Discovery: Find agents across GitHub, HuggingFace, awesome lists
2. Standard Controller Interface: Parametrizable agent controllers with action methods
3. HTTP/REST Export: FastAPI and LangServe wrappers
4. MCP Support: Model Context Protocol server integration
5. Custom Actions: ChatGPT and Claude action generation

Architecture:

- Search layer: Unified registry across multiple sources
- Controller protocol: Standard interface for invoking agents
- Export layer: HTTP/REST service generation
- MCP layer: Tools, resources, and prompts
- Actions: OpenAPI specs for ChatGPT/Claude

### Example

```pycon
>>> from ayn import AgentRegistry, BaseAgentController
>>> registry = AgentRegistry()
>>> registry['data-prep'] = metadata  # an AgentMetadata
>>> results = registry.search('data-prep')
>>> agent = BaseAgentController.from_metadata(results[0])
>>> result = agent.invoke(input_data)
```

### Functions

| [`export_as_fastapi`](_autosummary/ayn.html.md#ayn.export_as_fastapi)(controller[, metadata, ...])     | Export agent controller as FastAPI service                            |
|-----------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|
| [`export_as_langserve`](_autosummary/ayn.html.md#ayn.export_as_langserve)(controller[, metadata])        | Export agent as LangServe compatible service                          |
| [`controller_to_mcp_server`](_autosummary/ayn.html.md#ayn.controller_to_mcp_server)(controller, metadata, \*) | Convert an agent controller to MCP server                             |
| [`generate_chatgpt_action`](_autosummary/ayn.html.md#ayn.generate_chatgpt_action)(controller, ...)           | Generate ChatGPT custom action configuration                          |
| [`generate_claude_mcp_config`](_autosummary/ayn.html.md#ayn.generate_claude_mcp_config)(mcp_server[, ...])      | Generate the `mcpServers` entry that connects Claude to an MCP server |
| [`create_agent_from_registry`](_autosummary/ayn.html.md#ayn.create_agent_from_registry)(registry, query)        | Search registry and create agent controller                           |
| [`export_agent_full_stack`](_autosummary/ayn.html.md#ayn.export_agent_full_stack)(controller, metadata, \*)  | Export agent with all integrations                                    |

### Classes

| [`AgentFramework`](_autosummary/ayn.html.md#ayn.AgentFramework)(\*values)                        | Supported agent frameworks                         |
|--------------------------------------------------------------------------------------------------|----------------------------------------------------|
| [`AgentModality`](_autosummary/ayn.html.md#ayn.AgentModality)(\*values)                         | Agent modalities                                   |
| [`AgentMetadata`](_autosummary/ayn.html.md#ayn.AgentMetadata)(name, description, framework)     | Metadata for an agent                              |
| [`ControllerConfig`](_autosummary/ayn.html.md#ayn.ControllerConfig)([model, temperature, ...])     | Configuration for agent controllers                |
| [`AgentSearcher`](_autosummary/ayn.html.md#ayn.AgentSearcher)(\*args, \*\*kwargs)               | Protocol for agent search implementations          |
| [`GitHubAgentSearcher`](_autosummary/ayn.html.md#ayn.GitHubAgentSearcher)([github_token])             | Search for agents in GitHub repositories           |
| [`HuggingFaceAgentSearcher`](_autosummary/ayn.html.md#ayn.HuggingFaceAgentSearcher)([hf_token])            | Search for agents on Hugging Face                  |
| [`AwesomeListSearcher`](_autosummary/ayn.html.md#ayn.AwesomeListSearcher)()                           | Parse and search awesome lists for agents          |
| [`AgentRegistry`](_autosummary/ayn.html.md#ayn.AgentRegistry)([searchers, cache_dir])           | Unified registry for searching and managing agents |
| [`AgentController`](_autosummary/ayn.html.md#ayn.AgentController)(\*args, \*\*kwargs)             | Standard protocol for agent controllers            |
| [`BaseAgentController`](_autosummary/ayn.html.md#ayn.BaseAgentController)(config)                     | Base class for agent controllers                   |
| [`GenericController`](_autosummary/ayn.html.md#ayn.GenericController)(metadata, config)             | Generic controller for custom agents               |
| [`CrewAIController`](_autosummary/ayn.html.md#ayn.CrewAIController)(metadata, config)              | Controller for CrewAI agents                       |
| [`LangChainController`](_autosummary/ayn.html.md#ayn.LangChainController)(metadata, config)           | Controller for LangChain agents                    |
| [`AutoGenController`](_autosummary/ayn.html.md#ayn.AutoGenController)(metadata, config)             | Controller for AutoGen agents                      |
| [`MCPTool`](_autosummary/ayn.html.md#ayn.MCPTool)(name, description, input_schema[, ...]) | MCP tool definition                                |
| [`MCPResource`](_autosummary/ayn.html.md#ayn.MCPResource)(uri, name[, mimeType, description]) | MCP resource definition                            |
| [`MCPPrompt`](_autosummary/ayn.html.md#ayn.MCPPrompt)(name, description[, arguments])       | MCP prompt template                                |
| [`MCPServer`](_autosummary/ayn.html.md#ayn.MCPServer)(name[, version, controller])          | MCP Server implementation                          |

### *class* ayn.AgentController(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Standard protocol for agent controllers

Controllers provide a uniform interface for invoking agents regardless
of their underlying framework.

### Example

```pycon
>>> class MyController:
...     def __init__(self, config):
...         self.config = config
...     def invoke(self, input_data, **kwargs):
...         return f"Processed: {input_data}"
>>> controller = MyController({'model': 'gpt-4'})
>>> controller.invoke('test')
'Processed: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Invoke the agent asynchronously

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### invoke(input_data, \*\*kwargs)

Invoke the agent synchronously

* **Parameters:**
  * **input_data** ([`Any`](https://docs.python.org/3/library/typing.html#typing.Any)) – Input data for the agent
  * **\*\*kwargs** – Additional parameters
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  Agent output

#### stream(input_data, \*\*kwargs)

Stream agent outputs

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* ayn.AgentFramework(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Supported agent frameworks

### *class* ayn.AgentMetadata(name, description, framework, source='', tags=list(), modality=AgentModality.TEXT, version='0.1.0', author='', license='', dependencies=list(), capabilities=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Metadata for an agent

### Example

```pycon
>>> meta = AgentMetadata(
...     name="data-prep-agent",
...     description="Prepares data for visualization",
...     framework=AgentFramework.CREWAI
... )
>>> meta.name
'data-prep-agent'
```

#### *classmethod* from_dict(data)

Create from dictionary

* **Return type:**
  [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)

#### to_dict()

Convert to dictionary

### Example

```pycon
>>> meta = AgentMetadata(name="test", description="test agent", framework=AgentFramework.CREWAI)
>>> d = meta.to_dict()
>>> d['name']
'test'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.AgentModality(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Agent modalities

### *class* ayn.AgentRegistry(searchers=None, cache_dir=None)

Bases: [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

Unified registry for searching and managing agents

Aggregates results from multiple sources and provides a dict-like interface.

Pass `searchers=[]` for a local-only registry, and a `cache_dir` to keep the
cache out of `~/.ayn/registry`.

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add a local agent
>>> from ayn.core import AgentMetadata, AgentFramework
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> registry['test'] = meta
>>> registry['test'].name
'test'
>>> 'test' in registry
True
```

#### search(query, `*`, limit=20, source=None, \*\*filters)

Search across all sources

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Max results
  * **source** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – Specific source to search (github, huggingface, awesome)
  * **\*\*filters** – Additional filters
* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  List of agent metadata

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add some test data
>>> from ayn.core import AgentMetadata, AgentFramework
>>> registry['agent1'] = AgentMetadata(
...     name="agent1", description="test agent",
...     framework=AgentFramework.CREWAI, tags=['data']
... )
>>> results = registry.search('agent')
>>> len(results) >= 1
True
```

### *class* ayn.AgentSearcher(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Protocol for agent search implementations

#### search(query, `*`, limit=20, \*\*filters)

Search for agents

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query string
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Maximum results to return
  * **\*\*filters** – Additional filters (framework, tags, etc.)
* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  Iterable of agent metadata

### *class* ayn.AutoGenController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for AutoGen agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.html.md#ayn.GenericController)
(it echoes its input) and does not run an AutoGen agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.AwesomeListSearcher

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse and search awesome lists for agents

### Example

```pycon
>>> searcher = AwesomeListSearcher()
>>> results = searcher.search('autogen')
```

#### search(query, `*`, limit=20, \*\*filters)

Search awesome lists

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.BaseAgentController(config)

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Base class for agent controllers

Provides common functionality and enforces the controller protocol.

### Example

```pycon
>>> class SimpleController(BaseAgentController):
...     def invoke(self, input_data, **kwargs):
...         return f"Result: {input_data}"
>>> controller = SimpleController(ControllerConfig())
>>> controller.invoke('test')
'Result: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Default async implementation wraps synchronous invoke

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### *classmethod* from_metadata(metadata, config=None)

Factory method to create controller from metadata

* **Return type:**
  [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

#### *abstractmethod* invoke(input_data, \*\*kwargs)

Invoke the agent - must be implemented by subclasses

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### stream(input_data, \*\*kwargs)

Default streaming yields single result

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* ayn.ControllerConfig(model='gpt-4', temperature=0.7, max_tokens=1000, timeout=60, retry_count=3, api_key=None, additional_params=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Configuration for agent controllers

### Example

```pycon
>>> config = ControllerConfig(
...     model="gpt-4",
...     temperature=0.7,
...     max_tokens=1000
... )
>>> config.model
'gpt-4'
```

#### to_dict()

Convert to dictionary

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.CrewAIController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for CrewAI agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.html.md#ayn.GenericController)
(it echoes its input) and does not run a CrewAI agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.GenericController(metadata, config)

Bases: [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

Generic controller for custom agents

### Example

```pycon
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> result = controller.invoke({'input': 'test'})
```

#### invoke(input_data, \*\*kwargs)

Generic invoke - subclasses override for specific behavior

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

### *class* ayn.GitHubAgentSearcher(github_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents in GitHub repositories

### Example

```pycon
>>> searcher = GitHubAgentSearcher()
>>> results = searcher.search('crewai agent')
```

#### search(query, `*`, limit=20, \*\*filters)

Search GitHub for agent repos (not implemented: raises `NotImplementedError`)

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.HuggingFaceAgentSearcher(hf_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents on Hugging Face

Uses the Hugging Face MCP tool if available.

### Example

```pycon
>>> searcher = HuggingFaceAgentSearcher()
>>> results = searcher.search('code generation')
```

#### search(query, `*`, limit=20, \*\*filters)

Search Hugging Face for agents

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.LangChainController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for LangChain agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.html.md#ayn.GenericController)
(it echoes its input) and does not run a LangChain agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.MCPPrompt(name, description, arguments=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP prompt template

### Example

```pycon
>>> prompt = MCPPrompt(
...     name="summarize",
...     description="Summarize text",
...     arguments=[{"name": "text", "description": "Text to summarize", "required": True}]
... )
>>> prompt.name
'summarize'
```

#### to_dict()

Convert to MCP prompt format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.MCPResource(uri, name, mimeType='text/plain', description='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP resource definition

### Example

```pycon
>>> resource = MCPResource(
...     uri="file:///data.csv",
...     name="Dataset",
...     mimeType="text/csv"
... )
>>> resource.name
'Dataset'
```

#### to_dict()

Convert to MCP resource format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.MCPServer(name, version='1.0.0', controller=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP Server implementation

Exposes agent capabilities via Model Context Protocol.

### Example

```pycon
>>> server = MCPServer(name="test-server")
>>> tool = MCPTool(
...     name="greet",
...     description="Greet user",
...     input_schema={"type": "object", "properties": {}}
... )
>>> server.add_tool(tool)
>>> len(server.tools)
1
```

#### add_prompt(prompt)

Add a prompt to the server

#### add_resource(resource)

Add a resource to the server

#### add_tool(tool)

Add a tool to the server

### Example

```pycon
>>> server = MCPServer("test")
>>> tool = MCPTool("test", "test tool", {})
>>> server.add_tool(tool)
>>> server.tools[0].name
'test'
```

#### handle_call_tool(tool_name, arguments)

Handle tools/call request.

Synchronous: an `async def` handler runs to completion on a fresh event loop (in a
worker thread when this is called from inside a running loop), so it cannot share
that loop’s resources. To serve async handlers on one loop, use [`to_fastmcp()`](_autosummary/ayn.html.md#ayn.MCPServer.to_fastmcp).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_prompts()

Handle prompts/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_resources()

Handle resources/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_tools()

Handle tools/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### to_fastmcp(\*\*kwargs)

A real MCP server (FastMCP, built through `py2mcp`) serving this server’s tools.

Unlike [`to_json_rpc_handler()`](_autosummary/ayn.html.md#ayn.MCPServer.to_json_rpc_handler) (a dict-to-dict function that answers four
methods and speaks no transport), the result completes the MCP handshake and runs
over stdio (`server.to_fastmcp().run()`) or HTTP (`.run(transport="http", host=..., port=...)`). Needs
the `mcp` extra (`pip install 'ayn[mcp]'`). Only tools are served: a
[`MCPResource`](_autosummary/ayn.html.md#ayn.MCPResource) or [`MCPPrompt`](_autosummary/ayn.html.md#ayn.MCPPrompt) carries no content to hand out. Each
tool advertises its `input_schema` unchanged and is not validated against it
(the handler gets what the client sent). The tools are those added when this is called.
`kwargs` go to `py2mcp.mk_mcp_server` (`name` defaults to the server’s own;
`version` is not carried over; `input_trans` and `annotations` act on functions,
so they are refused).

```pycon
>>> server = MCPServer("demo")
>>> server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
>>> mcp = server.to_fastmcp()
```

#### to_json_rpc_handler()

Create a dict-to-dict JSON-RPC handler for four MCP methods

It answers `tools/list`, `resources/list`, `prompts/list` and `tools/call`
and nothing else (not `initialize`), and has no transport: an MCP client cannot
connect to it. For a server a client can connect to, use [`to_fastmcp()`](_autosummary/ayn.html.md#ayn.MCPServer.to_fastmcp).

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/typing.html#typing.Callable)
* **Returns:**
  Handler function that processes JSON-RPC requests

### *class* ayn.MCPTool(name, description, input_schema, handler=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP tool definition

### Example

```pycon
>>> tool = MCPTool(
...     name="search",
...     description="Search for information",
...     input_schema={"type": "object", "properties": {"query": {"type": "string"}}}
... )
>>> tool.name
'search'
```

#### to_dict()

Convert to MCP tool format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ayn.controller_to_mcp_server(controller, metadata, `*`, tools=None, resources=None, prompts=None)

Convert an agent controller to MCP server

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional tools to expose
  * **resources** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPResource`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPResource)]]) – Optional resources to expose
  * **prompts** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPPrompt`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPPrompt)]]) – Optional prompts to expose
* **Return type:**
  [`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)
* **Returns:**
  MCP server instance

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> server = controller_to_mcp_server(controller, meta)
>>> server.name
'test'
```

### ayn.create_agent_from_registry(registry, query, config=None)

Search registry and create agent controller

* **Parameters:**
  * **registry** ([`AgentRegistry`](_autosummary/ayn.registry.base.html.md#ayn.registry.base.AgentRegistry)) – Agent registry
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query
  * **config** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`ControllerConfig`](_autosummary/ayn.core.config.html.md#ayn.core.config.ControllerConfig)]) – Optional controller config
* **Return type:**
  [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)
* **Returns:**
  Agent controller

### Example

```pycon
>>> from ayn import AgentRegistry
>>> from ayn.core import AgentMetadata, AgentFramework
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> meta = AgentMetadata(name="test-agent", description="test", framework=AgentFramework.CUSTOM)
>>> registry['test-agent'] = meta
>>> controller = create_agent_from_registry(registry, 'test')
>>> isinstance(controller, BaseAgentController)
True
```

### ayn.export_agent_full_stack(controller, metadata, `*`, api_host='0.0.0.0', api_port=8000, export_fastapi=True, export_mcp=True, export_chatgpt=True, mcp_tools=None, api_url=None, mcp_url=None)

Export agent with all integrations

Nothing is started. Run the app with `uvicorn`, and the MCP server, which is not
part of the app, on the next port:
`artifacts["mcp_server"].to_fastmcp().run(transport="http", host=api_host, port=api_port + 1)`.

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **api_host** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Host the API binds to
  * **api_port** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Port the API binds to
  * **export_fastapi** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to export as FastAPI
  * **export_mcp** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to export as MCP server
  * **export_chatgpt** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to generate ChatGPT action
  * **mcp_tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional MCP tools
  * **api_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – Base URL at which clients reach the API (default: this machine, at
    `api_port`). ChatGPT calls it from outside: give it a public https URL
  * **mcp_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL at which Claude reaches the MCP server, with or without its
    `/mcp` (default: this machine, at the port after `api_port`)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Dict with export artifacts

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> artifacts = export_agent_full_stack(
...     controller, meta,
...     export_fastapi=False, export_mcp=False, export_chatgpt=True
... )
>>> artifacts['chatgpt_action']['schema']['servers']
[{'url': 'http://localhost:8000'}]
```

### ayn.export_as_fastapi(controller, metadata=None, host='0.0.0.0', port=8000)

Export agent controller as FastAPI service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
  * **host** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Host to bind to
  * **port** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Port to bind to

### Example

```pycon
>>> # This would start a server - doctest: +SKIP
>>> controller = GenericController(...)
>>> export_as_fastapi(controller, port=8080)
```

### ayn.export_as_langserve(controller, metadata=None)

Export agent as LangServe compatible service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  A FastAPI app with LangServe’s routes (invoke, batch, stream…) under `/agent`

### Example

```pycon
>>> # Requires langserve - doctest: +SKIP
>>> controller = GenericController(...)
>>> app = export_as_langserve(controller)
```

### ayn.generate_chatgpt_action(controller, metadata, api_url)

Generate ChatGPT custom action configuration

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **api_url** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Base URL for the API
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  ChatGPT action configuration

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> action = generate_chatgpt_action(controller, meta, "https://api.example.com")
>>> action['schema']['info']['title']
'test'
```

### ayn.generate_claude_mcp_config(mcp_server, server_url=None, transport='http', `*`, script=None)

Generate the `mcpServers` entry that connects Claude to an MCP server

Nothing is started here. With `"http"` or `"sse"`, run the server yourself, at
`server_url`: `mcp_server.to_fastmcp().run(transport="http", host=..., port=...)`.
With `"stdio"` Claude starts `script`, a Python file of yours that ends with
`mcp_server.to_fastmcp().run()`.

Claude Code (`.mcp.json`) takes both forms. Claude Desktop’s configuration file
takes the stdio form only; a remote server is added there as a connector.

* **Parameters:**
  * **mcp_server** ([`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)) – MCP server instance
  * **server_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL where the MCP server runs (http, sse), with or without the
    path it listens at (`/mcp`, `/sse`)
  * **transport** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Transport type (http, sse, stdio)
  * **script** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`PathLike`](https://docs.python.org/3/library/os.html#os.PathLike), [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Path of the script that runs the server (stdio)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Claude MCP config

### Example

```pycon
>>> from ayn.mcp import MCPServer
>>> server = MCPServer("test")
>>> config = generate_claude_mcp_config(server, "http://localhost:8000")
>>> config['mcpServers']['test']['url']
'http://localhost:8000/mcp'
>>> config = generate_claude_mcp_config(server, transport="stdio", script="serve.py")
>>> sorted(config['mcpServers']['test'])
['args', 'command', 'type']
```

### Modules

| [`actions`](_autosummary/ayn.actions.html.md#module-ayn.actions)         | Custom actions for ChatGPT and Claude.      |
|-------------------------------------------------------------------------------------|---------------------------------------------|
| [`controllers`](_autosummary/ayn.controllers.html.md#module-ayn.controllers) | Agent controllers for invoking agents.      |
| [`core`](_autosummary/ayn.core.html.md#module-ayn.core)               | Core data models and configuration for AYN. |
| [`export`](_autosummary/ayn.export.html.md#module-ayn.export)           | Export agents as HTTP/REST services.        |
| [`mcp`](_autosummary/ayn.mcp.html.md#module-ayn.mcp)                 | Model Context Protocol support.             |
| [`registry`](_autosummary/ayn.registry.html.md#module-ayn.registry)       | Agent registry and search functionality.    |
| [`utils`](_autosummary/ayn.utils.html.md#module-ayn.utils)             | Convenience utility functions.              |


# _autosummary/ayn.actions.html.md

# ayn.actions

Custom actions for ChatGPT and Claude.

### Functions

| [`generate_chatgpt_action`](_autosummary/ayn.actions.html.md#ayn.actions.generate_chatgpt_action)(controller, ...)      | Generate ChatGPT custom action configuration                          |
|------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------|
| [`generate_claude_mcp_config`](_autosummary/ayn.actions.html.md#ayn.actions.generate_claude_mcp_config)(mcp_server[, ...]) | Generate the `mcpServers` entry that connects Claude to an MCP server |

### ayn.actions.generate_chatgpt_action(controller, metadata, api_url)

Generate ChatGPT custom action configuration

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **api_url** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Base URL for the API
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  ChatGPT action configuration

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> action = generate_chatgpt_action(controller, meta, "https://api.example.com")
>>> action['schema']['info']['title']
'test'
```

### ayn.actions.generate_claude_mcp_config(mcp_server, server_url=None, transport='http', `*`, script=None)

Generate the `mcpServers` entry that connects Claude to an MCP server

Nothing is started here. With `"http"` or `"sse"`, run the server yourself, at
`server_url`: `mcp_server.to_fastmcp().run(transport="http", host=..., port=...)`.
With `"stdio"` Claude starts `script`, a Python file of yours that ends with
`mcp_server.to_fastmcp().run()`.

Claude Code (`.mcp.json`) takes both forms. Claude Desktop’s configuration file
takes the stdio form only; a remote server is added there as a connector.

* **Parameters:**
  * **mcp_server** ([`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)) – MCP server instance
  * **server_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL where the MCP server runs (http, sse), with or without the
    path it listens at (`/mcp`, `/sse`)
  * **transport** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Transport type (http, sse, stdio)
  * **script** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`PathLike`](https://docs.python.org/3/library/os.html#os.PathLike), [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Path of the script that runs the server (stdio)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Claude MCP config

### Example

```pycon
>>> from ayn.mcp import MCPServer
>>> server = MCPServer("test")
>>> config = generate_claude_mcp_config(server, "http://localhost:8000")
>>> config['mcpServers']['test']['url']
'http://localhost:8000/mcp'
>>> config = generate_claude_mcp_config(server, transport="stdio", script="serve.py")
>>> sorted(config['mcpServers']['test'])
['args', 'command', 'type']
```

### Modules

| [`chatgpt`](_autosummary/ayn.actions.chatgpt.html.md#module-ayn.actions.chatgpt)   | ChatGPT custom action generation.                                      |
|---------------------------------------------------------------------------------------|------------------------------------------------------------------------|
| [`claude`](_autosummary/ayn.actions.claude.html.md#module-ayn.actions.claude)     | MCP configuration generation for Claude (Claude Desktop, Claude Code). |


# _autosummary/ayn.actions.chatgpt.html.md

# ayn.actions.chatgpt

ChatGPT custom action generation.

### Functions

| [`generate_chatgpt_action`](_autosummary/ayn.actions.chatgpt.html.md#ayn.actions.chatgpt.generate_chatgpt_action)(controller, ...)   | Generate ChatGPT custom action configuration   |
|---------------------------------------------------------------------------------------------|------------------------------------------------|

### ayn.actions.chatgpt.generate_chatgpt_action(controller, metadata, api_url)

Generate ChatGPT custom action configuration

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **api_url** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Base URL for the API
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  ChatGPT action configuration

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> action = generate_chatgpt_action(controller, meta, "https://api.example.com")
>>> action['schema']['info']['title']
'test'
```


# _autosummary/ayn.actions.claude.html.md

# ayn.actions.claude

MCP configuration generation for Claude (Claude Desktop, Claude Code).

### Functions

| [`generate_claude_mcp_config`](_autosummary/ayn.actions.claude.html.md#ayn.actions.claude.generate_claude_mcp_config)(mcp_server[, ...])   | Generate the `mcpServers` entry that connects Claude to an MCP server   |
|--------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------|

### ayn.actions.claude.generate_claude_mcp_config(mcp_server, server_url=None, transport='http', `*`, script=None)

Generate the `mcpServers` entry that connects Claude to an MCP server

Nothing is started here. With `"http"` or `"sse"`, run the server yourself, at
`server_url`: `mcp_server.to_fastmcp().run(transport="http", host=..., port=...)`.
With `"stdio"` Claude starts `script`, a Python file of yours that ends with
`mcp_server.to_fastmcp().run()`.

Claude Code (`.mcp.json`) takes both forms. Claude Desktop’s configuration file
takes the stdio form only; a remote server is added there as a connector.

* **Parameters:**
  * **mcp_server** ([`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)) – MCP server instance
  * **server_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL where the MCP server runs (http, sse), with or without the
    path it listens at (`/mcp`, `/sse`)
  * **transport** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Transport type (http, sse, stdio)
  * **script** ([`Union`](https://docs.python.org/3/library/typing.html#typing.Union)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`PathLike`](https://docs.python.org/3/library/os.html#os.PathLike), [`None`](https://docs.python.org/3/builtins/constants.html#None)]) – Path of the script that runs the server (stdio)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Claude MCP config

### Example

```pycon
>>> from ayn.mcp import MCPServer
>>> server = MCPServer("test")
>>> config = generate_claude_mcp_config(server, "http://localhost:8000")
>>> config['mcpServers']['test']['url']
'http://localhost:8000/mcp'
>>> config = generate_claude_mcp_config(server, transport="stdio", script="serve.py")
>>> sorted(config['mcpServers']['test'])
['args', 'command', 'type']
```


# _autosummary/ayn.controllers.html.md

# ayn.controllers

Agent controllers for invoking agents.

### Classes

| [`AgentController`](_autosummary/ayn.controllers.html.md#ayn.controllers.AgentController)(\*args, \*\*kwargs)   | Standard protocol for agent controllers   |
|----------------------------------------------------------------------------------------|-------------------------------------------|
| [`BaseAgentController`](_autosummary/ayn.controllers.html.md#ayn.controllers.BaseAgentController)(config)           | Base class for agent controllers          |
| [`GenericController`](_autosummary/ayn.controllers.html.md#ayn.controllers.GenericController)(metadata, config)   | Generic controller for custom agents      |
| [`CrewAIController`](_autosummary/ayn.controllers.html.md#ayn.controllers.CrewAIController)(metadata, config)    | Controller for CrewAI agents              |
| [`LangChainController`](_autosummary/ayn.controllers.html.md#ayn.controllers.LangChainController)(metadata, config) | Controller for LangChain agents           |
| [`AutoGenController`](_autosummary/ayn.controllers.html.md#ayn.controllers.AutoGenController)(metadata, config)   | Controller for AutoGen agents             |

### *class* ayn.controllers.AgentController(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Standard protocol for agent controllers

Controllers provide a uniform interface for invoking agents regardless
of their underlying framework.

### Example

```pycon
>>> class MyController:
...     def __init__(self, config):
...         self.config = config
...     def invoke(self, input_data, **kwargs):
...         return f"Processed: {input_data}"
>>> controller = MyController({'model': 'gpt-4'})
>>> controller.invoke('test')
'Processed: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Invoke the agent asynchronously

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### invoke(input_data, \*\*kwargs)

Invoke the agent synchronously

* **Parameters:**
  * **input_data** ([`Any`](https://docs.python.org/3/library/typing.html#typing.Any)) – Input data for the agent
  * **\*\*kwargs** – Additional parameters
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  Agent output

#### stream(input_data, \*\*kwargs)

Stream agent outputs

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* ayn.controllers.AutoGenController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for AutoGen agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.controllers.html.md#ayn.controllers.GenericController)
(it echoes its input) and does not run an AutoGen agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.controllers.BaseAgentController(config)

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Base class for agent controllers

Provides common functionality and enforces the controller protocol.

### Example

```pycon
>>> class SimpleController(BaseAgentController):
...     def invoke(self, input_data, **kwargs):
...         return f"Result: {input_data}"
>>> controller = SimpleController(ControllerConfig())
>>> controller.invoke('test')
'Result: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Default async implementation wraps synchronous invoke

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### *classmethod* from_metadata(metadata, config=None)

Factory method to create controller from metadata

* **Return type:**
  [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

#### *abstractmethod* invoke(input_data, \*\*kwargs)

Invoke the agent - must be implemented by subclasses

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### stream(input_data, \*\*kwargs)

Default streaming yields single result

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* ayn.controllers.CrewAIController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for CrewAI agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.controllers.html.md#ayn.controllers.GenericController)
(it echoes its input) and does not run a CrewAI agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.controllers.GenericController(metadata, config)

Bases: [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

Generic controller for custom agents

### Example

```pycon
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> result = controller.invoke({'input': 'test'})
```

#### invoke(input_data, \*\*kwargs)

Generic invoke - subclasses override for specific behavior

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

### *class* ayn.controllers.LangChainController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for LangChain agents

Not implemented yet: today this behaves exactly like [`GenericController`](_autosummary/ayn.controllers.html.md#ayn.controllers.GenericController)
(it echoes its input) and does not run a LangChain agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### Modules

| [`base`](_autosummary/ayn.controllers.base.html.md#module-ayn.controllers.base)           | Base controller protocol and abstract class.   |
|---------------------------------------------------------------------------------------------|------------------------------------------------|
| [`framework`](_autosummary/ayn.controllers.framework.html.md#module-ayn.controllers.framework) | Framework-specific controller implementations. |
| [`generic`](_autosummary/ayn.controllers.generic.html.md#module-ayn.controllers.generic)     | Generic controller for custom agents.          |


# _autosummary/ayn.controllers.base.html.md

# ayn.controllers.base

Base controller protocol and abstract class.

### Classes

| [`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)(\*args, \*\*kwargs)   | Standard protocol for agent controllers   |
|----------------------------------------------------------------------------------------|-------------------------------------------|
| [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)(config)           | Base class for agent controllers          |

### *class* ayn.controllers.base.AgentController(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Standard protocol for agent controllers

Controllers provide a uniform interface for invoking agents regardless
of their underlying framework.

### Example

```pycon
>>> class MyController:
...     def __init__(self, config):
...         self.config = config
...     def invoke(self, input_data, **kwargs):
...         return f"Processed: {input_data}"
>>> controller = MyController({'model': 'gpt-4'})
>>> controller.invoke('test')
'Processed: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Invoke the agent asynchronously

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### invoke(input_data, \*\*kwargs)

Invoke the agent synchronously

* **Parameters:**
  * **input_data** ([`Any`](https://docs.python.org/3/library/typing.html#typing.Any)) – Input data for the agent
  * **\*\*kwargs** – Additional parameters
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  Agent output

#### stream(input_data, \*\*kwargs)

Stream agent outputs

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* ayn.controllers.base.BaseAgentController(config)

Bases: [`ABC`](https://docs.python.org/3/library/abc.html#abc.ABC)

Base class for agent controllers

Provides common functionality and enforces the controller protocol.

### Example

```pycon
>>> class SimpleController(BaseAgentController):
...     def invoke(self, input_data, **kwargs):
...         return f"Result: {input_data}"
>>> controller = SimpleController(ControllerConfig())
>>> controller.invoke('test')
'Result: test'
```

#### *async* ainvoke(input_data, \*\*kwargs)

Default async implementation wraps synchronous invoke

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### *classmethod* from_metadata(metadata, config=None)

Factory method to create controller from metadata

* **Return type:**
  [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

#### *abstractmethod* invoke(input_data, \*\*kwargs)

Invoke the agent - must be implemented by subclasses

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### stream(input_data, \*\*kwargs)

Default streaming yields single result

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]


# _autosummary/ayn.controllers.framework.html.md

# ayn.controllers.framework

Framework-specific controller implementations.

### Classes

| [`AutoGenController`](_autosummary/ayn.controllers.framework.html.md#ayn.controllers.framework.AutoGenController)(metadata, config)   | Controller for AutoGen agents   |
|----------------------------------------------------------------------------------------|---------------------------------|
| [`CrewAIController`](_autosummary/ayn.controllers.framework.html.md#ayn.controllers.framework.CrewAIController)(metadata, config)    | Controller for CrewAI agents    |
| [`LangChainController`](_autosummary/ayn.controllers.framework.html.md#ayn.controllers.framework.LangChainController)(metadata, config) | Controller for LangChain agents |

### *class* ayn.controllers.framework.AutoGenController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for AutoGen agents

Not implemented yet: today this behaves exactly like `GenericController`
(it echoes its input) and does not run an AutoGen agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.controllers.framework.CrewAIController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for CrewAI agents

Not implemented yet: today this behaves exactly like `GenericController`
(it echoes its input) and does not run a CrewAI agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details

### *class* ayn.controllers.framework.LangChainController(metadata, config)

Bases: [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)

Controller for LangChain agents

Not implemented yet: today this behaves exactly like `GenericController`
(it echoes its input) and does not run a LangChain agent.
See AYN_IMPLEMENTATION_ROADMAP.md for details


# _autosummary/ayn.controllers.generic.html.md

# ayn.controllers.generic

Generic controller for custom agents.

### Classes

| [`GenericController`](_autosummary/ayn.controllers.generic.html.md#ayn.controllers.generic.GenericController)(metadata, config)   | Generic controller for custom agents   |
|----------------------------------------------------------------------------------------|----------------------------------------|

### *class* ayn.controllers.generic.GenericController(metadata, config)

Bases: [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)

Generic controller for custom agents

### Example

```pycon
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> result = controller.invoke({'input': 'test'})
```

#### invoke(input_data, \*\*kwargs)

Generic invoke - subclasses override for specific behavior

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)


# _autosummary/ayn.core.html.md

# ayn.core

Core data models and configuration for AYN.

### Classes

| [`AgentFramework`](_autosummary/ayn.core.html.md#ayn.core.AgentFramework)(\*values)                    | Supported agent frameworks          |
|----------------------------------------------------------------------------------------------|-------------------------------------|
| [`AgentModality`](_autosummary/ayn.core.html.md#ayn.core.AgentModality)(\*values)                     | Agent modalities                    |
| [`AgentMetadata`](_autosummary/ayn.core.html.md#ayn.core.AgentMetadata)(name, description, framework) | Metadata for an agent               |
| [`ControllerConfig`](_autosummary/ayn.core.html.md#ayn.core.ControllerConfig)([model, temperature, ...]) | Configuration for agent controllers |

### *class* ayn.core.AgentFramework(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Supported agent frameworks

### *class* ayn.core.AgentMetadata(name, description, framework, source='', tags=list(), modality=AgentModality.TEXT, version='0.1.0', author='', license='', dependencies=list(), capabilities=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Metadata for an agent

### Example

```pycon
>>> meta = AgentMetadata(
...     name="data-prep-agent",
...     description="Prepares data for visualization",
...     framework=AgentFramework.CREWAI
... )
>>> meta.name
'data-prep-agent'
```

#### *classmethod* from_dict(data)

Create from dictionary

* **Return type:**
  [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)

#### to_dict()

Convert to dictionary

### Example

```pycon
>>> meta = AgentMetadata(name="test", description="test agent", framework=AgentFramework.CREWAI)
>>> d = meta.to_dict()
>>> d['name']
'test'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.core.AgentModality(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Agent modalities

### *class* ayn.core.ControllerConfig(model='gpt-4', temperature=0.7, max_tokens=1000, timeout=60, retry_count=3, api_key=None, additional_params=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Configuration for agent controllers

### Example

```pycon
>>> config = ControllerConfig(
...     model="gpt-4",
...     temperature=0.7,
...     max_tokens=1000
... )
>>> config.model
'gpt-4'
```

#### to_dict()

Convert to dictionary

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### Modules

| [`config`](_autosummary/ayn.core.config.html.md#module-ayn.core.config)   | Configuration for agent controllers.   |
|----------------------------------------------------------------------------------|----------------------------------------|
| [`models`](_autosummary/ayn.core.models.html.md#module-ayn.core.models)   | Core data models for agents.           |


# _autosummary/ayn.core.config.html.md

# ayn.core.config

Configuration for agent controllers.

### Classes

| [`ControllerConfig`](_autosummary/ayn.core.config.html.md#ayn.core.config.ControllerConfig)([model, temperature, ...])   | Configuration for agent controllers   |
|------------------------------------------------------------------------------------------------|---------------------------------------|

### *class* ayn.core.config.ControllerConfig(model='gpt-4', temperature=0.7, max_tokens=1000, timeout=60, retry_count=3, api_key=None, additional_params=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Configuration for agent controllers

### Example

```pycon
>>> config = ControllerConfig(
...     model="gpt-4",
...     temperature=0.7,
...     max_tokens=1000
... )
>>> config.model
'gpt-4'
```

#### to_dict()

Convert to dictionary

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/ayn.core.models.html.md

# ayn.core.models

Core data models for agents.

### Classes

| [`AgentFramework`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentFramework)(\*values)                    | Supported agent frameworks   |
|----------------------------------------------------------------------------------------------|------------------------------|
| [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)(name, description, framework) | Metadata for an agent        |
| [`AgentModality`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentModality)(\*values)                     | Agent modalities             |

### *class* ayn.core.models.AgentFramework(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Supported agent frameworks

### *class* ayn.core.models.AgentMetadata(name, description, framework, source='', tags=list(), modality=AgentModality.TEXT, version='0.1.0', author='', license='', dependencies=list(), capabilities=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Metadata for an agent

### Example

```pycon
>>> meta = AgentMetadata(
...     name="data-prep-agent",
...     description="Prepares data for visualization",
...     framework=AgentFramework.CREWAI
... )
>>> meta.name
'data-prep-agent'
```

#### *classmethod* from_dict(data)

Create from dictionary

* **Return type:**
  [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)

#### to_dict()

Convert to dictionary

### Example

```pycon
>>> meta = AgentMetadata(name="test", description="test agent", framework=AgentFramework.CREWAI)
>>> d = meta.to_dict()
>>> d['name']
'test'
```

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.core.models.AgentModality(\*values)

Bases: [`Enum`](https://docs.python.org/3/library/enum.html#enum.Enum)

Agent modalities


# _autosummary/ayn.export.html.md

# ayn.export

Export agents as HTTP/REST services.

### Functions

| [`export_as_fastapi`](_autosummary/ayn.export.html.md#ayn.export.export_as_fastapi)(controller[, metadata, ...])   | Export agent controller as FastAPI service   |
|---------------------------------------------------------------------------------------------------|----------------------------------------------|
| [`export_as_langserve`](_autosummary/ayn.export.html.md#ayn.export.export_as_langserve)(controller[, metadata])      | Export agent as LangServe compatible service |

### ayn.export.export_as_fastapi(controller, metadata=None, host='0.0.0.0', port=8000)

Export agent controller as FastAPI service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
  * **host** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Host to bind to
  * **port** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Port to bind to

### Example

```pycon
>>> # This would start a server - doctest: +SKIP
>>> controller = GenericController(...)
>>> export_as_fastapi(controller, port=8080)
```

### ayn.export.export_as_langserve(controller, metadata=None)

Export agent as LangServe compatible service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  A FastAPI app with LangServe’s routes (invoke, batch, stream…) under `/agent`

### Example

```pycon
>>> # Requires langserve - doctest: +SKIP
>>> controller = GenericController(...)
>>> app = export_as_langserve(controller)
```

### Modules

| [`fastapi_export`](_autosummary/ayn.export.fastapi_export.html.md#module-ayn.export.fastapi_export)     | FastAPI export functionality.   |
|------------------------------------------------------------------------------------------------------|---------------------------------|
| [`langserve_export`](_autosummary/ayn.export.langserve_export.html.md#module-ayn.export.langserve_export) | LangServe export functionality. |


# _autosummary/ayn.export.fastapi_export.html.md

# ayn.export.fastapi_export

FastAPI export functionality.

No `from __future__ import annotations` here: FastAPI reads the endpoints’ annotations,
and as strings it could not find `InvokeRequest`, which is local to the function that
builds the app (pydantic is an optional dependency).

### Functions

| [`export_as_fastapi`](_autosummary/ayn.export.fastapi_export.html.md#ayn.export.fastapi_export.export_as_fastapi)(controller[, metadata, ...])   | Export agent controller as FastAPI service   |
|---------------------------------------------------------------------------------------------------|----------------------------------------------|

### ayn.export.fastapi_export.export_as_fastapi(controller, metadata=None, host='0.0.0.0', port=8000)

Export agent controller as FastAPI service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
  * **host** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Host to bind to
  * **port** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Port to bind to

### Example

```pycon
>>> # This would start a server - doctest: +SKIP
>>> controller = GenericController(...)
>>> export_as_fastapi(controller, port=8080)
```


# _autosummary/ayn.export.langserve_export.html.md

# ayn.export.langserve_export

LangServe export functionality.

### Functions

| [`export_as_langserve`](_autosummary/ayn.export.langserve_export.html.md#ayn.export.langserve_export.export_as_langserve)(controller[, metadata])   | Export agent as LangServe compatible service   |
|------------------------------------------------------------------------------------------------|------------------------------------------------|

### ayn.export.langserve_export.export_as_langserve(controller, metadata=None)

Export agent as LangServe compatible service

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]) – Optional agent metadata
* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)
* **Returns:**
  A FastAPI app with LangServe’s routes (invoke, batch, stream…) under `/agent`

### Example

```pycon
>>> # Requires langserve - doctest: +SKIP
>>> controller = GenericController(...)
>>> app = export_as_langserve(controller)
```


# _autosummary/ayn.mcp.html.md

# ayn.mcp

Model Context Protocol support.

### Functions

| [`controller_to_mcp_server`](_autosummary/ayn.mcp.html.md#ayn.mcp.controller_to_mcp_server)(controller, metadata, \*)   | Convert an agent controller to MCP server   |
|-------------------------------------------------------------------------------------------------------|---------------------------------------------|

### Classes

| [`MCPTool`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPTool)(name, description, input_schema[, ...])   | MCP tool definition       |
|----------------------------------------------------------------------------------------------------|---------------------------|
| [`MCPResource`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPResource)(uri, name[, mimeType, description])   | MCP resource definition   |
| [`MCPPrompt`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPPrompt)(name, description[, arguments])         | MCP prompt template       |
| [`MCPServer`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPServer)(name[, version, controller])            | MCP Server implementation |

### *class* ayn.mcp.MCPPrompt(name, description, arguments=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP prompt template

### Example

```pycon
>>> prompt = MCPPrompt(
...     name="summarize",
...     description="Summarize text",
...     arguments=[{"name": "text", "description": "Text to summarize", "required": True}]
... )
>>> prompt.name
'summarize'
```

#### to_dict()

Convert to MCP prompt format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.mcp.MCPResource(uri, name, mimeType='text/plain', description='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP resource definition

### Example

```pycon
>>> resource = MCPResource(
...     uri="file:///data.csv",
...     name="Dataset",
...     mimeType="text/csv"
... )
>>> resource.name
'Dataset'
```

#### to_dict()

Convert to MCP resource format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.mcp.MCPServer(name, version='1.0.0', controller=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP Server implementation

Exposes agent capabilities via Model Context Protocol.

### Example

```pycon
>>> server = MCPServer(name="test-server")
>>> tool = MCPTool(
...     name="greet",
...     description="Greet user",
...     input_schema={"type": "object", "properties": {}}
... )
>>> server.add_tool(tool)
>>> len(server.tools)
1
```

#### add_prompt(prompt)

Add a prompt to the server

#### add_resource(resource)

Add a resource to the server

#### add_tool(tool)

Add a tool to the server

### Example

```pycon
>>> server = MCPServer("test")
>>> tool = MCPTool("test", "test tool", {})
>>> server.add_tool(tool)
>>> server.tools[0].name
'test'
```

#### handle_call_tool(tool_name, arguments)

Handle tools/call request.

Synchronous: an `async def` handler runs to completion on a fresh event loop (in a
worker thread when this is called from inside a running loop), so it cannot share
that loop’s resources. To serve async handlers on one loop, use [`to_fastmcp()`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPServer.to_fastmcp).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_prompts()

Handle prompts/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_resources()

Handle resources/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_tools()

Handle tools/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### to_fastmcp(\*\*kwargs)

A real MCP server (FastMCP, built through `py2mcp`) serving this server’s tools.

Unlike [`to_json_rpc_handler()`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPServer.to_json_rpc_handler) (a dict-to-dict function that answers four
methods and speaks no transport), the result completes the MCP handshake and runs
over stdio (`server.to_fastmcp().run()`) or HTTP (`.run(transport="http", host=..., port=...)`). Needs
the `mcp` extra (`pip install 'ayn[mcp]'`). Only tools are served: a
[`MCPResource`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPResource) or [`MCPPrompt`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPPrompt) carries no content to hand out. Each
tool advertises its `input_schema` unchanged and is not validated against it
(the handler gets what the client sent). The tools are those added when this is called.
`kwargs` go to `py2mcp.mk_mcp_server` (`name` defaults to the server’s own;
`version` is not carried over; `input_trans` and `annotations` act on functions,
so they are refused).

```pycon
>>> server = MCPServer("demo")
>>> server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
>>> mcp = server.to_fastmcp()
```

#### to_json_rpc_handler()

Create a dict-to-dict JSON-RPC handler for four MCP methods

It answers `tools/list`, `resources/list`, `prompts/list` and `tools/call`
and nothing else (not `initialize`), and has no transport: an MCP client cannot
connect to it. For a server a client can connect to, use [`to_fastmcp()`](_autosummary/ayn.mcp.html.md#ayn.mcp.MCPServer.to_fastmcp).

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/typing.html#typing.Callable)
* **Returns:**
  Handler function that processes JSON-RPC requests

### *class* ayn.mcp.MCPTool(name, description, input_schema, handler=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP tool definition

### Example

```pycon
>>> tool = MCPTool(
...     name="search",
...     description="Search for information",
...     input_schema={"type": "object", "properties": {"query": {"type": "string"}}}
... )
>>> tool.name
'search'
```

#### to_dict()

Convert to MCP tool format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### ayn.mcp.controller_to_mcp_server(controller, metadata, `*`, tools=None, resources=None, prompts=None)

Convert an agent controller to MCP server

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional tools to expose
  * **resources** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPResource`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPResource)]]) – Optional resources to expose
  * **prompts** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPPrompt`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPPrompt)]]) – Optional prompts to expose
* **Return type:**
  [`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)
* **Returns:**
  MCP server instance

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> server = controller_to_mcp_server(controller, meta)
>>> server.name
'test'
```

### Modules

| [`models`](_autosummary/ayn.mcp.models.html.md#module-ayn.mcp.models)   | MCP data models.           |
|---------------------------------------------------------------------------------|----------------------------|
| [`server`](_autosummary/ayn.mcp.server.html.md#module-ayn.mcp.server)   | MCP server implementation. |


# _autosummary/ayn.mcp.models.html.md

# ayn.mcp.models

MCP data models.

### Classes

| [`MCPPrompt`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPPrompt)(name, description[, arguments])       | MCP prompt template     |
|--------------------------------------------------------------------------------------------------|-------------------------|
| [`MCPResource`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPResource)(uri, name[, mimeType, description]) | MCP resource definition |
| [`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)(name, description, input_schema[, ...]) | MCP tool definition     |

### *class* ayn.mcp.models.MCPPrompt(name, description, arguments=list())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP prompt template

### Example

```pycon
>>> prompt = MCPPrompt(
...     name="summarize",
...     description="Summarize text",
...     arguments=[{"name": "text", "description": "Text to summarize", "required": True}]
... )
>>> prompt.name
'summarize'
```

#### to_dict()

Convert to MCP prompt format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.mcp.models.MCPResource(uri, name, mimeType='text/plain', description='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP resource definition

### Example

```pycon
>>> resource = MCPResource(
...     uri="file:///data.csv",
...     name="Dataset",
...     mimeType="text/csv"
... )
>>> resource.name
'Dataset'
```

#### to_dict()

Convert to MCP resource format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

### *class* ayn.mcp.models.MCPTool(name, description, input_schema, handler=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP tool definition

### Example

```pycon
>>> tool = MCPTool(
...     name="search",
...     description="Search for information",
...     input_schema={"type": "object", "properties": {"query": {"type": "string"}}}
... )
>>> tool.name
'search'
```

#### to_dict()

Convert to MCP tool format

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)


# _autosummary/ayn.mcp.server.html.md

# ayn.mcp.server

MCP server implementation.

### Functions

| [`controller_to_mcp_server`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.controller_to_mcp_server)(controller, metadata, \*)   | Convert an agent controller to MCP server   |
|-------------------------------------------------------------------------------------------------------|---------------------------------------------|

### Classes

| [`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)(name[, version, controller])   | MCP Server implementation   |
|-------------------------------------------------------------------------------------------|-----------------------------|

### *class* ayn.mcp.server.MCPServer(name, version='1.0.0', controller=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

MCP Server implementation

Exposes agent capabilities via Model Context Protocol.

### Example

```pycon
>>> server = MCPServer(name="test-server")
>>> tool = MCPTool(
...     name="greet",
...     description="Greet user",
...     input_schema={"type": "object", "properties": {}}
... )
>>> server.add_tool(tool)
>>> len(server.tools)
1
```

#### add_prompt(prompt)

Add a prompt to the server

#### add_resource(resource)

Add a resource to the server

#### add_tool(tool)

Add a tool to the server

### Example

```pycon
>>> server = MCPServer("test")
>>> tool = MCPTool("test", "test tool", {})
>>> server.add_tool(tool)
>>> server.tools[0].name
'test'
```

#### handle_call_tool(tool_name, arguments)

Handle tools/call request.

Synchronous: an `async def` handler runs to completion on a fresh event loop (in a
worker thread when this is called from inside a running loop), so it cannot share
that loop’s resources. To serve async handlers on one loop, use [`to_fastmcp()`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer.to_fastmcp).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_prompts()

Handle prompts/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_resources()

Handle resources/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### handle_list_tools()

Handle tools/list request

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

#### to_fastmcp(\*\*kwargs)

A real MCP server (FastMCP, built through `py2mcp`) serving this server’s tools.

Unlike [`to_json_rpc_handler()`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer.to_json_rpc_handler) (a dict-to-dict function that answers four
methods and speaks no transport), the result completes the MCP handshake and runs
over stdio (`server.to_fastmcp().run()`) or HTTP (`.run(transport="http", host=..., port=...)`). Needs
the `mcp` extra (`pip install 'ayn[mcp]'`). Only tools are served: a
`MCPResource` or `MCPPrompt` carries no content to hand out. Each
tool advertises its `input_schema` unchanged and is not validated against it
(the handler gets what the client sent). The tools are those added when this is called.
`kwargs` go to `py2mcp.mk_mcp_server` (`name` defaults to the server’s own;
`version` is not carried over; `input_trans` and `annotations` act on functions,
so they are refused).

```pycon
>>> server = MCPServer("demo")
>>> server.add_tool(MCPTool("hi", "Greet", {"type": "object"}, handler=lambda: "hi"))
>>> mcp = server.to_fastmcp()
```

#### to_json_rpc_handler()

Create a dict-to-dict JSON-RPC handler for four MCP methods

It answers `tools/list`, `resources/list`, `prompts/list` and `tools/call`
and nothing else (not `initialize`), and has no transport: an MCP client cannot
connect to it. For a server a client can connect to, use [`to_fastmcp()`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer.to_fastmcp).

* **Return type:**
  [`Callable`](https://docs.python.org/3/library/typing.html#typing.Callable)
* **Returns:**
  Handler function that processes JSON-RPC requests

### ayn.mcp.server.controller_to_mcp_server(controller, metadata, `*`, tools=None, resources=None, prompts=None)

Convert an agent controller to MCP server

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional tools to expose
  * **resources** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPResource`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPResource)]]) – Optional resources to expose
  * **prompts** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPPrompt`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPPrompt)]]) – Optional prompts to expose
* **Return type:**
  [`MCPServer`](_autosummary/ayn.mcp.server.html.md#ayn.mcp.server.MCPServer)
* **Returns:**
  MCP server instance

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> server = controller_to_mcp_server(controller, meta)
>>> server.name
'test'
```


# _autosummary/ayn.registry.html.md

# ayn.registry

Agent registry and search functionality.

### Classes

| [`AgentSearcher`](_autosummary/ayn.registry.html.md#ayn.registry.AgentSearcher)(\*args, \*\*kwargs)     | Protocol for agent search implementations          |
|----------------------------------------------------------------------------------------|----------------------------------------------------|
| [`GitHubAgentSearcher`](_autosummary/ayn.registry.html.md#ayn.registry.GitHubAgentSearcher)([github_token])   | Search for agents in GitHub repositories           |
| [`HuggingFaceAgentSearcher`](_autosummary/ayn.registry.html.md#ayn.registry.HuggingFaceAgentSearcher)([hf_token])  | Search for agents on Hugging Face                  |
| [`AwesomeListSearcher`](_autosummary/ayn.registry.html.md#ayn.registry.AwesomeListSearcher)()                 | Parse and search awesome lists for agents          |
| [`AgentRegistry`](_autosummary/ayn.registry.html.md#ayn.registry.AgentRegistry)([searchers, cache_dir]) | Unified registry for searching and managing agents |

### *class* ayn.registry.AgentRegistry(searchers=None, cache_dir=None)

Bases: [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

Unified registry for searching and managing agents

Aggregates results from multiple sources and provides a dict-like interface.

Pass `searchers=[]` for a local-only registry, and a `cache_dir` to keep the
cache out of `~/.ayn/registry`.

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add a local agent
>>> from ayn.core import AgentMetadata, AgentFramework
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> registry['test'] = meta
>>> registry['test'].name
'test'
>>> 'test' in registry
True
```

#### search(query, `*`, limit=20, source=None, \*\*filters)

Search across all sources

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Max results
  * **source** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – Specific source to search (github, huggingface, awesome)
  * **\*\*filters** – Additional filters
* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  List of agent metadata

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add some test data
>>> from ayn.core import AgentMetadata, AgentFramework
>>> registry['agent1'] = AgentMetadata(
...     name="agent1", description="test agent",
...     framework=AgentFramework.CREWAI, tags=['data']
... )
>>> results = registry.search('agent')
>>> len(results) >= 1
True
```

### *class* ayn.registry.AgentSearcher(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Protocol for agent search implementations

#### search(query, `*`, limit=20, \*\*filters)

Search for agents

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query string
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Maximum results to return
  * **\*\*filters** – Additional filters (framework, tags, etc.)
* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  Iterable of agent metadata

### *class* ayn.registry.AwesomeListSearcher

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse and search awesome lists for agents

### Example

```pycon
>>> searcher = AwesomeListSearcher()
>>> results = searcher.search('autogen')
```

#### search(query, `*`, limit=20, \*\*filters)

Search awesome lists

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.registry.GitHubAgentSearcher(github_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents in GitHub repositories

### Example

```pycon
>>> searcher = GitHubAgentSearcher()
>>> results = searcher.search('crewai agent')
```

#### search(query, `*`, limit=20, \*\*filters)

Search GitHub for agent repos (not implemented: raises `NotImplementedError`)

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.registry.HuggingFaceAgentSearcher(hf_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents on Hugging Face

Uses the Hugging Face MCP tool if available.

### Example

```pycon
>>> searcher = HuggingFaceAgentSearcher()
>>> results = searcher.search('code generation')
```

#### search(query, `*`, limit=20, \*\*filters)

Search Hugging Face for agents

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### Modules

| [`base`](_autosummary/ayn.registry.base.html.md#module-ayn.registry.base)           | Agent registry implementation.   |
|------------------------------------------------------------------------------------------|----------------------------------|
| [`searchers`](_autosummary/ayn.registry.searchers.html.md#module-ayn.registry.searchers) | Agent searcher implementations.  |


# _autosummary/ayn.registry.base.html.md

# ayn.registry.base

Agent registry implementation.

### Classes

| [`AgentRegistry`](_autosummary/ayn.registry.base.html.md#ayn.registry.base.AgentRegistry)([searchers, cache_dir])   | Unified registry for searching and managing agents   |
|------------------------------------------------------------------------------------------|------------------------------------------------------|

### *class* ayn.registry.base.AgentRegistry(searchers=None, cache_dir=None)

Bases: [`MutableMapping`](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

Unified registry for searching and managing agents

Aggregates results from multiple sources and provides a dict-like interface.

Pass `searchers=[]` for a local-only registry, and a `cache_dir` to keep the
cache out of `~/.ayn/registry`.

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add a local agent
>>> from ayn.core import AgentMetadata, AgentFramework
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> registry['test'] = meta
>>> registry['test'].name
'test'
>>> 'test' in registry
True
```

#### search(query, `*`, limit=20, source=None, \*\*filters)

Search across all sources

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Max results
  * **source** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – Specific source to search (github, huggingface, awesome)
  * **\*\*filters** – Additional filters
* **Return type:**
  [`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  List of agent metadata

### Example

```pycon
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> # Add some test data
>>> from ayn.core import AgentMetadata, AgentFramework
>>> registry['agent1'] = AgentMetadata(
...     name="agent1", description="test agent",
...     framework=AgentFramework.CREWAI, tags=['data']
... )
>>> results = registry.search('agent')
>>> len(results) >= 1
True
```


# _autosummary/ayn.registry.searchers.html.md

# ayn.registry.searchers

Agent searcher implementations.

### Classes

| [`AgentSearcher`](_autosummary/ayn.registry.searchers.html.md#ayn.registry.searchers.AgentSearcher)(\*args, \*\*kwargs)    | Protocol for agent search implementations   |
|---------------------------------------------------------------------------------------|---------------------------------------------|
| [`AwesomeListSearcher`](_autosummary/ayn.registry.searchers.html.md#ayn.registry.searchers.AwesomeListSearcher)()                | Parse and search awesome lists for agents   |
| [`GitHubAgentSearcher`](_autosummary/ayn.registry.searchers.html.md#ayn.registry.searchers.GitHubAgentSearcher)([github_token])  | Search for agents in GitHub repositories    |
| [`HuggingFaceAgentSearcher`](_autosummary/ayn.registry.searchers.html.md#ayn.registry.searchers.HuggingFaceAgentSearcher)([hf_token]) | Search for agents on Hugging Face           |

### *class* ayn.registry.searchers.AgentSearcher(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

Protocol for agent search implementations

#### search(query, `*`, limit=20, \*\*filters)

Search for agents

* **Parameters:**
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query string
  * **limit** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Maximum results to return
  * **\*\*filters** – Additional filters (framework, tags, etc.)
* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]
* **Returns:**
  Iterable of agent metadata

### *class* ayn.registry.searchers.AwesomeListSearcher

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Parse and search awesome lists for agents

### Example

```pycon
>>> searcher = AwesomeListSearcher()
>>> results = searcher.search('autogen')
```

#### search(query, `*`, limit=20, \*\*filters)

Search awesome lists

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.registry.searchers.GitHubAgentSearcher(github_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents in GitHub repositories

### Example

```pycon
>>> searcher = GitHubAgentSearcher()
>>> results = searcher.search('crewai agent')
```

#### search(query, `*`, limit=20, \*\*filters)

Search GitHub for agent repos (not implemented: raises `NotImplementedError`)

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]

### *class* ayn.registry.searchers.HuggingFaceAgentSearcher(hf_token=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Search for agents on Hugging Face

Uses the Hugging Face MCP tool if available.

### Example

```pycon
>>> searcher = HuggingFaceAgentSearcher()
>>> results = searcher.search('code generation')
```

#### search(query, `*`, limit=20, \*\*filters)

Search Hugging Face for agents

* **Return type:**
  [`Iterable`](https://docs.python.org/3/library/typing.html#typing.Iterable)[[`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)]


# _autosummary/ayn.utils.html.md

# ayn.utils

Convenience utility functions.

### Functions

| [`create_agent_from_registry`](_autosummary/ayn.utils.html.md#ayn.utils.create_agent_from_registry)(registry, query)       | Search registry and create agent controller   |
|----------------------------------------------------------------------------------------------------|-----------------------------------------------|
| [`export_agent_full_stack`](_autosummary/ayn.utils.html.md#ayn.utils.export_agent_full_stack)(controller, metadata, \*) | Export agent with all integrations            |

### ayn.utils.create_agent_from_registry(registry, query, config=None)

Search registry and create agent controller

* **Parameters:**
  * **registry** ([`AgentRegistry`](_autosummary/ayn.registry.base.html.md#ayn.registry.base.AgentRegistry)) – Agent registry
  * **query** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Search query
  * **config** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`ControllerConfig`](_autosummary/ayn.core.config.html.md#ayn.core.config.ControllerConfig)]) – Optional controller config
* **Return type:**
  [`BaseAgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.BaseAgentController)
* **Returns:**
  Agent controller

### Example

```pycon
>>> from ayn import AgentRegistry
>>> from ayn.core import AgentMetadata, AgentFramework
>>> import tempfile
>>> registry = AgentRegistry(searchers=[], cache_dir=tempfile.mkdtemp())
>>> meta = AgentMetadata(name="test-agent", description="test", framework=AgentFramework.CUSTOM)
>>> registry['test-agent'] = meta
>>> controller = create_agent_from_registry(registry, 'test')
>>> isinstance(controller, BaseAgentController)
True
```

### ayn.utils.export_agent_full_stack(controller, metadata, `*`, api_host='0.0.0.0', api_port=8000, export_fastapi=True, export_mcp=True, export_chatgpt=True, mcp_tools=None, api_url=None, mcp_url=None)

Export agent with all integrations

Nothing is started. Run the app with `uvicorn`, and the MCP server, which is not
part of the app, on the next port:
`artifacts["mcp_server"].to_fastmcp().run(transport="http", host=api_host, port=api_port + 1)`.

* **Parameters:**
  * **controller** ([`AgentController`](_autosummary/ayn.controllers.base.html.md#ayn.controllers.base.AgentController)) – Agent controller
  * **metadata** ([`AgentMetadata`](_autosummary/ayn.core.models.html.md#ayn.core.models.AgentMetadata)) – Agent metadata
  * **api_host** ([`str`](https://docs.python.org/3/builtins/stdtypes.html#str)) – Host the API binds to
  * **api_port** ([`int`](https://docs.python.org/3/builtins/functions.html#int)) – Port the API binds to
  * **export_fastapi** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to export as FastAPI
  * **export_mcp** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to export as MCP server
  * **export_chatgpt** ([`bool`](https://docs.python.org/3/builtins/functions.html#bool)) – Whether to generate ChatGPT action
  * **mcp_tools** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`List`](https://docs.python.org/3/library/typing.html#typing.List)[[`MCPTool`](_autosummary/ayn.mcp.models.html.md#ayn.mcp.models.MCPTool)]]) – Optional MCP tools
  * **api_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – Base URL at which clients reach the API (default: this machine, at
    `api_port`). ChatGPT calls it from outside: give it a public https URL
  * **mcp_url** ([`Optional`](https://docs.python.org/3/library/typing.html#typing.Optional)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]) – URL at which Claude reaches the MCP server, with or without its
    `/mcp` (default: this machine, at the port after `api_port`)
* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)
* **Returns:**
  Dict with export artifacts

### Example

```pycon
>>> from ayn.controllers import GenericController
>>> from ayn.core import AgentMetadata, AgentFramework, ControllerConfig
>>> meta = AgentMetadata(name="test", description="test", framework=AgentFramework.CUSTOM)
>>> controller = GenericController(meta, ControllerConfig())
>>> artifacts = export_agent_full_stack(
...     controller, meta,
...     export_fastapi=False, export_mcp=False, export_chatgpt=True
... )
>>> artifacts['chatgpt_action']['schema']['servers']
[{'url': 'http://localhost:8000'}]
```


# about-this-build.html.md

# About this build

This documentation was built on **2026-12-25 20:27 UTC** from commit fbe8c4e on branch main, for **ayn 0.0.14** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | fbe8c4e78568590c85753640951fcfb08738a8b2 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/addaix/ayn            |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | addaix/ayn                                                                    |
| Run          | 51843277540                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | fbe8c4e78568590c85753640951fcfb08738a8b2 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                           |
|---------------|---------------------------|
| theme         | auto (Sphinx theme furo)  |
| accent        | #814900                   |
| api_generator | autosummary               |
| ignore        | tests/, scrap/, examples/ |
| agent_outputs | true                      |
| aggregates    | md                        |
| ai_artifacts  | true                      |

## Package on PyPI

Latest release: 0.0.14, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/addaix/ayn && cd ayn
git checkout fbe8c4e78568590c85753640951fcfb08738a8b2
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).


