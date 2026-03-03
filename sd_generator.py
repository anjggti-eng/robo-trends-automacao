import requests
import base64
import os
import json
import re

# Configuração Padrão do SD WebUI
SD_URL = os.getenv("SD_URL", "http://127.0.0.1:7860")

def gerar_imagem_sd(prompt_texto, nome_arquivo):
    """
    Gera uma imagem usando a API do Stable Diffusion (AUTOMATIC1111).
    """
    print(f"🎨 Gerando imagem via Stable Diffusion: {nome_arquivo}...")
    
    url = f"{SD_URL}/sdapi/v1/txt2img"
    
    # Prompt mais elaborado para qualidade jornalística
    payload = {
        "prompt": f"photorealistic, cinematic lighting, high resolution, professional news photography, 8k, highly detailed, {prompt_texto}",
        "negative_prompt": "cartoon, painting, illustration, low quality, blurry, distorted, text, watermark, bad anatomy",
        "steps": 25,
        "width": 1024,
        "height": 576, # 16:9
        "cfg_scale": 7,
        "sampler_name": "Euler a"
    }

    try:
        response = requests.post(url, json=payload, timeout=300)
        
        if response.status_code == 200:
            r = response.json()
            image_data = base64.b64decode(r['images'][0])
            
            # Garante que a pasta de imagens existe
            os.makedirs("imagens_geradas", exist_ok=True)
            caminho_final = os.path.join("imagens_geradas", f"{nome_arquivo}.png")
            
            with open(caminho_final, "wb") as f:
                f.write(image_data)
                
            print(f"✅ Imagem salva em: {caminho_final}")
            return caminho_final
        else:
            print(f"❌ Erro na API do SD: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Falha ao conectar com Stable Diffusion (Verifique se o --api está ativo): {e}")
        return None

if __name__ == "__main__":
    # Teste rápido
    gerar_imagem_sd("A high-tech skyscraper in a digital city", "teste_sd")
