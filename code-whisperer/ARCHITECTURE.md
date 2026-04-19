# Architecture

## Phase 1: Data Ingestion & Setup

### System Architecture

The Code Whisperer application follows a modular architecture with clear separation of concerns:

- **API Layer** (`app/api/`): Handles HTTP requests and responses.
- **Service Layer** (`app/services/`): Contains business logic.
- **Main Application** (`app/main.py`): Ties everything together.

### Components

#### app/main.py
- Initializes the FastAPI application.
- Includes API routers.

#### app/api/ingest.py
- Defines the `/ingest` endpoint.
- Handles request validation and error handling.
- Delegates to the ingestion service.

#### app/services/ingestion.py
- Core ingestion logic.
- Detects source type (URL vs local path).
- For URLs: Clones repository to temporary directory using GitPython.
- Traverses directory tree using pathlib.
- Collects .py files, excluding .git and venv directories.
- Returns list of absolute file paths.

#### tests/test_ingestion.py
- Unit tests for the ingestion service.
- Tests local directory ingestion with exclusions.
- Tests error cases for invalid paths and URLs.

### API Contracts

#### IngestRequest
- `source: str` - GitHub URL or local path.

#### IngestResponse
- `parsed_files: List[ParsedFile]` - List of parsed files with AST.
- `count: int` - Number of files found.
- `graph: str` - GraphML string of the property graph.
- `vulnerabilities: List[Vulnerability]` - List of detected vulnerabilities.

### Dependencies

- **FastAPI**: Asynchronous web framework.
- **GitPython**: Python interface to Git repositories.
- **Pydantic**: Data validation and serialization.
- **pytest**: Testing framework.

### Data Flow

1. Client sends POST /ingest with source.
2. API validates request.
3. Service determines source type.
4. If URL: Clone to temp dir.
5. Traverse and collect .py files (excluding .git, venv).
6. Parse each file to AST.
7. Build property graph from ASTs.
8. Scan for vulnerabilities using LLM.
9. Return parsed files, graph, and vulnerabilities.

### Error Handling

- Invalid local paths: ValueError with message.
- Clone failures: ValueError with Git command error.
- Network issues: Handled by GitPython exceptions.

### Security Considerations

- Shallow clones (depth=1) for performance and security.
- Temporary directories are automatically cleaned up.
- No execution of arbitrary code from repositories.

## Phase 2: AST Parsing

### System Architecture

Extends Phase 1 with AST parsing capabilities.

### Components

#### app/services/ast_parser.py
- Parses Python files using tree-sitter.
- Extracts functions, variables, and calls metadata.
- Returns structured dictionary.

#### scripts/parse_ast.py
- Command-line script to parse a file and output JSON.
- Takes file path as argument.

#### tests/test_ast_parser.py
- Unit tests for AST parsing.
- Tests valid parsing and error cases.

### Dependencies

- **tree-sitter**: Parsing library framework.
- **tree-sitter-python**: Python language support for tree-sitter.

### Data Flow

1. Script takes file path.
2. Parses file with tree-sitter.
3. Traverses AST to extract metadata.
4. Outputs JSON to stdout.

### Error Handling

- File not found: FileNotFoundError.
- Parse errors: ValueError.

## Phase 3: Property Graph Generation

### System Architecture

Extends Phase 2 with graph construction capabilities.

### Components

#### app/services/graph_builder.py
- Builds NetworkX DiGraph from AST data lists.
- Creates nodes for files, functions, variables, calls.
- Creates edges for DEFINES (file->entity), CALLS (call->function), DATA_FLOWS_TO (variable->variable).
- Exports graph to GraphML.

#### tests/test_graph_builder.py
- Unit tests for graph construction and export.

### Dependencies

- **NetworkX**: Graph library for Python.

### Data Flow

1. Receive list of (file_path, ast_dict).
2. For each file, add file node and entity nodes with DEFINES edges.
3. Add call nodes and CALLS edges to matching functions.
4. Add DATA_FLOWS_TO edges for variable dependencies.
5. Export to GraphML if requested.

### Graph Schema

- **Nodes**: 
  - file: {type: 'file', name: path}
  - function: {type: 'function', name, args, return_type, line, file}
  - variable: {type: 'variable', name, value, line, file}
  - call: {type: 'call', name, args, line, file}

- **Edges**:
  - DEFINES: file -> (function|variable)
  - CALLS: call -> function
  - DATA_FLOWS_TO: variable -> variable

## Phase 4: Vulnerability Traversal Engine

### System Architecture

Extends Phase 3 with vulnerability scanning capabilities.

### Components

#### app/services/vulnerability_scanner.py
- Scans parsed files for vulnerabilities using LLM.
- Returns list of vulnerabilities with type, description, and snippets.

#### tests/test_vulnerability_scanner.py
- Unit tests for vulnerability detection with mocked LLM.

### Vulnerability Detection

Vulnerabilities are detected using an LLM (OpenAI GPT) that analyzes the parsed AST data for each file. The LLM identifies security issues based on code patterns, context, and best practices, providing flexible and intelligent detection beyond hardcoded rules.

### Data Flow

1. Receive parsed files.
2. For each file, format AST data and send to LLM.
3. Parse LLM response for vulnerabilities.
4. Return structured vulnerability list.

### Output Schema

Each vulnerability:
- `type`: String describing the vulnerability type
- `description`: Detailed description of the issue
- `snippets`: List of relevant code snippet strings or mitigation

### Security Fixes README

After vulnerability scanning, if any issues are found, a `SECURITY_FIXES_README.md` is generated in the repository root with human-readable suggestions for each vulnerability, including all the above details.

## Phase 5: LLM Patch Generation

### System Architecture

Extends Phase 4 with AI-powered patch generation.

### Components

#### app/services/llm_patch_generator.py
- Integrates LangChain with OpenAI GPT models.
- Crafts structured prompts for vulnerability fixes.
- Parses JSON responses to extract patched code.
- Returns list of patches corresponding to vulnerabilities.

#### tests/test_llm_patch_generator.py
- Unit tests with mocked LLM responses.
- Verifies prompt construction and response parsing.

### Dependencies

- **LangChain**: Orchestrates LLM interactions.
- **LangChain-OpenAI**: OpenAI model integration (using GPT-3.5-turbo).

### Data Flow

1. Receive vulnerabilities from scanner.
2. For each vulnerability, format prompt with type, description, snippets.
3. Invoke LLM with structured instructions for JSON response.
4. Parse response to extract 'patched_code'.
5. Return list of patched code strings.

### Prompt Engineering

Prompt template ensures:
- Clear vulnerability context
- Description and snippets provided
- Strict JSON-only output format
- Example response structure

### Error Handling

- API key validation via environment variable.
- JSON parsing fallbacks for malformed responses.
- Graceful degradation with error messages.

### Future Extensions

- Support for other LLM providers.
- Batch processing optimizations.
- Patch validation and testing.