from openai import OpenAI
import re
import json
import os
from dotenv import load_dotenv

load_dotenv()

# CONFIGURAÇÃO LLM
MODEL_NAME = os.getenv("LM_STUDIO_MODEL", "meta-llama-3-8b-instruct")
client = OpenAI(
    base_url=os.getenv("LM_STUDIO_URL", "http://127.0.0.1:1234/v1"),
    api_key="lm-studio",
    timeout=600.0
)

# ==============================
# MAPA DE BLOGS (URL por tema)
# ==============================
MAPA_URLS_BLOGS = {
    "financas":          os.getenv("BLOG_URL_FINANCAS",  "https://vetorfinanceiro.blogspot.com"),
    "renda_extra":       os.getenv("BLOG_URL_RENDA",     "https://rotadarenda.blogspot.com"),
    "tecnologia_pratica":os.getenv("BLOG_URL_TEC",       "https://impulsotech.blogspot.com"),
    "pautas":            os.getenv("BLOG_URL_PAUTAS",    "https://noticiasquentinhaspravoce.blogspot.com"),
    "carreiras_negocios":os.getenv("BLOG_URL_CARREIRAS", "https://carreirasenegocios.blogspot.com"),
}

NOMES_BLOGS = {
    "financas":          "Vetor Financeiro",
    "renda_extra":       "Rota da Renda",
    "tecnologia_pratica":"Impulso Tech",
    "pautas":            "Quentinhas do Dia",
    "carreiras_negocios":"Carreiras e Negocios",
}

def obter_url_blog(tema):
    """Retorna a URL do blog correspondente ao tema."""
    return MAPA_URLS_BLOGS.get(tema, os.getenv("BLOG_URL_PAUTAS", "https://noticiasquentinhaspravoce.blogspot.com"))

def obter_nome_blog(tema):
    return NOMES_BLOGS.get(tema, "Vetor Digital")

def prompt_social_snippets(titulo, resumo, link_post="", url_blog="", nome_blog=""):
    return f"""
Você é um Social Media Manager Senior e Growth Hacker especializado em TRÁFEGO ORGÂNICO.
Crie um "PACK ESTRATÉGICO DE VIRALIZAÇÃO" para a notícia abaixo.

TÍTULO: {titulo}
RESUMO: {resumo}
LINK DO ARTIGO COMPLETO: {link_post or url_blog}
BLOG/SITE: {url_blog} ({nome_blog})

REGRA FUNDAMENTAL: Cada post deve citar o link abaixo para GERAR TRÁFEGO ao blog:
-> Link: {link_post or url_blog}

PLATAFORMAS:

1. TWITTER (X):
- Thread de 3 tweets. Primeiro tweet: HOOK irresistível.
- Último tweet: CTA com o link do artigo para gerar cliques.

2. INSTAGRAM/FACEBOOK:
- Legenda usando a técnica AIDA (Atenção, Interesse, Desejo, Ação).
- Finalize com "Link na bio" ou CTA.
- Descreva brevemente a imagem ideal para o post.

3. WHATSAPP / TELEGRAM:
- Mensagem curta e urgente para disparar em grupos.
- Inclua o link completo do artigo no final.

4. REDDIT:
- Título controverso/curioso para atrair discussão.
- Texto que referencia o blog como fonte aprofundada.

5. PINTEREST:
- Título otimizado para SEO visual.
- Descrição rica em palavras-chave com o link do blog.

--- FORMATAÇÃO DA RESPOSTA ---
Responda APENAS com um objeto JSON exatamente neste formato (sem texto fora do JSON):
{{
  "twitter": ["tweet 1 com hook", "tweet 2 com contexto", "tweet 3 com link {link_post or url_blog}"],
  "instagram": {{
    "legenda": "texto legenda com CTA",
    "prompt_imagem": "prompt visual em inglês para criar a imagem"
  }},
  "whatsapp": "texto curto com link {link_post or url_blog}",
  "reddit": {{
    "titulo": "titulo chamativo",
    "texto": "texto com link {link_post or url_blog} como fonte"
  }},
  "pinterest": {{
    "titulo": "titulo seo",
    "descricao": "descricao com palavras-chave e link {link_post or url_blog}"
  }},
  "estrategia_geral": "Dica de ouro para viralizar e gerar mais trafego para {url_blog}"
}}
"""

def gerar_pack_social(titulo, resumo, link_post="", tema="pautas"):
    url_blog   = obter_url_blog(tema)
    nome_blog  = obter_nome_blog(tema)
    
    # Se não tiver o link do post individual, usa a URL do blog
    link_final = link_post if link_post else url_blog
    
    print(f"[SOCIAL] Gerando Pack para '{titulo[:45]}...' -> {link_final}")
    
    try:
        prompt = prompt_social_snippets(titulo, resumo, link_final, url_blog, nome_blog)
        
        resposta = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você é mestre em marketing digital e tráfego orgânico. "
                        "REGRA ABSOLUTA: Todo o conteúdo deve ser em PORTUGUÊS (BRASIL). "
                        "Responda APENAS em JSON puro, sem textos explicativos antes ou depois."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )

        if resposta and resposta.choices:
            raw = resposta.choices[0].message.content.strip()
            # Extrai apenas o bloco JSON, caso o modelo coloque texto extra
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                raw = match.group(0)
            conteudo_json = json.loads(raw)
            conteudo_json["_blog_url"]  = url_blog
            conteudo_json["_post_url"]  = link_final
            conteudo_json["_tema"]      = tema
            return conteudo_json
    except Exception as e:
        print(f"[SOCIAL] Erro na Geracao: {e}")
        return None

def salvar_pack_local(titulo, pack):
    if not pack: return None
    
    nome_arquivo = re.sub(r'[\\/*?:"<>|]', "", titulo).replace(" ", "_").lower()[:80]
    os.makedirs("social_packs", exist_ok=True)
    
    # JSON para o sistema/dashboard
    caminho_json = f"social_packs/{nome_arquivo}.json"
    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(pack, f, indent=4, ensure_ascii=False)
    
    # Markdown para o usuário copiar e colar
    caminho_md = f"social_packs/{nome_arquivo}.md"
    blog_url  = pack.get("_blog_url", "")
    post_url  = pack.get("_post_url", "")

    with open(caminho_md, "w", encoding="utf-8") as f:
        f.write(f"# 🚀 ESTRATEGIA SOCIAL: {titulo}\n\n")
        f.write(f"> **Blog:** {blog_url}\n")
        f.write(f"> **Link do Artigo:** {post_url}\n\n")
        
        f.write(f"---\n## 💡 DICA DE OURO\n")
        f.write(f"> {pack.get('estrategia_geral', '')}\n\n")
        
        # Twitter
        f.write("---\n## 🐦 TWITTER (THREAD)\n")
        for i, tweet in enumerate(pack.get('twitter', [])):
            f.write(f"{i+1}/ {tweet}\n\n")
        
        # Instagram/Facebook
        ig = pack.get('instagram', {})
        f.write("---\n## 📸 INSTAGRAM / FACEBOOK\n")
        f.write(f"**Legenda:**\n{ig.get('legenda', '')}\n\n")
        f.write(f"**Prompt para Imagem (DALL-E / Midjourney):**\n`{ig.get('prompt_imagem', '')}`\n\n")
        
        # WhatsApp
        f.write("---\n## 💬 WHATSAPP / TELEGRAM\n")
        f.write(f"```\n{pack.get('whatsapp', '')}\n```\n\n")
        
        # Reddit
        rd = pack.get('reddit', {})
        f.write("---\n## 🤖 REDDIT\n")
        f.write(f"**TITULO:** {rd.get('titulo', '')}\n\n")
        f.write(f"{rd.get('texto', '')}\n\n")
        
        # Pinterest
        pt = pack.get('pinterest', {})
        f.write("---\n## 📌 PINTEREST\n")
        f.write(f"**TITULO:** {pt.get('titulo', '')}\n")
        f.write(f"**DESCRICAO:** {pt.get('descricao', '')}\n")

    return caminho_md

if __name__ == "__main__":
    t = "Como ganhar R$ 5.000 por mes com IA"
    r = "Ferramentas de automacao que estao gerando lucro real em 2026."
    l = "https://vetorfinanceiro.blogspot.com/2026/02/como-ganhar-com-ia.html"
    p = gerar_pack_social(t, r, link_post=l, tema="financas")
    if p:
        md = salvar_pack_local(t, p)
        print(f"[SOCIAL] Pack gerado: {md}")
