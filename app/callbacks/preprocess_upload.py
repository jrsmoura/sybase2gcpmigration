"""
Callback for preprocessing file uploads before LLM processing.
Intercepts .sas file uploads and converts them to text.
"""

from google.genai import types


def preprocess_file_upload_callback(callback_context, llm_request):
    """
    Callback que intercepta uploads de arquivos antes do envio para a LLM.
    
    Processa arquivos .sas e converte para texto plano para evitar erros de MIME type.
    
    This callback modifies the request to replace file uploads with text content.
    """
    try:
        # Check if there are any contents in the request
        if not hasattr(llm_request, 'contents') or not llm_request.contents:
            return None
        
        # Process each content
        for content in llm_request.contents:
            if not hasattr(content, 'parts') or not content.parts:
                continue
            
            # Check each part for file uploads
            for i, part in enumerate(content.parts):
                # Check if this is a file upload with inline_data
                if hasattr(part, 'inline_data') and part.inline_data:
                    mime_type = getattr(part.inline_data, 'mime_type', '')
                    
                    # Process .sas files or files with empty MIME type
                    if mime_type == '' or 'sas' in mime_type.lower() or mime_type == 'application/octet-stream':
                        data = part.inline_data.data
                        
                        # Decode to text
                        try:
                            if isinstance(data, bytes):
                                text_content = data.decode('utf-8', errors='ignore')
                            else:
                                text_content = str(data)
                            
                            # Clean content
                            text_content = text_content.strip()
                            if text_content.startswith('\ufeff'):
                                text_content = text_content[1:]
                            
                            # Replace the part with text
                            content.parts[i] = types.Part(text=text_content)
                            
                        except Exception as e:
                            print(f"Error decoding file: {e}")
                            # Keep original part if decoding fails
        
        # Return None to continue normal processing
        return None
        
    except Exception as e:
        print(f"Error in preprocess_file_upload_callback: {e}")
        return None
