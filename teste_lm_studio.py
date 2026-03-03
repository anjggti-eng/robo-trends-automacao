from openai import OpenAI
import time

MODEL_NAME = "meta-llama-3-8b-instruct"
client = OpenAI(base_url="http://127.0.0.1:1234/v1", api_key="lm-studio")

def testar_conexao():
    print(f"--- TESTE DE CONEXÃO COM LM STUDIO ({MODEL_NAME}) ---")
    inicio = time.time()
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": "Olá, responda apenas 'OK'."}],
            max_tokens=10,
            timeout=30
        )
        tempo = time.time() - inicio
        print(f"✅ SUCESSO! Resposta: {response.choices[0].message.content.strip()}")
        print(f"⏱️ Tempo de resposta: {tempo:.2f}s")
    except Exception as e:
        print(f"❌ FALHA: {e}")
        print("\nDICAS:")
        print("1. Verifique se o LM Studio está aberto.")
        print("2. Verifique se o Local Server está em 'ON' (Botão verde).")
        print(f"3. Verifique se o modelo '{MODEL_NAME}' está carregado.")

if __name__ == "__main__":
    testar_conexao()
