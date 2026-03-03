import os
from datetime import timedelta
from dotenv import load_dotenv
from google.cloud import storage

# Carrega variáveis do .env
load_dotenv()

# Setup credentials path explicitly relative to this file
# This fixes issues where running from root dir makes ./credentials.json invalid
current_dir = os.path.dirname(os.path.abspath(__file__))
credentials_path = os.path.join(current_dir, "credentials.json")
if os.path.exists(credentials_path):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_path

def conectar_bucket():
    """
    Use this tool when you need to connect to the GCS bucket.
    """
    bucket_name = os.getenv("GCS_BUCKET_NAME")
    print(f"Conectando ao bucket: {bucket_name}")

    client = storage.Client()
    bucket = client.bucket(bucket_name)

    return bucket
    

def upload_arquivo(bucket, conteudo: str, nome: str):
    """
    Use this tool when the user ask for a link to download a single file or a set
    of files so you need to create a link to download them.

    Args:
        bucket: The GCS bucket to upload the file to.
        conteudo: The content of the file. This is the result of the conversion process.
        nome: The name of the file. This is the name of the file that will be used to download the file.
    """
    blob = bucket.blob(f"temp/{nome}")
    blob.upload_from_string(conteudo, content_type="text/plain; charset=utf-8")
    print(f"Upload concluído: temp/{nome}")

    return blob


def gerar_url_assinada(blob, minutos: int = 15):
    """
    Use this tool when the user ask for a link to download a single file or a set
    of files so you need to create a link to download them.

    Args:
        blob: The GCS blob to generate a signed URL for.
        minutos: The number of minutes the URL should be valid for.
    """
    url = blob.generate_signed_url(
        version="v4",
        expiration=timedelta(minutes=minutos),
        method="GET"
    )
    print(f"URL válida por {minutos} minutos:")
    print(url)

    return url


def listar_arquivos(bucket):
    """
    Use this tool when the user ask for a link to download a single file or a set
    of files so you need to create a link to download them.

    Args:
        bucket: The GCS bucket to list files from.
    """
    print("\nArquivos em temp/:")
    blobs = bucket.list_blobs(prefix="temp/")

    for blob in blobs:
        print(f"  - {blob.name} ({blob.size} bytes)")


def deletar_arquivo(blob):
    """
    Delet a file from the GCS bucket.

    Args:
        blob: The GCS blob to delete.
    """
    nome = blob.name
    blob.delete()
    print(f"Deletado: {nome}")





def create_download_link(conteudo: str, nome: str) -> str:
    """
    Creates a signed download link for the given content.
    Orchestrates connection, upload, and link generation.
    
    Args:
        conteudo: The content of the file.
        nome: The filename to use.

    Returns:
        The signed URL.
    """
    print(f"Iniciando criação de link para: {nome}")
    bucket = conectar_bucket()
    blob = upload_arquivo(bucket, conteudo, nome)
    url = gerar_url_assinada(blob)
    return url


# ===== TESTE =====
if __name__ == "__main__":
    print("=== Teste de integração com GCS ===\n")

    # 1. Conectar
    bucket = conectar_bucket()

    # 2. Upload
    conteudo = "Olá, este é um arquivo de teste!\nCriado via Python."
    blob = upload_arquivo(bucket, conteudo, "teste.txt")

    # 3. Gerar URL
    url = gerar_url_assinada(blob, minutos=5)

    # 4. Listar
    listar_arquivos(bucket)

    # 5. Deletar (descomente para testar)
    # deletar_arquivo(blob)

    print("\n=== Teste concluído ===")