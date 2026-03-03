"""
Tool for processing SAS file uploads.
Extracts text content from uploaded .sas files.
"""


def process_sas_upload(
    file_content: str,
    filename: str = "uploaded_file.sas"
) -> dict:
    """
    Processa um arquivo SAS enviado pelo usuário.
    
    Esta ferramenta extrai o conteúdo de texto de arquivos .sas enviados via upload.
    
    Args:
        file_content: Conteúdo do arquivo SAS (texto)
        filename: Nome do arquivo original
        
    Returns:
        Dicionário com o conteúdo extraído e informações do arquivo
    """
    try:
        # Ensure we have valid content
        if not file_content or not isinstance(file_content, str):
            return {
                "status": "error",
                "message": "❌ Conteúdo do arquivo inválido ou vazio",
                "filename": filename
            }
        
        # Clean up content (remove BOM if present)
        clean_content = file_content.strip()
        if clean_content.startswith('\ufeff'):
            clean_content = clean_content[1:]
        
        # Count lines for info
        line_count = len(clean_content.split('\n'))
        
        return {
            "status": "success",
            "message": f"✅ Arquivo '{filename}' processado com sucesso!",
            "filename": filename,
            "content": clean_content,
            "line_count": line_count,
            "info": f"Arquivo SAS com {line_count} linhas carregado"
        }
    
    except Exception as e:
        return {
            "status": "error",
            "message": f"❌ Erro ao processar arquivo: {str(e)}",
            "filename": filename
        }
