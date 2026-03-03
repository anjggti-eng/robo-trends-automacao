# 📖 Manual de Uso - Robo Trends (Guia Completo)

Este manual detalha o funcionamento interno do **Robo Trends** e como operá-lo com máxima eficiência.

## ⚙️ 1. Configuração Inicial

### 1.1 Preparação do Ambiente
Siga os comandos abaixo no seu terminal para instalar as dependências:
```bash
# Clone o repositório
git clone https://github.com/seu-usuario/robo_trends.git
cd robo_trends

# Crie e ative um ambiente virtual (recomendado)
python -m venv venv
venv\Scripts\activate

# Instale os requisitos
pip install -r requirements.txt
```

### 1.2 Configuração do LM Studio (IA Local)
Se você estiver usando LM Studio (local) para gerar os artigos:
1. Abra o **LM Studio**.
2. Vá na aba **Local Server** (ícone de antena).
3. Clique em **Start Server** (Botão verde).
4. Certifique-se de que o modelo (`meta-llama-3-8b-instruct` por padrão) está carregado na memória.

## 🛠️ 2. Executando as Tarefas

### Modo Automático (Pipeline)
O comando abaixo executa todo o processo: descoberta de pautas, scraping, geração de artigo com imagens, publicação no Blogger e criação de posts para redes sociais.
```bash
python main.py
```

### Diagnóstico de Saúde
Se o robô não estiver funcionando conforme o esperado, rode:
```bash
python diagnostico.py
```
*\*As falhas de conexão com o LM Studio serão reportadas aqui.*

### Geração por CSV
Se você prefere controlar as pautas manualmente, preencha o arquivo `trend.csv` e rode:
```bash
python gerador_por_csv.py
```

## 📍 3. Dicas de Otimização e Soluções de Problemas

### ⏳ Problemas de "Timeout" (Tempo Esgotado)
Se o modelo local for lento (especialmente em máquinas sem GPU potente), você pode aumentar o tempo de espera no arquivo `gerador.py`:
```python
client = OpenAI(
    base_url=LM_STUDIO_URL,
    api_key="lm-studio",
    timeout=600.0  # Tempo em segundos
)
```
*\*Já definimos como 600 segundos para artigos de 1000 palavras.*

### 🐞 Erros de Codificação (Unicode/ASCII)
No terminal do Windows, caracteres especiais podem travar o script. Por segurança, removemos emojis das mensagens de log para garantir estabilidade em qualquer terminal.

### 🌐 Automação do Blogger
A primeira execução do `publicador_blogger.py` abrirá uma janela no seu navegador para você autorizar o acesso ao seu blog. Um arquivo `token.pickle` será criado para que você não precise autorizar novamente.

---
*Manual desenvolvido pelo time de IA do projeto William John Global.*
