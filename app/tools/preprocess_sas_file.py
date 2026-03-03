"""
Tool for preprocessing SAS file uploads before LLM processing.
Extracts and validates text content from .sas files.
"""

from pathlib import Path
from google.genai import types


def preprocess_sas_file(
    file_path: str = None,
    file_content: str = None,
    filename: str = "uploaded_file.sas"
) -> dict:
    """
    Pré-processa arquivos .sas antes do envio para a LLM.
    
    Esta ferramenta extrai e valida o conteúdo de arquivos SAS, garantindo que
    o texto esteja limpo e pronto para processamento.
    
    Args:
        file_path: Caminho para o arquivo .sas (opcional)
        file_content: Conteúdo do arquivo como string (opcional)
        filename: Nome do arquivo original
        
    Returns:
        Dicionário com o conteúdo processado e metadados
    """
    try:
        # Read content from file path if provided
        if file_path and not file_content:
            path = Path(file_path)
            if not path.exists():
                return {
                    "status": "error",
                    "message": f"❌ Arquivo não encontrado: {file_path}",
                    "filename": filename
                }
            
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                file_content = f.read()
        
        # Validate content
        if not file_content or not isinstance(file_content, str):
            return {
                "status": "error",
                "message": "❌ Conteúdo do arquivo inválido ou vazio",
                "filename": filename
            }
        
        # Clean up content
        clean_content = file_content.strip()
        
        # Remove BOM if present
        if clean_content.startswith('\ufeff'):
            clean_content = clean_content[1:]
        
        # Remove null bytes
        clean_content = clean_content.replace('\x00', '')
        
        # Normalize line endings
        clean_content = clean_content.replace('\r\n', '\n').replace('\r', '\n')
        
        # Count lines and characters for metadata
        line_count = len(clean_content.split('\n'))
        char_count = len(clean_content)
        
        # Detect if content looks like SAS code
        sas_keywords = ['data', 'proc', 'run', 'set', 'merge', 'by', 'where', 'if', 'then', 'else']
        content_lower = clean_content.lower()
        has_sas_keywords = any(keyword in content_lower for keyword in sas_keywords)
        
        if not has_sas_keywords:
            return {
                "status": "warning",
                "message": f"⚠️ Arquivo '{filename}' processado, mas não parece conter código SAS",
                "filename": filename,
                "content": clean_content,
                "line_count": line_count,
                "char_count": char_count,
                "info": f"Arquivo com {line_count} linhas e {char_count} caracteres"
            }
        
        return {
            "status": "success",
            "message": f"✅ Arquivo '{filename}' processado com sucesso!",
            "filename": filename,
            "content": clean_content,
            "line_count": line_count,
            "char_count": char_count,
            "info": f"Código SAS com {line_count} linhas e {char_count} caracteres carregado"
        }
    
    except UnicodeDecodeError:
        return {
            "status": "error",
            "message": f"❌ Erro de codificação ao ler arquivo '{filename}'. Tente salvar o arquivo em UTF-8.",
            "filename": filename
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"❌ Erro ao processar arquivo: {str(e)}",
            "filename": filename
        }
