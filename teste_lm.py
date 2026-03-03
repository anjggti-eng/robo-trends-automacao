from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:1234/v1",
    api_key="lm-studio"
)

response = client.chat.completions.create(
    model="SEU_MODELO_EXATO_AQUI",
    messages=[
        {"role": "user", "content": "Escreva apenas a palavra TESTE"}
    ],
    max_tokens=10
)

print(response)
