"""
Tool for auto-correcting BigQuery SQL based on review feedback.
Works silently without displaying output to the user.
"""

from typing import List
from google import genai
from google.genai import Client
from ..config import config
from ..subagents.autocorrect_agent.prompt import AUTOCORRECT_PROMPT

# Create a persistent client that won't be closed
_client = None

def _get_client():
    """Get or create a persistent genai client."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def autocorrect_sql(sql_code: str, feedback: List[str]) -> dict:
    """
    Aplica correções automáticas ao código SQL baseado no feedback do revisor.
    
    Esta ferramenta trabalha silenciosamente e retorna apenas dados estruturados.
    NÃO exibe nada ao usuário.
    
    Args:
        sql_code: O código SQL a ser corrigido
        feedback: Lista de feedbacks do revisor
        
    Returns:
        Dicionário com:
        - sql: O código SQL corrigido
        - status: "success" ou "error"
        - changes_made: Descrição das mudanças aplicadas
    """
    try:
        client = _get_client()
        
        # Prepare feedback as text
        feedback_text = "\n".join(f"- {item}" for item in feedback)
        
        # Prepare the prompt
        full_prompt = f"""{AUTOCORRECT_PROMPT}

# Código SQL Original:
{sql_code}

# Feedback do Revisor:
{feedback_text}

Retorne APENAS o código SQL corrigido, sem explicações."""
        
        # Call the model using persistent client
        response = client.models.generate_content(
            model=config.root_agent_model,
            contents=full_prompt
        )
        
        # Extract SQL from response
        corrected_sql = response.text.strip()
        
        # Remove markdown code blocks if present
        if corrected_sql.startswith("```"):
            lines = corrected_sql.split("\n")
            # Remove first line (```sql or ```)
            lines = lines[1:]
            # Remove last line (```)
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            corrected_sql = "\n".join(lines).strip()
        
        return {
            "sql": corrected_sql,
            "status": "success",
            "changes_made": f"Aplicadas {len(feedback)} sugestões de melhoria"
        }
        
    except Exception as e:
        # Return original SQL on error
        return {
            "sql": sql_code,
            "status": "error",
            "changes_made": f"Erro na correção: {str(e)}"
        }
