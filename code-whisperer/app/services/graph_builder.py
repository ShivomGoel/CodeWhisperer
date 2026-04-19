import networkx as nx
from typing import List, Dict, Any, Tuple
from io import BytesIO

def build_graph(ast_data_list: List[Tuple[str, Dict[str, List[Dict[str, Any]]]]]) -> nx.DiGraph:
    """
    Builds a networkx directed graph from AST data.

    Args:
        ast_data_list: List of (file_path, ast_dict) tuples.

    Returns:
        DiGraph with nodes for files, functions, variables, calls and edges for DEFINES, CALLS, DATA_FLOWS_TO.
    """
    graph = nx.DiGraph()

    for file_path, ast_dict in ast_data_list:
        # File node
        graph.add_node(file_path, type='file', name=file_path)

        # Function nodes
        for func in ast_dict.get('functions', []):
            func_copy = func.copy()
            if 'args' in func_copy and isinstance(func_copy['args'], list):
                func_copy['args'] = ','.join(func_copy['args'])
            for key in func_copy:
                if func_copy[key] is None:
                    func_copy[key] = ''
            func_node = f"{file_path}::{func['name']}"
            graph.add_node(func_node, type='function', file=file_path, **func_copy)
            graph.add_edge(file_path, func_node, type='DEFINES')

        # Variable nodes
        for var in ast_dict.get('variables', []):
            var_copy = var.copy()
            for key in var_copy:
                if var_copy[key] is None:
                    var_copy[key] = ''
            var_node = f"{file_path}::{var['name']}"
            graph.add_node(var_node, type='variable', file=file_path, **var_copy)
            graph.add_edge(file_path, var_node, type='DEFINES')

        # Call nodes and edges
        for call in ast_dict.get('calls', []):
            call_copy = call.copy()
            if 'args' in call_copy and isinstance(call_copy['args'], list):
                call_copy['args'] = ','.join(call_copy['args'])
            for key in call_copy:
                if call_copy[key] is None:
                    call_copy[key] = ''
            call_node = f"{file_path}::{call['name']}_call_{call['line']}"
            graph.add_node(call_node, type='call', file=file_path, **call_copy)
            # Find matching function
            for node in graph.nodes:
                if graph.nodes[node].get('type') == 'function' and graph.nodes[node]['name'] == call['name']:
                    graph.add_edge(call_node, node, type='CALLS')

    # DATA_FLOWS_TO: for variables where value is another variable name
    for var_node in list(graph.nodes):
        if graph.nodes[var_node].get('type') == 'variable':
            value = graph.nodes[var_node].get('value')
            if value:
                # Find if value matches another variable name
                for other_var in graph.nodes:
                    if graph.nodes[other_var].get('type') == 'variable' and graph.nodes[other_var]['name'] == value:
                        graph.add_edge(var_node, other_var, type='DATA_FLOWS_TO')

    return graph

def export_graph(graph: nx.DiGraph, file_path: str):
    """
    Exports the graph to GraphML format.

    Args:
        graph: The networkx graph.
        file_path: Path to save the GraphML file.
    """
    nx.write_graphml(graph, file_path)

def export_graphml_string(graph: nx.DiGraph) -> str:
    """
    Exports the graph to GraphML format as a string.

    Args:
        graph: The networkx graph.

    Returns:
        GraphML XML as string.
    """
    output = BytesIO()
    nx.write_graphml(graph, output)
    return output.getvalue().decode('utf-8')