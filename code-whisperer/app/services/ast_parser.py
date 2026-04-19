import tree_sitter
from tree_sitter import Parser, Language
from tree_sitter_python import language
from typing import Dict, List, Any
import logging

def parse_file(file_path: str) -> Dict[str, List[Dict[str, Any]]]:
    """
    Parses a Python file using tree-sitter and extracts critical metadata.

    Args:
        file_path: Path to the Python file.

    Returns:
        Dictionary with 'functions', 'variables', 'calls' lists.

    Raises:
        ValueError: If parsing fails or file is invalid.
        FileNotFoundError: If file does not exist.
    """
    logging.info(f"Starting AST parsing for file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        logging.info(f"Successfully read file: {file_path}, {len(code)} characters")
    except FileNotFoundError:
        logging.error(f"File not found: {file_path}")
        raise FileNotFoundError(f"File not found: {file_path}")

    parser = Parser()
    parser.language = Language(language())
    logging.debug("Initialized tree-sitter parser for Python")
    tree = parser.parse(bytes(code, 'utf8'))
    logging.info("Parsed AST tree successfully")

    if tree.root_node.has_error:
        logging.error(f"Parse error in AST tree for file: {file_path}")
        raise ValueError(f"Failed to parse file: {file_path}")

    functions = []
    variables = []
    calls = []

    logging.info("Starting extraction of functions, variables, and calls from AST")

    def extract_functions(node):
        if node.type == 'function_definition':
            func = {'name': None, 'args': [], 'return_type': None, 'line': None}
            for child in node.children:
                if child.type == 'identifier' and not func['name']:
                    func['name'] = code[child.start_byte:child.end_byte]
                    func['line'] = child.start_point[0] + 1
                elif child.type == 'parameters':
                    args = []
                    for param in child.children:
                        if param.type == 'identifier':
                            args.append(code[param.start_byte:param.end_byte])
                    func['args'] = args
            if func['name']:
                functions.append(func)
        for child in node.children:
            extract_functions(child)

    def extract_variables(node):
        if node.type == 'assignment':
            left = node.child_by_field_name('left')
            right = node.child_by_field_name('right')
            if left and left.type == 'identifier':
                var = {
                    'name': code[left.start_byte:left.end_byte],
                    'line': left.start_point[0] + 1,
                    'value': None
                }
                if right and right.type == 'string':
                    var['value'] = code[right.start_byte:right.end_byte].strip('"\'')
                variables.append(var)
        for child in node.children:
            extract_variables(child)

    def extract_calls(node):
        if node.type == 'call':
            func = node.child_by_field_name('function')
            if func and func.type == 'identifier':
                call = {
                    'name': code[func.start_byte:func.end_byte],
                    'line': func.start_point[0] + 1,
                    'args': []
                }
                args_node = node.child_by_field_name('arguments')
                if args_node:
                    for arg in args_node.children:
                        if arg.type in ('identifier', 'string'):
                            call['args'].append(code[arg.start_byte:arg.end_byte])
                calls.append(call)
        for child in node.children:
            extract_calls(child)

    extract_functions(tree.root_node)
    extract_variables(tree.root_node)
    extract_calls(tree.root_node)

    logging.info(f"Extraction complete: {len(functions)} functions, {len(variables)} variables, {len(calls)} calls found")
    return {
        'functions': functions,
        'variables': variables,
        'calls': calls
    }