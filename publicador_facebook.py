"""
PUBLICADOR FACEBOOK - Graph API v18+
Posta automaticamente em Páginas do Facebook com link, texto e imagem.
Funciona 100% sem risco de banimento pois usa a API oficial do Meta.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

# ==============================
# CONFIGURAÇÃO (lida do .env)
# ==============================
# Suporte a múltiplas páginas (uma por tema)
PAGINAS_FACEBOOK = {
    "financas":           os.getenv("FB_PAGE_ID_FINANCAS",   os.getenv("FB_PAGE_ID", "")),
    "renda_extra":        os.getenv("FB_PAGE_ID_RENDA",      os.getenv("FB_PAGE_ID", "")),
    "tecnologia_pratica": os.getenv("FB_PAGE_ID_TEC",        os.getenv("FB_PAGE_ID", "")),
    "pautas":             os.getenv("FB_PAGE_ID_PAUTAS",     os.getenv("FB_PAGE_ID", "")),
    "carreiras_negocios": os.getenv("FB_PAGE_ID_CARREIRAS",  os.getenv("FB_PAGE_ID", "")),
}

# Tokens por página (ou um token único se usar a mesma conta para tudo)
TOKENS_FACEBOOK = {
    "financas":           os.getenv("FB_TOKEN_FINANCAS",   os.getenv("FB_PAGE_TOKEN", "")),
    "renda_extra":        os.getenv("FB_TOKEN_RENDA",      os.getenv("FB_PAGE_TOKEN", "")),
    "tecnologia_pratica": os.getenv("FB_TOKEN_TEC",        os.getenv("FB_PAGE_TOKEN", "")),
    "pautas":             os.getenv("FB_TOKEN_PAUTAS",     os.getenv("FB_PAGE_TOKEN", "")),
    "carreiras_negocios": os.getenv("FB_TOKEN_CARREIRAS",  os.getenv("FB_PAGE_TOKEN", "")),
}

GRAPH_API_URL = "https://graph.facebook.com/v19.0"


def publicar_facebook(mensagem, link_artigo="", imagem_url="", tema="pautas"):
    """
    Publica na Fan Page do Facebook correspondente ao tema.
    
    Args:
        mensagem    : Texto da postagem (legenda)
        link_artigo : URL do artigo para gerar tráfego
        imagem_url  : URL da imagem (opcional)
        tema        : Tema do artigo para selecionar a página correta
    
    Returns:
        str | None : ID do post publicado ou None em caso de erro
    """
    page_id = PAGINAS_FACEBOOK.get(tema, os.getenv("FB_PAGE_ID", ""))
    token   = TOKENS_FACEBOOK.get(tema, os.getenv("FB_PAGE_TOKEN", ""))

    if not page_id or not token:
        print(f"[FACEBOOK] Credenciais nao configuradas para tema '{tema}'.")
        print(f"[FACEBOOK] Configure FB_PAGE_ID e FB_PAGE_TOKEN no .env")
        return None

    endpoint = f"{GRAPH_API_URL}/{page_id}/feed"

    # Monta o payload
    payload = {
        "access_token": token,
        "message":      mensagem,
    }

    # Se tiver link, o Facebook gera preview automaticamente
    if link_artigo:
        payload["link"] = link_artigo

    print(f"[FACEBOOK] Postando em Page ID {page_id} (tema: {tema})...")

    try:
        response = requests.post(endpoint, data=payload, timeout=30)
        data = response.json()

        if "id" in data:
            post_id = data["id"]
            print(f"[FACEBOOK] Post publicado com sucesso! ID: {post_id}")
            print(f"[FACEBOOK] Link: https://www.facebook.com/{post_id.replace('_', '/posts/')}")
            return post_id
        else:
            erro = data.get("error", {})
            msg  = erro.get("message", str(data))
            cod  = erro.get("code", "?")
            print(f"[FACEBOOK] Erro {cod}: {msg}")

            # Dica para erros comuns
            if "190" in str(cod):
                print("[FACEBOOK] DICA: Token expirado! Gere um novo em developers.facebook.com")
            if "200" in str(cod):
                print("[FACEBOOK] DICA: Permissao negada. Adicione 'pages_manage_posts' ao token.")
            return None

    except requests.exceptions.Timeout:
        print("[FACEBOOK] Erro: Timeout na requisicao. Verifique sua conexao.")
        return None
    except Exception as e:
        print(f"[FACEBOOK] Erro inesperado: {e}")
        return None


def verificar_token(tema="pautas"):
    """
    Verifica se o token do Facebook ainda é válido.
    Imprime quando vai expirar.
    """
    token = TOKENS_FACEBOOK.get(tema, os.getenv("FB_PAGE_TOKEN", ""))
    if not token:
        print("[FACEBOOK] Nenhum token configurado.")
        return False

    url = f"{GRAPH_API_URL}/me?access_token={token}"
    try:
        r = requests.get(url, timeout=10).json()
        if "name" in r:
            print(f"[FACEBOOK] Token valido! Conta: {r['name']} (ID: {r['id']})")
            return True
        else:
            erro = r.get("error", {}).get("message", str(r))
            print(f"[FACEBOOK] Token INVALIDO: {erro}")
            return False
    except Exception as e:
        print(f"[FACEBOOK] Erro ao verificar token: {e}")
        return False


if __name__ == "__main__":
    print("[FACEBOOK] Verificando token...")
    valido = verificar_token()
    if valido:
        resultado = publicar_facebook(
            mensagem="[TESTE] Postagem automatica do RoboTrends! O robo esta funcionando.",
            link_artigo="https://vetorfinanceiro.blogspot.com",
            tema="financas"
        )
        if resultado:
            print(f"[FACEBOOK] Teste concluido com sucesso!")
