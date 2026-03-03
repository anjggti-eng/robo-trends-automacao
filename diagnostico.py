import requests
import time
import os
from openai import OpenAI
from scrapers import coletar_noticias_tabnews, coletar_noticias_g1, coletar_noticias_msn, coletar_reddit_trends, coletar_trends24
from trends import coletar_google_trends

def diagnostico():
    print("=== INICIANDO DIAGNÓSTICO DO SISTEMA ===")
    
    # 1. Teste de Conexão com LM Studio
    url_ai = os.getenv("LM_STUDIO_URL", "http://127.0.0.1:1234/v1")
    model_ai = os.getenv("LM_STUDIO_MODEL", "meta-llama-3-8b-instruct")
    
    print(f"\n1. Testando LM Studio ({url_ai})...")
    try:
        from dotenv import load_dotenv
        load_dotenv()
        client = OpenAI(base_url=url_ai, api_key="lm-studio")
        start = time.time()
        response = client.chat.completions.create(
            model=model_ai,
            messages=[{"role": "user", "content": "Diga oi"}],
            max_tokens=10,
            timeout=300 # Aumentado para o teste
        )
        print(f"[OK] LM Studio OK! Resposta em {time.time()-start:.2f}s: {response.choices[0].message.content.strip()}")
    except Exception as e:
        print(f"[ERRO] LM Studio FALHOU: {e}")

    # 2. Teste de Scrapers
    sources = {
        "Google Trends": coletar_google_trends,
        "TabNews": coletar_noticias_tabnews,
        "G1 Economia": lambda: coletar_noticias_g1(tema='economia'),
        "GE Esporte": lambda: coletar_noticias_g1(tema='esporte'),
        "Google News (MSN engine)": coletar_noticias_msn,
        "Reddit": lambda: coletar_reddit_trends(sub='investimentos'),
        "Trends24": coletar_trends24
    }

    print("\n2. Testando Fontes de Notícias...")
    for name, func in sources.items():
        try:
            start = time.time()
            res = func()
            status = "[OK]" if len(res) > 0 else "[VAZIO]"
            print(f"{status} {name}: {len(res)} itens em {time.time()-start:.2f}s")
        except Exception as e:
            print(f"[ERRO] {name} FALHOU: {e}")

    # 3. Teste de Pastas e Arquivos
    print("\n3. Verificando Estrutura de Pastas...")
    folders = ["artigos", "brain"]
    for folder in folders:
        if os.path.exists(folder):
            print(f"[OK] Pasta '{folder}' existe.")
        else:
            print(f"[ERRO] Pasta '{folder}' AUSENTE.")

    print("\n=== DIAGNÓSTICO FINALIZADO ===")

if __name__ == "__main__":
    diagnostico()
