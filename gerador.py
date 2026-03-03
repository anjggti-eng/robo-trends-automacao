from openai import OpenAI
import re
import json
import random
import datetime
import os
from utils import aplicar_estrategia_interlink

# ==============================
# CONFIGURAÇÃO LLM STUDIO
# ==============================

MODEL_NAME = os.getenv("LM_STUDIO_MODEL", "meta-llama-3-8b-instruct")
LM_STUDIO_URL = os.getenv("LM_STUDIO_URL", "http://127.0.0.1:1234/v1")

client = OpenAI(
    base_url=LM_STUDIO_URL,
    api_key="lm-studio",
    timeout=600.0 # Aumentado significativamente para evitar o erro de Timeout em geraçóes longas locais
)

# ==============================
# PROMPT GAMMA AI STYLE (PT-BR)
# ==============================

def prompt_jornalistico(tema, angulo, resumo, estilo="Guia Definitivo"):
    return f"""
Você é William John, autoridade em negócios e tecnologia. 
Crie um artigo 100% em PORTUGUÊS (BRASIL), ultra-estruturado no estilo "Gamma AI".

TEMA: {tema}
BASE: {resumo}

REGRAS DE OURO:
1. IDIOMA: Use apenas Português do Brasil.
2. SEM COMENTÁRIOS: Não escreva "CARD 1", "Título do Post" ou qualquer metarquitetura no corpo do texto. 
3. ESTRUTURA VISUAL: Divida o texto em seções claras usando H2, listas e citações.
4. SEM FONTES: Nunca mencione sites externos. Você é o mentor.
5. DENSIDADE: Mínimo de 1000 palavras. Explore detalhes técnicos e estratégicos.

ESTRUTURA SUGERIDA:
- Introdução impactante.
- O Problema Atual (H2)
- A Estratégia Técnica (H2)
- Passo a Passo Detalhado (H2)
- Insight Exclusivo de Mentor (blockquote)
- Checklist de Execução (lista)
- Conclusão e Próximos Passos (H2)

[IMAGE_KEY: Crie uma descrição visual detalhada e cinematográfica em INGLÊS para buscar no Unsplash. Ex: 'Modern minimalist home office with warm lighting, plant on desk, high quality photography, shallow depth of field']

ESTRUTURA DA RESPOSTA:
[IMAGE_KEY: descrição detalhada aqui]

--- METADADOS ---
TAGS: [Tags poderosas em PT-BR]
META_DESCRIPTION: [Descrição chamativa em PT-BR]

--- CONTEÚDO ---
[TÍTULO H1 EM PT-BR - Traduza ou adapte para um título impactante em Português-BR]
[CONTEÚDO COMPLETO EM HTML SEMÂNTICO]
"""

def converter_para_html_jornalistico(texto_ia, titulo_base, tags="", meta_descricao="", imagem_url=None, estilo="Guia Definitivo", tema="dicas"):
    agora = datetime.datetime.now()
    
    # Localização de Meses (Garante PT-BR independente do SO)
    meses_pt = {
        1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 
        5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto", 
        9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
    }
    data_hoje = f"{agora.day} de {meses_pt[agora.month]}, {agora.year}"
    
    config_estilos = {
        "Guia Passo a Passo": {"accent": "#2563eb", "bg": "#ffffff", "card_bg": "#f8fafc", "border": "#e2e8f0"},
        "Análise Estratégica": {"accent": "#0f172a", "bg": "#ffffff", "card_bg": "#f1f5f9", "border": "#cbd5e1"},
        "Mentalidade e Ganhos": {"accent": "#d97706", "bg": "#ffffff", "card_bg": "#fffbeb", "border": "#fde68a"}
    }
    st = config_estilos.get(estilo, config_estilos["Análise Estratégica"])

    # Extração de Query de Imagem Detalhada
    img_query = "professional luxury business background"
    match_img = re.search(r'\[IMAGE_KEY:\s*(.*?)\]', texto_ia, re.IGNORECASE)
    if match_img:
        img_query = match_img.group(1).strip()
        texto_ia = re.sub(r'\[IMAGE_KEY:.*?\]', '', texto_ia, flags=re.IGNORECASE)

    try:
        partes = texto_ia.split("--- CONTEÚDO ---")
        conteudo_limpo = partes[-1].strip() if len(partes) > 1 else texto_ia
    except:
        conteudo_limpo = texto_ia

    # Limpeza profunda
    conteudo_limpo = re.sub(r'\*\*', '', conteudo_limpo)
    conteudo_limpo = re.sub(r'CARD \d+:?|\[.*?\]', '', conteudo_limpo, flags=re.IGNORECASE)
    
    # Extração de Título (Tenta pegar a primeira linha se não houver H1)
    titulo_display = re.sub(r'\*\*', '', titulo_base)
    
    # 1. Tenta achar H1 real
    match_h1 = re.search(r'<h1>(.*?)</h1>', conteudo_limpo, re.IGNORECASE)
    if match_h1:
        titulo_display = match_h1.group(1).strip()
        corpo_html = re.sub(r'<h1>.*?</h1>', '', conteudo_limpo, count=1, flags=re.IGNORECASE)
    else:
        # 2. Se não tem H1, tenta ver se a primeira linha parece um título (curta e sem tags)
        linhas = [l.strip() for l in conteudo_limpo.split("\n") if l.strip()]
        if linhas and len(linhas[0]) < 100 and "<" not in linhas[0]:
            titulo_display = linhas[0]
            corpo_html = "\n".join(linhas[1:])
        else:
            corpo_html = conteudo_limpo

    # Transformação em Cards Gamma Style
    secoes = re.split(r'(<h2.*?>.*?</h2>)', corpo_html, flags=re.IGNORECASE)
    corpo_formatado = ""
    
    if secoes and not secoes[0].startswith("<h2"):
        intro = secoes.pop(0).strip()
        if intro:
            corpo_formatado += f"<div style='margin-bottom: 40px; font-size: 1.3rem; line-height: 1.8; color: #475569;'>{intro}</div>"

    for i in range(0, len(secoes), 2):
        if i + 1 < len(secoes):
            header = secoes[i]
            header_estilizado = re.sub(r'<h2(.*?)>(.*?)</h2>', rf"<h2\1 style='color: {st['accent']}; font-size: 1.8rem; margin-top: 0; margin-bottom: 20px; font-weight: 800; display: flex; align-items: center; gap: 10px;'><span style='width: 8px; height: 30px; background: {st['accent']}; border-radius: 4px;'></span>\2</h2>", header)
            
            content = secoes[i+1].strip()
            content = content.replace("<p>", "<p style='margin-bottom: 20px; font-size: 1.15rem; color: #334155; line-height: 1.7;'>")
            content = content.replace("<ul>", "<ul style='margin-bottom: 20px; padding-left: 0; list-style: none;'>")
            content = content.replace("<li>", f"<li style='margin-bottom: 12px; padding-left: 28px; position: relative; font-size: 1.1rem; color: #475569;'><span style='position: absolute; left: 0; color: {st['accent']}; font-weight: bold;'>→</span>")
            content = content.replace("<blockquote>", f"<blockquote style='background: {st['bg']}; color: {st['accent']}; padding: 25px; border-left: 5px solid {st['accent']}; margin: 25px 0; border-radius: 8px; font-style: italic; font-size: 1.25rem; font-weight: 600;'>")

            corpo_formatado += f"""
            <div style="background: {st['card_bg']}; border: 1px solid {st['border']}; border-radius: 16px; padding: 40px; margin-bottom: 30px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
                {header_estilizado}
                <div class="card-content">{content}</div>
            </div>
            """

    img_final = imagem_url if imagem_url else f"https://source.unsplash.com/featured/1200x675/?{img_query.replace(' ', ',')}"
    
    html = f"""
    <div style="background-color: {st['bg']}; color: #0f172a; font-family: 'Inter', sans-serif; padding: 60px 20px; line-height: 1.5;">
        <article style="max-width: 850px; margin: 0 auto;">
            <header style="margin-bottom: 60px;">
                <h1 style="color: #0f172a; font-size: 3.5rem; line-height: 1.1; margin: 0 0 25px 0; font-weight: 900; letter-spacing: -2px;">{titulo_display}</h1>
                <div style="display: flex; align-items: center; gap: 12px; color: #64748b;">
                    <span>Escrito por <strong>William John</strong></span>
                    <span>•</span>
                    <span>{data_hoje}</span>
                </div>
            </header>
            <div style="margin-bottom: 50px; border-radius: 20px; overflow: hidden; box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.1);">
                <img src="{img_final}" alt="{titulo_display}" style="width: 100%; display: block;">
            </div>
            {corpo_formatado}
            <footer style="margin-top: 60px; padding: 40px; background-color: {st['card_bg']}; border-radius: 20px; border: 1px solid {st['border']}; text-align: center;">
                <p style="color: #475569; font-size: 1.1rem;">Análise William John Global.</p>
                <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 20px;">
                    {" ".join([f"<span style='background: #fff; border: 1px solid {st['border']}; color: {st['accent']}; padding: 6px 14px; border-radius: 8px; font-size: 0.8rem; font-weight: 700;'>#{t.strip()}</span>" for t in tags.split(",") if t.strip()])}
                </div>
            </footer>
        </article>
    </div>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;700;900&display=swap" rel="stylesheet">
    """
    html = aplicar_estrategia_interlink(html, tema)
    return html, titulo_display

def gerar_artigo_jornalistico(titulo, resumo, tema, angulo=None, imagem_url=None):
    estilos = ["Guia Passo a Passo", "Análise Estratégica", "Mentalidade e Ganhos"]
    estilo_sorteado = random.choice(estilos)

    print(f"[INFO] Estruturando Artigo Gamma (PT-BR): {titulo}")
    
    try:
        prompt = prompt_jornalistico(tema, angulo, resumo, estilo=estilo_sorteado)
        
        resposta = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": "Você é William John. Mestre em conteúdo autoral e direto em Português-BR. Não cite fontes. Use densidade e estrutura Gamma AI."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=4000
        )

        if resposta and resposta.choices:
            raw_text = resposta.choices[0].message.content.strip()
            
            img_query = "professional luxury business background"
            match_img = re.search(r'\[IMAGE_KEY:\s*(.*?)\]', raw_text, re.IGNORECASE)
            if match_img:
                img_query = match_img.group(1).strip()

            tags = raw_text.split("TAGS:")[1].split("\n")[0].strip() if "TAGS:" in raw_text else ""
            meta_desc = raw_text.split("META_DESCRIPTION:")[1].split("\n")[0].strip() if "META_DESCRIPTION:" in raw_text else ""

            # Prioriza imagem da notícia se enviada, senão usa a query detalhada da IA
            final_img_url = imagem_url if imagem_url else f"https://source.unsplash.com/featured/1200x675/?{img_query.replace(' ', ',')}"

            html, titulo_ia_final = converter_para_html_jornalistico(
                raw_text, 
                titulo, 
                tags, 
                meta_desc, 
                imagem_url=final_img_url, 
                estilo=estilo_sorteado,
                tema=tema
            )
            
            return {
                "titulo": titulo,
                "titulo_ia": titulo_ia_final, # Título 100% em PT-BR gerado pela IA
                "conteudo": html,
                "tags": tags,
                "meta_descricao": meta_desc,
                "tema": tema
            }
    except Exception as e:
        print(f"[ERRO] Erro na Geração PT-BR: {e}")
        return None
