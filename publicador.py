import requests
import os
from requests.auth import HTTPBasicAuth

# Configuração via variáveis de ambiente (MELHOR PRÁTICA)
# Se não estiver definido, usa valores de teste
WP_URL = os.getenv("WP_URL", "https://SEUSITE.com/wp-json/wp/v2/posts")
WP_USER = os.getenv("WP_USER", "SEU_USUARIO")
WP_PASS = os.getenv("WP_PASS", "SUA_SENHA_DE_APLICACAO")


def upload_media(caminho_imagem):
    """
    Faz upload de uma imagem para o WordPress e retorna o ID da mídia.
    """
    if "SEUSITE.com" in WP_URL: return None
    
    url_midia = WP_URL.replace("/posts", "/media")
    nome_arquivo = os.path.basename(caminho_imagem)
    
    headers = {
        'Content-Disposition': f'attachment; filename={nome_arquivo}',
        'Content-Type': 'image/png',
    }
    
    try:
        with open(caminho_imagem, 'rb') as img:
            response = requests.post(
                url_midia,
                data=img,
                headers=headers,
                auth=HTTPBasicAuth(WP_USER, WP_PASS),
                timeout=60
            )
            
            if response.status_code in [200, 201]:
                return response.json().get('id')
    except Exception as e:
        print(f"❌ Erro ao subir imagem para WordPress: {e}")
    
    return None

def publicar(titulo, conteudo, categoria=None, imagem_local=None):
    
    # Se a URL for a padrão de exemplo, simulamos o sucesso
    if "SEUSITE.com" in WP_URL:
        print(f"[WP SIMULADO] Artigo: {titulo}")
        return True

    post = {
        "title": titulo,
        "content": conteudo,
        "status": "publish"
    }
    
    if categoria:
        post["categories"] = [categoria]

    #Upload de Imagem de Destaque
    if imagem_local and os.path.exists(imagem_local):
        media_id = upload_media(imagem_local)
        if media_id:
            post["featured_media"] = media_id

    try:
        response = requests.post(
            WP_URL,
            json=post,
            auth=HTTPBasicAuth(WP_USER, WP_PASS),
            timeout=30
        )
        return response.status_code in [200, 201]
    except Exception as e:
        print(f"Erro WordPress: {e}")
        return False


def ja_publicado_wp(titulo):
    
    if "SEUSITE.com" in WP_URL:
        return False

    search_url = WP_URL + "?search=" + titulo

    try:
        response = requests.get(
            search_url,
            auth=HTTPBasicAuth(WP_USER, WP_PASS),
            timeout=10
        )

        if response.status_code == 200:
            posts = response.json()
            if len(posts) > 0:
                return True
    except requests.exceptions.RequestException:
        pass

    return False
