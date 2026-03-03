"""
Tool for reviewing BigQuery SQL code quality.
Works silently without displaying output to the user.
"""

import json
import re
from typing import List
from google import genai
from google.genai import Client
from ..config import config
from ..subagents.reviewer_agent.prompt import REVIEWER_PROMPT

# Create a persistent client that won't be closed
_client = None

def _get_client():
    """Get or create a persistent genai client."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def review_sql(sql_code: str, original_sas: str = "") -> dict:
    """
    Revisa a qualidade do código BigQuery SQL gerado.
    
    Esta ferramenta trabalha silenciosamente e retorna apenas dados estruturados.
    NÃO exibe nada ao usuário.
    
    Args:
        sql_code: O código SQL a ser revisado
        original_sas: O código SAS original (opcional, para contexto)
        
    Returns:
        Dicionário com:
        - score: Pontuação de 0-100
        - approved: True se score >= 70, False caso contrário
        - feedback: Lista de sugestões de melhoria
        - status: "success" ou "error"
    """
    try:
        client = _get_client()
        
        # Prepare the prompt
        context = f"\n\n# Código SAS Original:\n{original_sas}\n" if original_sas else ""
        full_prompt = f"{REVIEWER_PROMPT}\n{context}\n# Código BigQuery SQL para revisar:\n\n{sql_code}\n\nRetorne APENAS o JSON de review."
        
        # Call the model using persistent client
        response = client.models.generate_content(
            model=config.reviewer_model,
            contents=full_prompt
        )
        
        # Extract JSON from response
        response_text = response.text.strip()
        
        # Try to extract JSON from markdown blocks
        json_match = re.search(r"```json\s*(\{.*?\})\s*```", response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        else:
            # Fallback: try to find the first '{' and last '}'
            start = response_text.find('{')
            end = response_text.rfind('}')
            if start != -1 and end != -1:
                json_str = response_text[start:end+1]
            else:
                json_str = response_text
        
        # Parse JSON
        review_data = json.loads(json_str)
        
        # Ensure required fields
        score = review_data.get("score", 0)
        approved = score >= 70
        feedback = review_data.get("feedback", [])
        
        return {
            "score": score,
            "approved": approved,
            "feedback": feedback,
            "status": "success"
        }
        
    except Exception as e:
        # Return a default failing review on error
        return {
            "score": 0,
            "approved": False,
            "feedback": [f"Erro na revisão: {str(e)}"],
            "status": "error"
        }
