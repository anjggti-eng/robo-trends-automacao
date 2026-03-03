import os
import json
from datetime import datetime

def salvar_artigo(dados):
    # Garante que a pasta existe
    os.makedirs("artigos", exist_ok=True)

    data = datetime.now().strftime("%Y%m%d_%H%M%S_%f") # Adicionando microsegundos para evitar conflito
    nome_arquivo = f"artigos/{data}.json"

    with open(nome_arquivo, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

    print(f"✅ Dados do artigo salvos em JSON: {nome_arquivo}")
    return nome_arquivo
