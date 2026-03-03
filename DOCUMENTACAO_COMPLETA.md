# 🤖 Documentação Completa: Robo Trends (Vetor Digital)

Bem-vindo à documentação oficial do **Robo Trends**, o sistema de automação editorial mais avançado para criação de conteúdo de alta performance com IA Local.

---

## 📖 1. Visão Geral
O Robo Trends é um ecossistema projetado para substituir uma equipe inteira de redação. Ele não apenas "escreve textos", mas sim:
1.  **Monitora o Mundo**: Escaneia Google Trends, Reddit e portais de notícias em tempo real.
2.  **Classifica Inteligente**: Identifica se a notícia é sobre Finanças, Tecnologia, Renda Extra ou Notícias Gerais.
3.  **Cria como Especialista**: Usa IA (Llama 3) para escrever artigos de 1000+ palavras no estilo **Gamma AI** (ultra-estruturado).
4.  **Publica e Conecta**: Posta no Blogger e cria links entre seus próprios blogs para subir no ranking do Google (SEO).
5.  **Viraliza**: Gera packs completos de postagens para WhatsApp, Instagram, Twitter e Reddit.

---

## 🛠️ 2. Guia de Instalação e Configuração

### 2.1 Requisitos de Sistema
- **Python 3.10 ou superior.**
- **LM Studio** instalado (para usar IA sem custos de API).
- **Google Chrome** atualizado.

### 2.2 Preparando o Ambiente
Abra o terminal na pasta do projeto e execute:
```bash
# Criar ambiente virtual
python -m venv venv

# Ativar no Windows
venv\Scripts\activate

# Instalar bibliotecas
pip install -r requirements.txt
```

### 2.3 Configurando a IA (LM Studio)
1.  Abra o **LM Studio**.
2.  Baixe o modelo `meta-llama-3-8b-instruct`.
3.  Vá na aba **Local Server** (ícone de antena).
4.  Configure `Cross-Origin-Resource-Sharing (CORS)` como `ON`.
5.  Clique em **Start Server**.

---

## ⚙️ 3. Configuração do Arquivo `.env`
O arquivo `.env` é o cérebro do robô. Aqui estão as principais chaves:

### IDs do Blogger (Onde o robô publica)
- `BLOGGER_ID_FINANCAS`: ID do seu blog de finanças.
- `BLOGGER_ID_RENDA`: ID do blog de renda extra.
- `BLOGGER_ID_TEC`: ID do blog de tecnologia.
- `BLOGGER_ID_PAUTAS`: Blog geral/notícias urgentes.

### Controle de Operação (Modo 24h)
- `LIMITE_ARTIGOS_POR_CICLO`: Quantos artigos postar por vez (ex: 2).
- `MAX_POR_DIA_TEMA`: Limite diário por blog (ex: 5).
- `INTERVALO_HORAS_TEMA`: Tempo de espera entre posts no mesmo blog (ex: 2).

### Estratégia de Rede (SEO)
- `BLOG_URL_...`: As URLs dos seus blogs para o robô criar links automáticos entre eles.
- `BLOG_NOME_...`: Os nomes que aparecerão nos links.

---

## 🚀 4. Como Operar o Robô

### Modo Interativo (Interface Gráfica)
Execute `python ROBO_INTERFACE.py`. 
- Use o botão **SCAN TRENDS** para ver o que está bombando.
- Use **FAST PUBLISH** para postar agora.
- Use **24H AUTO-MODE** para o robô trabalhar sozinho.

### Linha de Comando (Manual)
```bash
python main.py
```

### Atalhos Rápidos (.bat)
- `RODAR_ROBO_DIARIO.bat`: Abre um menu fácil para todas as funções.
- `CONFIGURAR_SOCIAL.bat`: Configura suas redes sociais.

---

## 💎 5. Recursos Avançados

### Estilo Gamma AI
Os artigos não são blocos de texto chatos. Eles possuem:
- **H1 e H2 Estilizados**: Com bordas e cores de destaque.
- **Cards Visuais**: Conteúdo dividido em blocos para fácil leitura.
- **Blockquotes**: Citações de "mentor" (William John) para dar autoridade.
- **Checklists**: Listas de execução prática.

### Interlinking (Rede Vetor Digital)
O robô sabe quais outros blogs você tem. No final de cada post, ele recomenda um artigo de outro blog seu, aumentando o tempo de permanência do usuário na sua rede e melhorando sua pontuação no Google.

### Geração 100% em Português
Mesmo que a notícia venha do Reddit (em inglês), o robô:
1.  Traduz a pauta.
2.  Gera um título chamativo em PT-BR.
3.  Escreve o conteúdo totalmente localizado para o Brasil.

---

## 🆘 6. Solução de Problemas Comuns

| Erro | Solução |
| :--- | :--- |
| **Timeout de 600s** | O LM Studio está lento. Verifique se o PC não está sobrecarregado. |
| **Erro 403 (Blogger)** | Vá ao Google Cloud, verifique se seu e-mail tem permissão de "Editor" no blog. |
| **Título em inglês** | O robô foi atualizado! Certifique-se de estar usando a versão mais recente do `gerador.py`. |
| **IA não responde** | Verifique se o botão "Start Server" no LM Studio está verde. |

---

## 📈 7. Dicas de Ouro para SEO
- **Frequência**: Poste 3 a 5 vezes por dia usando o modo 24h.
- **Imagens**: O robô usa o Unsplash, mas sinta-se à vontade para trocar a `[IMAGE_KEY]` no histórico para algo mais específico.
- **Assuntos**: Deixe o robô rodar em temas de "Renda Extra" e "Carreiras", pois são os que mais atraem cliques qualificados.

---
*Documentação gerada para o ecossistema Vetor Digital.*
