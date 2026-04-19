import networkx as nx
from app.services.graph_builder import build_graph, export_graphml_string

def test_build_graph():
    ast_data = [
        ('file.py', {
            'functions': [{'name': 'func', 'args': ['arg'], 'return_type': None, 'line': 1}],
            'variables': [{'name': 'var', 'value': 'value', 'line': 2}],
            'calls': [{'name': 'func', 'args': ['var'], 'line': 3}]
        })
    ]
    graph = build_graph(ast_data)
    
    assert 'file.py' in graph.nodes
    assert 'file.py::func' in graph.nodes
    assert 'file.py::var' in graph.nodes
    assert 'file.py::func_call_3' in graph.nodes
    assert ('file.py', 'file.py::func') in graph.edges
    assert ('file.py', 'file.py::var') in graph.edges
    assert ('file.py::func_call_3', 'file.py::func') in graph.edges

def test_export_graphml_string():
    graph = nx.DiGraph()
    graph.add_node('test', type='test')
    graphml = export_graphml_string(graph)
    assert isinstance(graphml, str)
    assert '<?xml' in graphml