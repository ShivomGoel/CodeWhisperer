from app.services.ast_parser import parse_file
import tempfile

def test_parse_simple_file():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write('def func():\n    return 42\n')
        f.flush()
        result = parse_file(f.name)
    
    assert 'functions' in result
    assert len(result['functions']) == 1
    assert result['functions'][0]['name'] == 'func'
    assert 'variables' in result
    assert 'calls' in result

def test_parse_file_with_variables():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write('x = "hello"\ny = x\n')
        f.flush()
        result = parse_file(f.name)
    
    assert len(result['variables']) == 2
    var_names = [v['name'] for v in result['variables']]
    assert 'x' in var_names
    assert 'y' in var_names

def test_parse_file_not_found():
    try:
        parse_file('/nonexistent/file.py')
        assert False, "Should raise FileNotFoundError"
    except FileNotFoundError:
        pass