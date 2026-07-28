"""
JSON Helper — Extracts structured JSON from LLM responses.

LLMs sometimes wrap output in markdown code blocks or include extra text.
This helper attempts multiple extraction strategies so the pipeline is robust.
"""

import json
import re
from typing import Any, Dict


def extract_json(text: str) -> Dict[str, Any]:
    """
    Attempt to extract a JSON object from an LLM response string.

    Strategies (in order):
    1. Direct JSON parse
    2. Extract from ```json ... ``` markdown block
    3. Extract from ``` ... ``` markdown block
    4. Find first {...} block in text
    """
    text = text.strip()

    # Strategy 1 — direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Strategy 2 — ```json code block
    json_md_match = re.search(r"```json\s*([\s\S]*?)\s*```", text)
    if json_md_match:
        try:
            return json.loads(json_md_match.group(1))
        except json.JSONDecodeError:
            pass

    # Strategy 3 — generic ``` code block
    code_block_match = re.search(r"```\s*([\s\S]*?)\s*```", text)
    if code_block_match:
        try:
            return json.loads(code_block_match.group(1))
        except json.JSONDecodeError:
            pass

    # Strategy 4 — first {...} in text
    brace_match = re.search(r"\{[\s\S]*\}", text)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError(
        f"[json_helper] Could not extract JSON from LLM response.\n"
        f"First 300 chars: {text[:300]}"
    )


def extract_json_list(text: str) -> list:
    """
    Attempt to extract a JSON array from an LLM response string.
    """
    text = text.strip()

    # Strategy 1 — direct parse
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass

    # Strategy 2 — ```json code block
    json_md_match = re.search(r"```json\s*([\s\S]*?)\s*```", text)
    if json_md_match:
        try:
            result = json.loads(json_md_match.group(1))
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass

    # Strategy 3 — first [...] array in text
    bracket_match = re.search(r"\[[\s\S]*\]", text)
    if bracket_match:
        try:
            result = json.loads(bracket_match.group(0))
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass

    raise ValueError(
        f"[json_helper] Could not extract JSON array from LLM response.\n"
        f"First 300 chars: {text[:300]}"
    )
