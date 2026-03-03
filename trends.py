import requests
import feedparser
import time

def coletar_google_trends(regiao='p30'):
    """
    Coleta as tendências atuais do Google Trends via RSS.
    'p30' é o código para o Brasil na URL padrão do RSS Daily Trends.
    Para outros países: p1 (EUA), p27 (Portugal), etc.
    """
    print(f"Buscando tendências do Google Trends (Brasil)...")
    
    # URL corrigida para o formato padrão do RSS
    # Se geo=BR der 404, usamos o ID numérico/alfanumérico de região p30
    url = f"https://trends.google.com.br/trends/trendingsearches/daily/rss?geo=BR"
    
    # Segunda opção caso a primeira falhe (URL global com parâmetro de região)
    fallback_url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=BR"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7"
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        
        # Se der 404, tenta a fallback
        if response.status_code == 404 or response.status_code == 403:
            print("Tentando URL alternativa...")
            response = requests.get(fallback_url, headers=headers, timeout=15)

        if response.status_code != 200:
            print(f"Erro ao acessar Google Trends (HTTP {response.status_code})")
            return []

        feed = feedparser.parse(response.content)
        noticias_trends = []

        if not feed.entries:
            print("Nenhuma entrada encontrada no feed. Verificando estrutura...")
            return []

        for entry in feed.entries:
            # O campo de tráfego às vezes muda de nome no feedparser
            trafego = "N/A"
            if 'ht_approx_traffic' in entry:
                trafego = entry.ht_approx_traffic
            elif 'approx_traffic' in entry:
                trafego = entry.approx_traffic

            noticias_trends.append({
                "titulo": entry.title,
                "resumo": entry.description if hasattr(entry, 'description') else "",
                "link": entry.link,
                "trafego": trafego,
                "fonte": "Google Trends"
            })

        print(f"Sucesso! {len(noticias_trends)} tendências encontradas.")
        return noticias_trends

    except Exception as e:
        print(f"Falha na coleta de Trends: {e}")
        return []

if __name__ == "__main__":
    # Teste rápido de diagnóstico
    trends = coletar_google_trends()
    if trends:
        for t in trends[:5]:
            print(f"[TREND] {t['titulo']} ({t['trafego']})")
    else:
        print("Não foi possível obter dados. O Google pode estar bloqueando ou a URL mudou.")
