import requests
import os
from bs4 import BeautifulSoup
import re

def buscar_imagem_relacionada(url_noticia, fallback_query):
    """
    Tenta encontrar uma imagem real da notícia via Open Graph ou fallback para Busca de Imagens.
    """
    # 1. TENTA SCRAPING DO SITE ORIGINAL (Se for uma URL válida)
    if url_noticia and "http" in url_noticia and "twitter.com" not in url_noticia:
        try:
            header = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            res = requests.get(url_noticia, headers=header, timeout=8)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, "html.parser")
                
                # Open Graph
                og = soup.find("meta", property="og:image")
                if og and og.get("content"): return og["content"]
                
                # Twitter Card
                tw = soup.find("meta", attrs={"name": "twitter:image"})
                if tw and tw.get("content"): return tw["content"]
                
                # Primeira imagem grande
                for img in soup.find_all("img"):
                    src = img.get("src")
                    if src and (".jpg" in src or ".png" in src) and "logo" not in src.lower():
                        return src if src.startswith("http") else f"https:{src}"
        except:
            pass

    # 2. SE FALHAR, retorna None para permitir busca por keywords da IA no gerador
    return None

def buscar_imagem_web_pro(query):
    """
    Nova busca eficiente usando DuckDuckGo (API de busca de imagens)
    """
    try:
        url = "https://duckduckgo.com/assets/logo_social.png" # Placeholder para lógica real se necessário
        # Para um robô totalmente automático e gratuito, o Unsplash Source é a melhor API estável.
        # Mas vamos refinar a query para ser mais específica
        tags = query.replace(" ", ",")
        return f"https://source.unsplash.com/featured/1200x675/?{tags}"
    except:
        return None

def baixar_imagem(url, nome_arquivo):
    """
    Baixa uma imagem da internet para uso local.
    """
    try:
        header = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        res = requests.get(url, headers=header, timeout=15)
        if res.status_code == 200:
            os.makedirs("imagens_geradas", exist_ok=True)
            caminho = os.path.join("imagens_geradas", f"{nome_arquivo}.png")
            with open(caminho, "wb") as f:
                f.write(res.content)
            return caminho
    except Exception as e:
        print(f"Erro ao baixar imagem: {e}")
    return None
