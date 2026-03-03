import time
import os
import re
from dotenv import load_dotenv

# Imports do Projeto
from gerador import gerar_artigo_jornalistico
from publicador import publicar
from publicador_blogger import publicar_blogger, obter_servico_blogger
from utils import salvar_artigo_local, inserir_links, interligar_cluster, pontuar_seo, ja_publicado, salvar_publicado, limpar_titulo_profissional, verificar_limites_publicacao
from coletor import coletar_noticias, classificar_tema, gerar_resumo
from banco import salvar_artigo
from buscador_imagens import buscar_imagem_relacionada, baixar_imagem
from trends import coletar_google_trends
from gerador_social import gerar_pack_social, salvar_pack_local
from publicador_facebook import publicar_facebook
from scrapers import (
    coletar_noticias_tabnews, 
    coletar_noticias_g1, 
    coletar_noticias_msn,
    coletar_reddit_trends,
    coletar_trends24,
    pesquisa_especializada_estratégica
)

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Garante que as pastas necessárias existam
os.makedirs("logs", exist_ok=True)
os.makedirs("artigos", exist_ok=True)
os.makedirs("imagens_geradas", exist_ok=True)
os.makedirs("brain", exist_ok=True)

# Configurações Globais
USE_SD = False # Desativado conforme pedido - Usando imagens da Web

def get_config():
    """Carrega as configurações do ambiente dinamicamente."""
    load_dotenv(override=True)
    
    # Configurações de Limites e Intervalos do .env
    config = {
        "limite_artigos_por_ciclo": int(os.getenv("LIMITE_ARTIGOS_POR_CICLO", 5)),
        "max_por_dia_tema": int(os.getenv("MAX_POR_DIA_TEMA", 5)),
        "intervalo_horas_tema": int(os.getenv("INTERVALO_HORAS_TEMA", 2)),
    }

    temas = {
        "financas": {
            "label": "Finanças Pessoais",
            "blogger_id": os.getenv("BLOGGER_ID_FINANCAS", os.getenv("BLOGGER_ID")), 
            "reddit_subs": ["investimentos", "finance"]
        },
        "renda_extra": {
            "label": "Renda Extra e Trabalho Online",
            "blogger_id": os.getenv("BLOGGER_ID_RENDA", os.getenv("BLOGGER_ID")),
            "reddit_subs": ["rendaextra", "empreendedorismo"]
        },
        "tecnologia_pratica": {
            "label": "Tecnologia Prática",
            "blogger_id": os.getenv("BLOGGER_ID_TEC", os.getenv("BLOGGER_ID")),
            "reddit_subs": ["Productivity", "automation"]
        },
        "carreiras_negocios": {
            "label": "Carreiras e Empreendedorismo",
            "blogger_id": os.getenv("BLOGGER_ID_CARREIRAS", os.getenv("BLOGGER_ID")),
            "reddit_subs": ["careerguidance", "Entrepreneur", "startups"]
        },
        "pautas": {
            "label": "Destaques William John",
            "blogger_id": os.getenv("BLOGGER_ID_PAUTAS", os.getenv("BLOGGER_ID")),
            "reddit_subs": []
        }
    }
    return config, temas

def executar_pipeline():
    # Carrega configurações atualizadas
    config, temas = get_config()
    
    # [AUTH] PRÉ-AUTENTICAÇÃO
    print("\n" + "=="*20)
    print("VERIFICANDO ACESSO AO BLOGGER...")
    try:
        servico = obter_servico_blogger()
        if servico:
            print("✅ Conexão com Blogger estabelecida com sucesso!")
        else:
            print("⚠️ Aviso: Blogger não configurado.")
    except Exception as e:
        print(f"⚠️ Erro na pré-autenticação do Blogger: {e}")
    print("=="*20 + "\n")

    noticias_para_processar = []

    # 🚀 FASE 1: DESCOBERTA (Pautas Corretas)
    print("\n" + "="*40)
    print("[INFO] DESCOBRINDO PAUTAS ESTRATÉGICAS")
    print("="*40)
    
    # Coleta focada nos temas William John
    for tema, conf_tema in temas.items():
        for sub in conf_tema.get("reddit_subs", []):
            print(f"🔍 Buscando tendências em r/{sub}...")
            noticias_para_processar.extend(coletar_reddit_trends(sub=sub))

    # Google Trends com novos focos
    trends = coletar_google_trends()
    for trend in trends[:15]: # Aumentado para 15 para ter mais candidatos
        texto_base = f"{trend['titulo']} {trend['resumo']}"
        tema_identificado = classificar_tema(texto_base)
        if tema_identificado in temas:
            resumo_limpo = gerar_resumo(texto_base)
            noticias_para_processar.append({
                "titulo": trend['titulo'],
                "resumo": resumo_limpo,
                "tema": tema_identificado,
                "fonte": "Google Trends",
                "link": trend.get('link', '')
            })

    # 🔍 FASE 2: SCRAPING (RSS Feeds já configurados no coletor.py)
    print("\n📰 COLETANDO VIA RSS (FEEDS William John)...")
    noticias_coletadas_rss = coletar_noticias(max_por_tema=10)
    noticias_para_processar.extend(noticias_coletadas_rss)

    # 🚀 FASE 3: CLUSTERIZAÇÃO E GERAÇÃO
    print("\n" + "="*40)
    print("[INFO] FASE 3: CLUSTERIZAÇÃO, IMAGENS E GERAÇÃO")
    print("="*40)
    
    clusters = {tema: [] for tema in temas.keys()}
    for noticia in noticias_para_processar:
        tema_orig = noticia.get("tema")
        
        # 🔥 CORREÇÃO: Garante que o tema seja um dos temas válidos do projeto
        if tema_orig not in temas:
            texto_para_classificar = f"{noticia['titulo']} {noticia['resumo']}"
            noticia["tema"] = classificar_tema(texto_para_classificar)
            print(f"🔄 Re-classificado: '{noticia['titulo'][:40]}...' -> {noticia['tema']}")

        tema_final = noticia.get("tema")
        if tema_final in clusters:
            if not ja_publicado(noticia["titulo"]):
                clusters[tema_final].append(noticia)

    total_gerado = 0

    for tema, noticias in clusters.items():
        if not noticias: continue
        if total_gerado >= config["limite_artigos_por_ciclo"]: break # Limite total do ciclo

        # 🕒 VERIFICAÇÃO INDIVIDUAL POR CATEGORIA
        liberado, mensagem, _ = verificar_limites_publicacao(
            categoria=tema, 
            max_por_dia=config["max_por_dia_tema"], 
            intervalo_horas=config["intervalo_horas_tema"]
        )
        
        if not liberado:
            print(f"⏩ PULANDO {tema.upper()}: {mensagem}")
            continue

        print(f"\n📂 Processando Cluster: {tema.upper()} ({len(noticias)} notícias)")
        
        artigos_do_cluster = []
        for i, noticia in enumerate(noticias):
            # No modo automático, postamos apenas 1 por tema por ciclo para diversificar entre todos os blogs
            
            is_pillar = (i == 0)
            angulo = "Análise Profunda e Estratégica" if is_pillar else "Análise de Tendência"
            
            # --- DESCOBERTA DE IMAGEM RELACIONADA ---
            imagem_final_url = None
            caminho_img = None
            
            # Limpa a query para a imagem (remove ruído do título)
            query_limpa = re.sub(r'[^a-zA-Z0-9\s]', '', noticia["titulo"]).strip()
            url_img_web = buscar_imagem_relacionada(noticia.get("link", ""), query_limpa)
            
            if url_img_web and "source.unsplash.com" not in url_img_web:
                # Se encontrou uma imagem real do site original (OpenGraph/Twitter)
                slug_titulo = re.sub(r'[^a-zA-Z0-9]', '_', noticia["titulo"])[:50]
                caminho_img = baixar_imagem(url_img_web, f"web_{slug_titulo}")
                imagem_final_url = url_img_web 
            else:
                # Se não encontrou, deixa o gerador.py usar sua inteligência visual (IMAGE_KEY)
                imagem_final_url = None

            # --- GERAÇÃO DO ARTIGO ---
            print(f"✍️ Gerando artigo: {noticia['titulo']}")
            art = gerar_artigo_jornalistico(noticia["titulo"], noticia["resumo"], tema, angulo, imagem_url=imagem_final_url)
            
            if art:
                # 1. Limpeza e polimento imediato
                # PRIORIDADE: Título traduzido/gerado pela IA (art['titulo_ia'])
                titulo_final = art.get("titulo_ia") or art.get("titulo")
                titulo_final = limpar_titulo_profissional(titulo_final)
                
                conteudo_html = inserir_links(art["conteudo"])
                label_categoria = temas.get(tema, {}).get("label", tema)

                print(f"[OK] Publicando agora no Blogger ({tema.upper()}): {titulo_final}")

                # 2. Salvar Local e Banco
                salvar_artigo_local(titulo_final, conteudo_html)
                salvar_artigo({
                    "titulo": titulo_final,
                    "resumo": art.get("meta_descricao", ""),
                    "tema": tema,
                    "conteudo": conteudo_html,
                    "tags": art.get("tags", "")
                })

                # 3. Publicar no Blogger (Usando o ID configurado para o Tema)
                tags_finais = f"{label_categoria}, {art.get('tags', '')}" if art.get('tags') else label_categoria
                blog_id_especifico = temas[tema].get("blogger_id")
                
                url_post = publicar_blogger(titulo=titulo_final, conteudo=conteudo_html, tags=tags_finais, blog_id=blog_id_especifico)

                # 4. Publicar no WordPress (Opcional)
                try:
                    cat_wp = temas[tema].get("categoria_wp", 1)
                    publicar(titulo=titulo_final, conteudo=conteudo_html, categoria=cat_wp, imagem_local=caminho_img)
                except Exception as e:
                    pass

                # Guardar para interligação posterior (opcional)
                art["titulo"] = titulo_final 
                art["conteudo"] = conteudo_html
                artigos_do_cluster.append(art)
                
                # 5. Gerar Pack Social (Recortes para Redes Sociais)
                try:
                    pack_social = gerar_pack_social(
                        titulo_final,
                        art.get("meta_descricao", noticia["resumo"]),
                        link_post=url_post or "",
                        tema=tema
                    )
                    if pack_social:
                        caminho_social = salvar_pack_local(titulo_final, pack_social)
                        print(f"[SOCIAL] Pack Social gerado!")
                        
                        # --- DISPARO AUTOMATICO (WHATSAPP / REDDIT / FACEBOOK) ---
                        try:
                            # FACEBOOK
                            fb_token = os.getenv("FB_PAGE_TOKEN")
                            if fb_token and fb_token != "cole_seu_page_access_token_aqui":
                                publicar_facebook(
                                    mensagem=pack_social['instagram']['legenda'],
                                    link_artigo=url_post or "",
                                    tema=tema
                                )

                            # WHATSAPP Web
                            contatos_wa = os.getenv("WHATSAPP_CONTATOS", "").split(",")
                            contatos_wa = [c.strip() for c in contatos_wa if c.strip() and c.strip() != "Anotacoes"]
                            if contatos_wa:
                                from automacao_browser import AutomaçãoNavegador
                                auto = AutomaçãoNavegador()
                                auto.postar_whatsapp(contatos_wa, pack_social['whatsapp'])

                            # REDDIT
                            reddit_user = os.getenv("REDDIT_USER")
                            if reddit_user and reddit_user != "seu_usuario":
                                auto = AutomaçãoNavegador()
                                auto.postar_reddit(
                                    subreddit=os.getenv("REDDIT_SUBREDDIT", "brasildicas"),
                                    usuario=reddit_user,
                                    senha=os.getenv("REDDIT_PASS"),
                                    titulo=pack_social['reddit']['titulo'],
                                    texto=pack_social['reddit']['texto']
                                )
                        except Exception as e_auto:
                            print(f"[AUTO] Aviso no disparo social: {e_auto}")
                except Exception as e:
                    print(f"[SOCIAL] Erro ao gerar pack social: {e}")

                total_gerado += 1
                salvar_publicado(noticia["titulo"], categoria=tema)
                
                # Após publicar em UM blog, passa para o PRÓXIMO tema para diversificar
                # Mas continua o loop externo para processar outros temas se total_gerado < LIMITE
                break 
                
        time.sleep(1) # Pausa curta entre cada tema

    try:
        from gerar_index import atualizar_index_html
        atualizar_index_html()
    except Exception as e:
        print(f"Erro ao atualizar dashboard: {e}")
    
    print(f"\n[OK] Pipeline finalizado! {total_gerado} artigos publicados.")

if __name__ == "__main__":
    executar_pipeline()
