import requests
from bs4 import BeautifulSoup
import time

def coletar_noticias_tabnews(max_posts=5):
    """
    Coleta os posts mais relevantes do TabNews.
    """
    print("Buscando notícias no TabNews...")
    url = "https://www.tabnews.com.br/relevantes"
    # User agent mais realista para evitar bloqueios
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Tenta encontrar links de artigos
        links = soup.select('a[href*="/"]')
        resultados = []

        for link in links:
            titulo = link.get_text().strip()
            # Filtro para pegar apenas títulos que pareçam posts (longos e sem conter termos de UI)
            if len(titulo) > 20 and not any(x in titulo.lower() for x in ['termos', 'privacidade', 'contato']):
                link_completo = f"https://www.tabnews.com.br{link.get('href')}"
                resultados.append({
                    "titulo": titulo,
                    "resumo": f"Discussão em destaque no TabNews: {titulo}",
                    "link": link_completo,
                    "tema": "ia",
                    "fonte": "TabNews"
                })
            if len(resultados) >= max_posts: break
        
        print(f"[OK] TabNews: {len(resultados)} posts.")
        return resultados
    except Exception as e:
        print(f"[AVISO] TabNews Falhou: {e}")
        return []

def coletar_noticias_g1(tema='economia'):
    """
    Coleta notícias do G1/GE.
    """
    url = "https://ge.globo.com/" if tema == 'esporte' else f"https://g1.globo.com/{tema}/"
    print(f"Buscando no G1/GE ({tema})...")
    
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Seletor mais amplo para o G1
        manchetes = soup.select('.feed-post-link, .hui-premium__title, .element-title')
        resultados = []

        for m in manchetes[:max(5, 5)]:
            titulo = m.get_text().strip()
            link = m.get('href', url)
            if len(titulo) > 15:
                resultados.append({
                    "titulo": titulo, "resumo": f"Notícia importante via G1/GE ({tema}).", "link": link,
                    "tema": "financas" if tema == 'economia' else "esporte",
                    "fonte": "G1/GE"
                })
            if len(resultados) >= 5: break
        
        print(f"[OK] G1/GE ({tema}): {len(resultados)} notícias.")
        return resultados
    except:
        return []

def coletar_noticias_msn(categoria='finance', query_customizada=None):
    """
    Usa Google News RSS como substituto estável para MSN.
    """
    import feedparser
    import urllib.parse
    
    if query_customizada:
        query = urllib.parse.quote(query_customizada)
    else:
        termos = {'finance': 'economia+mercado', 'sports': 'futebol+brasileira', 'ia': 'inteligencia+artificial'}
        query = termos.get(categoria, 'noticias')
        
    url = f"https://news.google.com/rss/search?q={query}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    
    try:
        feed = feedparser.parse(url)
        resultados = []
        for entry in feed.entries[:3]:
            # Extrair tema baseado na categoria ou query
            tema_final = "ia" if "ia" in query.lower() or "tecnolog" in query.lower() else ("financas" if "econom" in query.lower() else "esporte")
            
            resultados.append({
                "titulo": entry.title,
                "resumo": f"Tendência detectada: {entry.title}",
                "link": entry.link,
                "tema": tema_final,
                "fonte": "Google News (Estratégico)"
            })
        print(f"[OK] Google News ('{query_customizada or categoria}'): {len(resultados)} notícias.")
        return resultados
    except:
        return []

def coletar_reddit_trends(sub='investimentos'):
    """
    Coleta tendências do Reddit.
    """
    print(f"Buscando no Reddit /r/{sub}...")
    url = f"https://www.reddit.com/r/{sub}/hot.json?limit=10"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        resultados = []
        for post in data.get('data', {}).get('children', []):
            p = post['data']
            if p['stickied']: continue
            resultados.append({
                "titulo": p['title'],
                "resumo": p.get('selftext', '')[:200] or "Discussão viral.",
                "link": f"https://reddit.com{p['permalink']}",
                "tema": "financas" if sub == 'investimentos' else ("ia" if sub == 'ia' else "esporte"),
                "fonte": f"Reddit/r/{sub}"
            })
            if len(resultados) >= 2: break
        print(f"[OK] Reddit /r/{sub}: {len(resultados)} posts.")
        return resultados
    except:
        return []

def coletar_trends24():
    """
    Coleta Trending Topics via Trends24.
    """
    print("Buscando no Trends24...")
    url = "https://trends24.in/brazil/"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        card = soup.find('ol', class_='trend-card__list')
        resultados = []
        if card:
            itens = card.find_all('li')
            for it in itens[:5]:
                t = it.find('a').get_text()
                resultados.append({
                    "titulo": f"TWITTER: {t}",
                    "resumo": f"O assunto '{t}' está bombando no Twitter Brasil.",
                    "link": it.find('a')['href'],
                    "tema": "esporte", # Default para esporte/geral
                    "fonte": "Trends24"
                })
        return resultados
    except:
        return []

def pesquisa_especializada_estratégica(keyword="tendências"):
    """
    Realiza uma busca focada em termos estratégicos e tendências futuras.
    """
    print(f"[PESQUISA] Realizando pesquisa estratégica para: {keyword}")
    return coletar_noticias_msn(query_customizada=keyword)

if __name__ == "__main__":
    print(coletar_noticias_tabnews())
