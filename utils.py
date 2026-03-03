import os
import json
import re
import datetime
from datetime import datetime, timedelta
import random

ARQUIVO_HISTORICO = "historico_publicações.json"

# ==============================
# CONFIGURAÇÃO DA REDE VETOR DIGITAL (Refletida no .env)
# ==============================
def get_rede_blogs():
    """Retorna as configurações da rede de blogs atualizadas do .env."""
    return {
        "financas": {
            "nome": os.getenv("BLOG_NOME_FINANCAS", "Vetor Financeiro"),
            "url": os.getenv("BLOG_URL_FINANCAS", "https://vetorfinanceiro.blogspot.com"),
            "keywords": ["investimentos", "finanças", "cartão de crédito", "economia"]
        },
        "renda_extra": {
            "nome": os.getenv("BLOG_NOME_RENDA", "Rota da Renda"),
            "url": os.getenv("BLOG_URL_RENDA", "https://rotadarenda.blogspot.com"),
            "keywords": ["renda extra", "trabalho online", "ganhar dinheiro", "home office"]
        },
        "tecnologia_pratica": {
            "nome": os.getenv("BLOG_NOME_TEC", "Impulso Tech"),
            "url": os.getenv("BLOG_URL_TEC", "https://impulsotech.blogspot.com"),
            "keywords": ["tecnologia", "automação", "ia", "inteligência artificial", "gadgets"]
        },
        "pautas": {
            "nome": os.getenv("BLOG_NOME_PAUTAS", "Quentinhas do Dia"),
            "url": os.getenv("BLOG_URL_PAUTAS", "https://noticiasquentinhaspravoce.blogspot.com/"),
            "keywords": ["notícias", "tendências", "urgente", "famosos", "brasil"]
        },
        "carreiras_negocios": {
            "nome": os.getenv("BLOG_NOME_CARREIRAS", "Carreiras e Negócios"),
            "url": os.getenv("BLOG_URL_CARREIRAS", "https://carreirasenegocios.blogspot.com"),
            "keywords": ["carreira", "negócios", "empreendedorismo", "liderança"]
        }
    }

FONTES_AUTORIDADE = [
    {"nome": "Google News", "url": "https://news.google.com"},
    {"nome": "Portal G1", "url": "https://g1.globo.com"},
    {"nome": "InfoMoney", "url": "https://www.infomoney.com.br"},
    {"nome": "Exame", "url": "https://exame.com"},
    {"nome": "TechCrunch", "url": "https://techcrunch.com"},
    {"nome": "Valor Econômico", "url": "https://valor.globo.com"}
]

def aplicar_estrategia_interlink(texto_html, tema_atual):
    """
    Implementa a estratégia profissional de interlinkagem contextual.
    - 2 Links Internos (Simulados ou do histórico)
    - 1 Link Externo (Rede Sistêmica)
    - 1 Link de Autoridade
    """
    
    # 1. LINK DE AUTORIDADE (Externo Real)
    fonte = random.choice(FONTES_AUTORIDADE)
    link_autoridade = f"<p style='margin-top: 20px; font-size: 0.9rem; color: #64748b;'>Fonte sugerida para aprofundamento: <a href='{fonte['url']}' target='_blank' style='color: #2563eb; text-decoration: underline;'>{fonte['nome']}</a></p>"
    
    # 2. LINK DA REDE (Cross-linking entre seus blogs)
    rede_blogs = get_rede_blogs()
    temas_irmaos = [t for t in rede_blogs.keys() if t != tema_atual]
    tema_sorteado = random.choice(temas_irmaos)
    blog_destino = rede_blogs[tema_sorteado]
    
    # Cria uma frase contextual
    frases_rede = [
        f"Se você quer complementar sua leitura, veja também as novidades no <a href='{blog_destino['url']}' style='font-weight: bold; color: #0f172a;'>{blog_destino['nome']}</a>.",
        f"Vale a pena conferir a análise estratégica feita pelo time do <a href='{blog_destino['url']}' style='font-weight: bold; color: #0f172a;'>{blog_destino['nome']}</a> sobre temas relacionados.",
        f"Para uma visão mais ampla sobre o mercado, visite o <a href='{blog_destino['url']}' style='font-weight: bold; color: #0f172a;'>{blog_destino['nome']}</a>."
    ]
    link_rede = f"<div style='margin: 30px 0; padding: 20px; border: 1px dashed #cbd5e1; border-radius: 12px; background: #f8fafc; color: #334155;'>{random.choice(frases_rede)}</div>"

    # 3. LINKS INTERNOS (Mesmo Blog)
    # Tenta pegar posts antigos do histórico
    link_interno_html = ""
    try:
        if os.path.exists(ARQUIVO_HISTORICO):
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
                dados = json.load(f)
                historico = [p for p in dados.get("historico", []) if p.get("categoria") == tema_atual]
                if len(historico) > 0:
                    links_internos = random.sample(historico, min(len(historico), 2))
                    link_interno_html = "<div style='margin: 25px 0;'><p style='font-weight: 700; margin-bottom: 10px;'>Artigos Relacionados:</p><ul style='list-style: none; padding: 0;'>"
                    for post in links_internos:
                        # Nota: No Blogger, o link real só é conhecido após postar. 
                        # Aqui usamos o título como âncora para o leitor buscar ou link interno relativo.
                        link_interno_html += f"<li style='margin-bottom: 5px;'>🚀 <a href='#' style='color: #2563eb; text-decoration: none;'>{post['titulo']}</a></li>"
                    link_interno_html += "</ul></div>"
    except:
        pass

    # Inserção Estratégica
    # Adicionamos os links antes do último H2 ou no final
    if "</h2>" in texto_html:
        partes = texto_html.rsplit("</h2>", 1)
        novo_texto = partes[0] + "</h2>" + link_interno_html + link_rede + link_autoridade + partes[1]
    else:
        novo_texto = texto_html + link_interno_html + link_rede + link_autoridade

    # 4. BRANDING NO RODAPÉ
    footer_branding = f"<hr style='border: 0; border-top: 1px solid #e2e8f0; margin: 40px 0;'><p style='text-align: center; color: #94a3b8; font-size: 0.8rem;'>Projeto editorial do grupo <strong>Vetor Digital</strong> • Conteúdo de Alta Performance</p>"
    novo_texto += footer_branding

    return novo_texto

def verificar_limites_publicacao(categoria="geral", max_por_dia=10, intervalo_horas=1):
    if not os.path.exists(ARQUIVO_HISTORICO):
        return True, f"Primeira publicação em {categoria} liberada.", 0

    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
            dados = json.load(f)
            if isinstance(dados, list): return True, "Migrando histórico...", 0
            historico_total = dados.get("historico", [])
            historico = [p for p in historico_total if p.get("categoria") == categoria]
            
            if not historico: 
                return True, f"Primeira postagem da categoria {categoria} liberada.", 0

            agora = datetime.now()
            hoje = agora.date()

            posts_hoje = [p for p in historico if datetime.fromisoformat(p['data']).date() == hoje]
            if len(posts_hoje) >= max_por_dia:
                return False, f"Limite diário de {max_por_dia} posts atingido para {categoria}.", 0

            ultimo_post_str = historico[-1]['data']
            ultimo_post_data = datetime.fromisoformat(ultimo_post_str)
            diferenca = agora - ultimo_post_data

            if diferenca < timedelta(hours=intervalo_horas):
                minutos_restantes = (timedelta(hours=intervalo_horas) - diferenca).total_seconds() / 60
                horas = int(minutos_restantes // 60)
                minutos = int(minutos_restantes % 60)
                return False, f"Aguardando intervalo em {categoria} ({horas}h {minutos}min restantes).", minutos_restantes

            return True, f"Liberado para publicar em {categoria}.", 0
    except Exception as e:
        return True, f"Erro na verificação: {e}", 0

def salvar_artigo_local(titulo, conteudo):
    nome_arquivo = re.sub(r'[\\/*?:"<>|]', "", titulo).replace(" ", "_").lower()
    os.makedirs("artigos", exist_ok=True)
    caminho = f"artigos/{nome_arquivo}.html"
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    return caminho

def inserir_links(texto):
    # Função legada, agora usamos aplicar_estrategia_interlink no gerador
    return texto

def ja_publicado(titulo):
    if not os.path.exists(ARQUIVO_HISTORICO): return False
    try:
        with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
            dados = json.load(f)
            historico = dados.get("historico", [])
            return any(p['titulo'].lower() == titulo.lower() for p in historico)
    except: return False

def salvar_publicado(titulo, categoria="geral"):
    dados = {"historico": []}
    if os.path.exists(ARQUIVO_HISTORICO):
        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
                dados = json.load(f)
        except: pass
    
    dados["historico"].append({
        "titulo": titulo,
        "categoria": categoria,
        "data": datetime.now().isoformat()
    })
    
    with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

def limpar_titulo_profissional(titulo):
    t = re.sub(r'Cards? \d+:?|\[.*?\]|\*', '', titulo, flags=re.IGNORECASE).strip()
    return t.title()

def interligar_cluster(artigos_cluster):
    # Legado
    return artigos_cluster

def pontuar_seo(texto):
    score = 0
    palavras = texto.split()
    total = len(palavras)
    if total > 800: score += 35
    if "</h1>" in texto: score += 15
    if "</h2>" in texto: score += 15
    if "<img" in texto: score += 15
    if "<a " in texto: score += 20
    return min(score, 100)
