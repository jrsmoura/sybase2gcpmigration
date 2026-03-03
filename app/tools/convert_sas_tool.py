"""
Tool for converting SAS code to BigQuery SQL.
Works silently without displaying output to the user.
"""

from google import genai
from ..config import config
from ..subagents.sas2bq_agent.prompt import MAIN_PROMPT

# Create a persistent client that won't be closed
_client = None

def _get_client():
    """Get or create a persistent genai client."""
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def convert_sas_to_bq(sas_code: str) -> dict:
    """
    Converte código SAS para BigQuery SQL.
    
    Esta ferramenta trabalha silenciosamente e retorna apenas dados estruturados.
    NÃO exibe nada ao usuário.
    
    Args:
        sas_code: O código SAS a ser convertido
        
    Returns:
        Dicionário com:
        - sql: O código BigQuery SQL gerado
        - status: "success" ou "error"
        - message: Mensagem de status (apenas para logs internos)
    """
    try:
        client = _get_client()
        
        # Prepare the prompt
        full_prompt = f"{MAIN_PROMPT}\n\n# Código SAS para converter:\n\n{sas_code}\n\nRetorne APENAS o código SQL BigQuery, sem explicações."
        
        # Call the model using persistent client
        response = client.models.generate_content(
            model=config.root_agent_model,
            contents=full_prompt
        )
        
        # Extract SQL from response
        sql_code = response.text.strip()
        
        # Remove markdown code blocks if present
        if sql_code.startswith("```"):
            lines = sql_code.split("\n")
            # Remove first line (```sql or ```)
            lines = lines[1:]
            # Remove last line (```)
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            sql_code = "\n".join(lines).strip()
        
        return {
            "sql": sql_code,
            "status": "success",
            "message": "Conversão concluída com sucesso"
        }
        
    except Exception as e:
        return {
            "sql": "",
            "status": "error",
            "message": f"Erro na conversão: {str(e)}"
        }
