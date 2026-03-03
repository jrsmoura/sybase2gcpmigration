"""
Tool for creating SQL file artifacts.
Uses ADK Artifacts when available, falls back to direct file creation.
"""

from pathlib import Path
from google.genai import types


def create_sql_file(
    filename: str,
    sql_content: str,
    description: str = "Arquivo SQL gerado pela conversão SAS para BigQuery"
) -> dict:
    """
    Cria um arquivo .sql para download.
    
    Use esta ferramenta quando o usuário solicitar a criação de um arquivo para download.
    
    Args:
        filename: Nome do arquivo SQL (ex: "customer_summary.sql")
        sql_content: O conteúdo SQL completo
        description: Descrição do arquivo
        
    Returns:
        Dicionário com status e informações do arquivo
    """
    # Ensure filename has .sql extension
    if not filename.endswith('.sql'):
        filename = f"{filename}.sql"
    
    # Prepare SQL content with header
    full_content = f"-- {description}\n"
    full_content += f"-- Gerado automaticamente pelo SAS2BQ Agent\n\n"
    full_content += sql_content
    
    # Create artifacts directory if it doesn't exist
    artifacts_dir = Path('.adk/artifacts')
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    
    # Write SQL file
    file_path = artifacts_dir / filename
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(full_content)
        
        return {
            "status": "success",
            "message": f"✅ Arquivo '{filename}' criado com sucesso!",
            "filename": filename,
            "filepath": str(file_path.absolute()),
            "download_info": "O arquivo está disponível em .adk/artifacts/ para download"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"❌ Erro ao criar arquivo: {str(e)}",
            "filename": filename
        }
