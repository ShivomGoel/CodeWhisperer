from unittest.mock import patch
from app.services.llm_patch_generator import generate_patches

@patch('app.services.llm_patch_generator.ChatOpenAI')
def test_generate_patches(mock_llm):
    mock_llm.return_value.invoke.return_value.content = '{"patched_code": "secure_func()"}'
    vulnerabilities = [{'type': 'test', 'description': 'test vuln', 'snippets': ['code']}]

    patches = generate_patches(vulnerabilities)

    assert len(patches) == 1
    assert patches[0] == 'secure_func()'

@patch('app.services.llm_patch_generator.ChatOpenAI')
def test_generate_patches_empty(mock_llm):
    patches = generate_patches([])

    assert patches == []

@patch('app.services.llm_patch_generator.ChatOpenAI')
def test_generate_patches_error(mock_llm):
    mock_llm.return_value.invoke.return_value.content = 'invalid json'
    vulnerabilities = [{'type': 'test', 'description': 'test vuln', 'snippets': ['code']}]

    patches = generate_patches(vulnerabilities)

    assert len(patches) == 1
    assert 'Error' in patches[0]