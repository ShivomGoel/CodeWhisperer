# Code Whisperer

Enterprise-grade AI tool for code security analysis.

## Overview

Code Whisperer converts software repositories into Abstract Syntax Trees (ASTs), maps them to Property Graphs, traverses the graphs to find security vulnerabilities, and uses LLMs to generate precise code patches.

This project implements the methodology described in the research paper ["Code Vulnerability Detection via LLMs"](https://arxiv.org/abs/2604.13114) (arXiv:2604.13114).

## Phase 1: Data Ingestion & Setup

This phase implements the ingestion engine for code repositories.

### Features

- Ingest public GitHub repositories via URL
- Ingest local directory paths
- Auto-clean old repositories with the same name before cloning
- Traverse repositories and extract Python (.py) files
- Exclude .git and venv directories
- Return structured JSON list of discovered file paths

### Installation

1. Ensure Python 3.11+ is installed.
2. Clone this repository.
3. Install dependencies:

```bash
cd code-whisperer
pip install -e .
```

### Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### API Documentation

Visit `http://127.0.0.1:8000/docs` for interactive Swagger UI.

#### POST /ingest

Ingest a source, parse Python files, build property graph, scan vulnerabilities, generate security fixes README, and return AST data, GraphML, and vulnerabilities.

**Request Body:**

```json
{
  "source": "https://github.com/example/repo"
}
```

Or for local path:

```json
{
  "source": "/path/to/local/directory"
}
```

**Response (200):**

```json
{
  "parsed_files": [
    {
      "file": "/path/to/file1.py",
      "ast": {
        "functions": [...],
        "variables": [...],
        "calls": [...]
      }
    }
  ],
  "count": 1,
  "graph": "<?xml version='1.0' encoding='utf-8'?><graphml ...>...</graphml>",
  "vulnerabilities": [
    {
      "type": "hardcoded_secret",
      "description": "Password is hardcoded",
      "snippets": ["password = 'secret123'", "func(password)"]
    }
  ]
}
```

**Response Notes:**
- If vulnerabilities are found, a `SECURITY_FIXES_README.md` file is automatically generated in the cloned repository directory with detailed fix suggestions.
- The README includes filename, line number, affected code, issue description, and patch suggestions for each vulnerability.

**Error Response (400):**

```json
{
  "detail": "Invalid local directory path: /invalid/path"
}
```

### Testing

Run unit tests with pytest:

```bash
pytest
```

## Phase 2: AST Parsing

This phase implements AST parsing for Python files using tree-sitter.

### Features

- Parse Python files and build Abstract Syntax Trees
- Extract critical metadata: function names, arguments, return types, variable assignments, function calls
- Output structured JSON representation of parsed elements

### Script Usage

Parse a Python file and output JSON:

```bash
python scripts/parse_ast.py path/to/file.py
```

**Example Output:**

```json
{
  "functions": [
    {
      "name": "func",
      "args": ["arg1", "arg2"],
      "return_type": null,
      "line": 1
    }
  ],
  "variables": [
    {
      "name": "var",
      "value": "secret",
      "line": 2
    }
  ],
  "calls": [
    {
      "name": "call_func",
      "args": ["var"],
      "line": 3
    }
  ]
}
```

## Phase 3: Property Graph Generation

This phase implements property graph construction from AST data using NetworkX.

### Features

- Build directed graphs from parsed AST metadata
- Nodes: Files, Functions, Variables, Calls
- Edges: DEFINES, CALLS, DATA_FLOWS_TO
- Export graphs to GraphML format for visualization

### Usage

Import and use the graph builder:

```python
from app.services.graph_builder import build_graph, export_graph

ast_data = [('file.py', parsed_ast_dict)]
graph = build_graph(ast_data)
export_graph(graph, 'output.graphml')
```

## Phase 4: Vulnerability Traversal Engine

This phase implements deterministic vulnerability scanning on property graphs.

### Vulnerability Detection

Vulnerabilities are detected using an LLM (OpenAI GPT) that analyzes the parsed AST data for each file. The LLM identifies security issues based on code patterns, context, and best practices, providing flexible and intelligent detection beyond hardcoded rules.

### Output Schema

Each vulnerability:
- `type`: String describing the vulnerability type
- `description`: Detailed description of the issue
- `snippets`: List of relevant code snippet strings

## Phase 5: LLM Patch Generation

This phase integrates LLM capabilities to generate precise code patches for detected vulnerabilities.

### Features

- Uses OpenAI GPT models via LangChain for patch generation
- Structured prompts ensure JSON-only responses with fixed code
- Handles multiple vulnerabilities with individual patches

### Environment Setup

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

### Usage

Import and generate patches:

```python
from app.services.llm_patch_generator import generate_patches

patches = generate_patches(vulnerabilities)
for patch in patches:
    print(patch)
```

## References

- [Code Vulnerability Detection via LLMs](https://arxiv.org/abs/2604.13114) - Research paper implementing the methodology used in this project.

### Next Phases

- Phase 6: Full Pipeline & Dashboard
