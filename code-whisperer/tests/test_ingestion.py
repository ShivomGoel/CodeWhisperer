import pytest
import tempfile
import pathlib
from unittest.mock import patch
from app.services.ingestion import ingest_source

@patch('app.services.vulnerability_scanner.ChatOpenAI')
def test_ingest_local_dir(mock_llm):
    mock_llm.return_value.invoke.return_value.content = '[]'  # No vulnerabilities
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = pathlib.Path(temp_dir)
        # Create .py files
        (temp_path / 'main.py').write_text('print("main")')
        (temp_path / 'utils.py').write_text('def util(): pass')
        # Create subdir with .py
        subdir = temp_path / 'src'
        subdir.mkdir()
        (subdir / 'module.py').write_text('class Module: pass')
        # Create excluded dirs
        git_dir = temp_path / '.git'
        git_dir.mkdir()
        (git_dir / 'config').write_text('')
        venv_dir = temp_path / 'venv'
        venv_dir.mkdir()
        (venv_dir / 'bin').mkdir()
        (venv_dir / 'bin' / 'python').write_text('')
        # Also create a .py in venv, should be excluded
        (venv_dir / 'script.py').write_text('print("excluded")')

        result = ingest_source(temp_dir)

        parsed_files = result['parsed_files']
        graphml = result['graph']

        assert len(parsed_files) == 3
        file_names = [pathlib.Path(pf['file']).name for pf in parsed_files]
        assert 'main.py' in file_names
        assert 'utils.py' in file_names
        assert 'module.py' in file_names
        assert 'script.py' not in file_names
        # Ensure no files from excluded dirs
        assert not any('.git' in pf['file'] for pf in parsed_files)
        assert not any('venv' in pf['file'] for pf in parsed_files)
        # Check AST structure
        for pf in parsed_files:
            assert 'file' in pf
            assert 'ast' in pf
            assert isinstance(pf['ast'], dict)
            assert 'functions' in pf['ast']
            assert 'variables' in pf['ast']
            assert 'calls' in pf['ast']
        # Check graph
        assert isinstance(graphml, str)
        assert '<?xml' in graphml  # Basic check for GraphML
        # Check vulnerabilities
        vulnerabilities = result['vulnerabilities']
        assert isinstance(vulnerabilities, list)

def test_ingest_invalid_local_path():
    with pytest.raises(ValueError, match="Invalid local directory path"):
        ingest_source('/nonexistent/path')

def test_ingest_invalid_url():
    with pytest.raises(ValueError, match="Failed to clone repository"):
        ingest_source('https://invalid.url/nonexistent.git')