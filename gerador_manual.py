import sys
import os
import time
from main import TEMAS, gerar_artigo_jornalistico, limpar_titulo_profissional, inserir_links, salvar_artigo_local, salvar_artigo, publicar_blogger, salvar_publicado
from utils import verificar_limites_publicacao
from scrapers import pesquisa_especializada_estratégica

def postagem_manual(assunto, tema):
    """
    Gera e publica um artigo baseado em um assunto manual e escolha de blog.
    """
    print(f"\n🎯 INICIANDO POSTAGEM MANUAL: {assunto}")
    print(f"📂 BLOG DESTINO: {TEMAS.get(tema, {}).get('label', tema)}")

    # 1. Pesquisa sobre o assunto para ter base real
    print(f"🔍 Pesquisando profundamente sobre '{assunto}'...")
    contexto = pesquisa_especializada_estratégica(assunto)
    if not contexto:
        contexto = f"Guia completo e análise estratégica sobre {assunto} para profissionais de elite."
        print("⚠️ Pouca informação encontrada, usando base genérica de autoridade.")
    else:
        print("✅ Contexto extraído com sucesso da Web.")

    # 2. Verificação de Limites
    liberado, mensagem, espera = verificar_limites_publicacao(categoria=tema, max_por_dia=10, intervalo_horas=1)
    if not liberado:
        print(f"🛑 {mensagem}")
        if espera > 0:
            print(f"ℹ️ Dica: Aguarde o tempo necessário ou escolha outro blog.")
        return

    # 3. Geração do Artigo (Style Gamma AI)
    art = gerar_artigo_jornalistico(assunto, contexto, tema, "Análise de Especialista William John")
    
    if art:
        titulo_final = limpar_titulo_profissional(art["titulo"])
        conteudo_html = inserir_links(art["conteudo"])
        label_categoria = TEMAS.get(tema, {}).get("label", tema)

        print(f"📡 Publicando agora: {titulo_final}")

        # Salvar e Publicar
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
        publicar_blogger(titulo=titulo_final, conteudo=conteudo_html, tags=tags_finais, blog_id=blog_id_especifico)

        salvar_publicado(assunto, categoria=tema)
        
        print(f"\n✅ SUCESSO! Artigo publicado no blog: {label_categoria}")
    else:
        print("❌ Falha na geração do artigo.")

if __name__ == "__main__":
    if len(sys.argv) >= 3:
        assunto = sys.argv[1]
        tema = sys.argv[2]
        postagem_manual(assunto, tema)
    else:
        print("Uso: python gerador_manual.py \"Assunto da Noticia\" \"tema\"")
