import csv
import os
import time
import sys
from main import TEMAS, buscar_imagem_relacionada, gerar_artigo_jornalistico, limpar_titulo_profissional, inserir_links, salvar_artigo_local, salvar_artigo, publicar, publicar_blogger, salvar_publicado
from utils import verificar_limites_publicacao
from gerador_social import gerar_pack_social, salvar_pack_local
from publicador_facebook import publicar_facebook
from scrapers import pesquisa_especializada_estratégica

def processar_csv_pautas(caminho_csv):
    """
    Lê um arquivo CSV e gera artigos baseados em TÍTULOS ou PALAVRAS-CHAVE.
    Se for palavra-chave, o robô faz uma pesquisa profunda antes de gerar.
    """
    if not os.path.exists(caminho_csv):
        print(f"❌ Erro: Arquivo {caminho_csv} não encontrado.")
        return

    print(f"📂 Iniciando Fluxo Estratégico William John: {caminho_csv}")
    
    with open(caminho_csv, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        reader.fieldnames = [name.strip() for name in reader.fieldnames] if reader.fieldnames else []
        
        for row in reader:
            # Suporta: 'Tendências' (titulo) OU 'Palavra-chave'
            titulo_raw = row.get('Tendências') or row.get('titulo') or row.get('Palavra-chave') or row.get('palavra_chave')
            resumo_raw = row.get('Detalhamento da tendência') or row.get('resumo') or row.get('contexto')
            tema = row.get('tema', 'pautas')

            if not titulo_raw:
                continue

            # --- MODO PESQUISA POR PALAVRA-CHAVE ---
            # Se não houver resumo/detalhamento, o robô entende que é uma Palavra-Chave e busca contexto na Web
            contexto_final = resumo_raw
            if not resumo_raw or len(resumo_raw) < 15:
                print(f"\n🔍 MODO KEYWORD: Pesquisando profundamente sobre '{titulo_raw}'...")
                info_web = pesquisa_especializada_estratégica(titulo_raw)
                if info_web:
                    contexto_final = info_web
                    print(f"✅ Contexto extraído com sucesso da Web.")
                else:
                    contexto_final = f"Guia completo e análise estratégica sobre {titulo_raw} para profissionais de elite."

            print(f"\n🚀 Pauta em Fila: {titulo_raw}")

            # 🕒 LOOP DE ESPERA INTELIGENTE
            while True:
                liberado, mensagem, espera_minutos = verificar_limites_publicacao(categoria=tema, max_por_dia=10, intervalo_horas=1)
                
                if liberado:
                    break
                
                if espera_minutos > 0:
                    print(f"⏳ {mensagem}")
                    print(f"💤 Aguardando {int(espera_minutos)} minutos para o disparo...")
                    time.sleep(60) # Checa a cada minuto
                else:
                    print(f"⏩ LIMITE DIÁRIO ATINGIDO: {mensagem}")
                    break

            # --- GERAÇÃO DO ARTIGO (STYLE GAMMA AI) ---
            art = gerar_artigo_jornalistico(titulo_raw, contexto_final, tema, "Análise de Especialista William John")
            
            if art:
                titulo_final = limpar_titulo_profissional(art["titulo"])
                conteudo_html = inserir_links(art["conteudo"])
                label_categoria = TEMAS.get(tema, {}).get("label", tema)

                print(f"📡 Publicando agora: {titulo_final}")

                salvar_artigo_local(titulo_final, conteudo_html)
                salvar_artigo({
                    "titulo": titulo_final,
                    "resumo": art.get("meta_descricao", ""),
                    "tema": tema,
                    "conteudo": conteudo_html,
                    "tags": art.get("tags", "")
                })

                blog_id_especifico = TEMAS.get(tema, {}).get("blogger_id")
                tags_finais = f"{label_categoria}, {art.get('tags', '')}" if art.get('tags') else label_categoria
                url_post = publicar_blogger(titulo=titulo_final, conteudo=conteudo_html, tags=tags_finais, blog_id=blog_id_especifico)

                salvar_publicado(titulo_raw, categoria=tema)
                
                # --- GERAÇÃO DO PACK SOCIAL + DISPARO AUTOMÁTICO ---
                try:
                    pack_social = gerar_pack_social(
                        titulo_final,
                        art.get("meta_descricao", contexto_final),
                        link_post=url_post or "",
                        tema=tema
                    )
                    if pack_social:
                        caminho_social = salvar_pack_local(titulo_final, pack_social)
                        print(f"[SOCIAL] Pack Social gerado: {caminho_social}")

                        # --- DISPARO AUTOMATICO (FACEBOOK / WHATSAPP / REDDIT) ---
                        import os as _os

                        # FACEBOOK (Graph API oficial)
                        fb_token = _os.getenv("FB_PAGE_TOKEN")
                        if fb_token and fb_token != "cole_seu_page_access_token_aqui":
                            print(f"[FACEBOOK] Publicando na pagina ({tema})...")
                            publicar_facebook(
                                mensagem=pack_social['instagram']['legenda'],
                                link_artigo=url_post or "",
                                tema=tema
                            )

                        # WHATSAPP Web (Selenium)
                        from automacao_browser import AutomaçãoNavegador
                        contatos_wa = _os.getenv("WHATSAPP_CONTATOS", "").split(",")
                        contatos_wa = [c.strip() for c in contatos_wa if c.strip() and c.strip() != "Anotacoes"]
                        if contatos_wa:
                            print(f"[AUTO-WA] Abrindo WhatsApp Web para {len(contatos_wa)} contato(s)...")
                            auto_wa = AutomaçãoNavegador()
                            auto_wa.postar_whatsapp(contatos_wa, pack_social['whatsapp'])

                        # REDDIT (Selenium)
                        reddit_user = _os.getenv("REDDIT_USER")
                        if reddit_user and reddit_user != "seu_usuario":
                            print(f"[AUTO-RD] Abrindo Reddit para r/{tema}...")
                            auto_rd = AutomaçãoNavegador()
                            auto_rd.postar_reddit(
                                subreddit=_os.getenv("REDDIT_SUBREDDIT", "brasildicas"),
                                usuario=reddit_user,
                                senha=_os.getenv("REDDIT_PASS"),
                                titulo=pack_social['reddit']['titulo'],
                                texto=pack_social['reddit']['texto']
                            )
                except Exception as e:
                    print(f"[SOCIAL] Erro no pack social / disparo: {e}")

                print(f"✅ Postagem finalizada com sucesso!")
                print(f"💤 Aguardando 5 minutos para a próxima pauta...")
                time.sleep(300)

    print("\n🎉 Processamento completo do lote CSV!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        processar_csv_pautas(sys.argv[1])
    else:
        ARQUIVO_PADRAO = "pautas_estrategicas.csv"
        if os.path.exists(ARQUIVO_PADRAO):
            processar_csv_pautas(ARQUIVO_PADRAO)
        else:
            print(f"ℹ️ Informe o CSV de pautas ou palavras-chave no menu ou arraste para a BAT.")
