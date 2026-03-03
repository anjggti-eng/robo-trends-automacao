import feedparser
from openai import OpenAI
from collections import Counter

import os
from dotenv import load_dotenv

load_dotenv()

# ==============================
# CONFIGURAÇÃO
# ==============================

MODEL_NAME = os.getenv("LM_STUDIO_MODEL", "meta-llama-3-8b-instruct")
client = OpenAI(
    base_url=os.getenv("LM_STUDIO_URL", "http://127.0.0.1:1234/v1"),
    api_key="lm-studio",
    timeout=120.0
)

# ==============================
# PROMPT ROBÔ DE TRENDS
# ==============================

prompt_trends = """
Você é um analista de mídia especializado em detecção de tendências.

Analise a lista de títulos abaixo e identifique:

1) Principais temas recorrentes
2) Agrupamentos semânticos (títulos que tratam do mesmo assunto)
3) Frequência de cada tema
4) Intensidade da tendência

Classifique cada tendência como:
- baixa
- moderada
- quente
- explosiva

Critérios:
- Frequência de aparição
- Relevância pública
- Potencial de engajamento
- Impacto econômico/social/tecnológico

Para cada tendência identificada, retorne:

- Tema principal
- Palavras-chave associadas
- Frequência detectada
- Classificação da tendência
- Score de 0 a 10
- Sugestão de quantos artigos gerar
- Sugestão de ângulos editoriais

Retorne no formato estruturado:

TENDÊNCIA:
Tema:
Palavras-chave:
Frequência:
Classificação:
Score:
Sugestão de artigos:
Ângulos sugeridos:

LISTA DE TÍTULOS:
{lista_titulos}
"""

# ==============================
# GOOGLE NEWS RSS POR TEMA
# ==============================

FEEDS = {
    "financas": [
        "https://news.google.com/rss/search?q=cartão+de+crédito+empréstimo+investimentos&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=educação+financeira+finanças+pessoais&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=bolsa+de+valores+melhores+investimentos&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    ],
    "renda_extra": [
        "https://news.google.com/rss/search?q=trabalhar+home+office+renda+extra&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=aplicativos+ganhar+dinheiro+microtarefas&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=ganhar+dinheiro+online+vagas+remotas&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    ],
    "tecnologia_pratica": [
        "https://news.google.com/rss/search?q=como+usar+ChatGPT+negócios+automação&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=ferramentas+online+produtividade+ia&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=tutoriais+tecnologia+simples&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    ],
    "carreiras_negocios": [
        "https://news.google.com/rss/search?q=empreendedorismo+novos+negocios+franquias&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=vagas+emprego+carreira+liderança&hl=pt-BR&gl=BR&ceid=BR:pt-419",
        "https://news.google.com/rss/search?q=gestão+empresarial+dicas+sucesso&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    ]
}

# ==============================
# 1️⃣ AVALIAÇÃO DE QUALIDADE
# ==============================

def avaliar_qualidade(texto):

    prompt = f"""
Você é um editor-chefe experiente.

Avalie a relevância jornalística da notícia abaixo.

Critérios:
- Atualidade
- Impacto econômico ou social
- Interesse público
- Potencial analítico
- Potencial de engajamento

Dê uma nota de 0 a 10.
Responda apenas com o número.

NOTÍCIA:
{texto}
"""

    resposta = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=5
    )

    if resposta and resposta.choices:
        try:
            return float(resposta.choices[0].message.content.strip())
        except:
            return 5

    return 5

# ==============================
# 2️⃣ CLASSIFICAÇÃO DE TEMA
# ==============================

def classificar_tema(texto):
    """
    Classifica a notícia em um dos temas disponíveis no projeto.
    """
    prompt = f"""
Classifique a notícia abaixo em apenas UM dos temas:

- financas
- renda_extra
- tecnologia_pratica
- carreiras_negocios
- pautas

Responda apenas com o nome do tema escolhido:
financas, renda_extra, tecnologia_pratica, carreiras_negocios ou pautas.

NOTÍCIA:
{texto}
"""

    resposta = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_tokens=10
    )

    if resposta and resposta.choices:
        tema = resposta.choices[0].message.content.strip().lower()
        # Validação básica
        validos = ["financas", "renda_extra", "tecnologia_pratica", "carreiras_negocios", "pautas"]
        for v in validos:
            if v in tema: return v
        return "pautas" # Fallback para o blog principal

    return "pautas"

# ==============================
# 3️⃣ GERAR RESUMO BASE
# ==============================

def gerar_resumo(texto):

    prompt = f"""
Você é um jornalista sênior. Resuma a notícia abaixo em PORTUGUÊS (BRASIL).

Regras:
- Idioma: Português do Brasil.
- Máximo 5 linhas.
- Objetivo e sem opinião.
- Mantenha os fatos principais.

NOTÍCIA:
{texto}
"""

    resposta = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.5,
        max_tokens=200
    )

    if resposta and resposta.choices:
        return resposta.choices[0].message.content.strip()

    return texto[:500]

# ==============================
# 4️⃣ DETECÇÃO DE TENDÊNCIA
# ==============================

def detectar_tendencias(lista_noticias):

    palavras = []

    for noticia in lista_noticias:
        titulo = noticia["titulo"].lower()
        for palavra in titulo.split():
            if len(palavra) > 4:
                palavras.append(palavra)

    contador = Counter(palavras)
    return contador.most_common(5)

def detectar_tendencia_avancada(lista_noticias):
    """
    Usa IA para detectar tendências de forma inteligente e agrupada.
    """
    titulos = "\n".join([n["titulo"] for n in lista_noticias])
    
    prompt = prompt_trends.format(lista_titulos=titulos)
    
    resposta = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=800
    )
    
    return resposta.choices[0].message.content

# ==============================
# 5️⃣ COLETOR PRINCIPAL
# ==============================

def coletar_noticias(max_por_tema=10):
    """
    Coleta notícias dos feeds RSS de forma ultra rápida.
    Removeu-se as chamadas de IA (avaliação/classificação) desta fase para ganhar agilidade.
    """
    print(f"Coletando notícias via RSS (limite: {max_por_tema} por tema)...")
    noticias_coletadas = []

    for tema, feeds in FEEDS.items():
        contador = 0
        for url in feeds:
            try:
                feed = feedparser.parse(url)
                # Pega mais notícias para permitir clusters
                for entry in feed.entries[:20]: 
                    if contador >= max_por_tema:
                        break

                    titulo = entry.title
                    resumo = getattr(entry, "summary", "") or getattr(entry, "description", "")
                    
                    if not resumo or len(titulo) < 10:
                        continue

                    noticias_coletadas.append({
                        "titulo": titulo,
                        "resumo": f"Notícia coletada via RSS: {titulo}. Contexto: {resumo[:300]}",
                        "tema": tema,
                        "link": getattr(entry, "link", ""),
                        "fonte": "RSS Feed"
                    })
                    contador += 1
            except Exception as e:
                print(f"Erro ao ler feed {url}: {e}")
                continue

    # Detecção de tendências simples (baseada em palavras)
    tendencias = detectar_tendencias(noticias_coletadas)
    if tendencias:
        print("\n🔥 Tendências nas manchetes RSS:")
        for termo, freq in tendencias:
            print(f"- {termo}")
    
    return noticias_coletadas
