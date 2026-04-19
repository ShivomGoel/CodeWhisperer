import os
import json
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from typing import List, Dict

def generate_patches(vulnerabilities: List[Dict]) -> List[str]:
    """
    Generate patches for vulnerabilities using LLM.

    Args:
        vulnerabilities: List of vulnerability dicts from scanner.

    Returns:
        List of patched code strings.
    """
    if not vulnerabilities:
        return []

    llm = ChatOpenAI(
        model="gpt-3.5-turbo",
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0
    )

    prompt_template = ChatPromptTemplate.from_template(
        "You are a code security expert. Fix the following vulnerability in the code.\n\n"
        "Vulnerability type: {type}\n"
        "Description: {description}\n"
        "Code snippets: {snippets}\n\n"
        "Return ONLY a JSON object with the key 'patched_code' containing the fixed code block.\n"
        "Example: {{\"patched_code\": \"safe_code()\"}}"
    )

    patches = []
    for vuln in vulnerabilities:
        prompt = prompt_template.format(
            type=vuln['type'],
            description=vuln.get('description', ''),
            snippets='\n'.join(vuln.get('snippets', []))
        )
        response = llm.invoke(prompt)
        try:
            result = json.loads(response.content.strip())
            patches.append(result['patched_code'])
        except (json.JSONDecodeError, KeyError):
            patches.append("Error: Could not parse LLM response")
    return patches