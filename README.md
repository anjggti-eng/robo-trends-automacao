# 🤖 Robo Trends - Sistema de Automação de Conteúdo (William John Global)

Este projeto é um ecossistema completo para automação de blogs e redes sociais. Ele descobre tendências em tempo real, gera artigos jornalísticos de alta densidade usando IA local (LM Studio) no estilo "Gamma AI", e realiza a publicação automática em múltiplas plataformas.

> [!IMPORTANT]
> **DOCUMENTAÇÃO COMPLETA**: Para guias detalhados de instalação e configuração, consulte o arquivo [DOCUMENTACAO_COMPLETA.md](./DOCUMENTACAO_COMPLETA.md).

## 🚀 Funcionalidades Principais (Atualizado 2026)

- **Modo 24h Automático**: Operação contínua com atualização dinâmica de temas e limites via `.env`.
- **Descoberta de Pautas Globais**: Tradução e adaptação automática de tendências do Reddit, Google Trends e portais mundiais para PT-BR.
- **Rede Vetor Digital**: Sistema de interlinking entre múltiplos blogs para aumentar a autoridade e SEO.
- **Estilo Gamma AI**: Artigos estruturados com design premium (H2 estilizados, cards visuais e blockquotes).
- **Social Connect**: Geração de packs sociais para 5 plataformas simultâneas.

## 📋 Pré-requisitos

1. **Python 3.10+** instalado.
2. **LM Studio** (recomendado para geração local) ou chave da OpenAI.
3. **Google Chrome** (para automações de browser).
4. Dependências do projeto:
   ```bash
   pip install -r requirements.txt
   ```

## ⚙️ Configuração (.env)

Renomeie ou crie um arquivo `.env` na raiz do projeto com as seguintes chaves:

```env
# IA (LM Studio)
LM_STUDIO_URL=http://127.0.0.1:1234/v1
LM_STUDIO_MODEL=meta-llama-3-8b-instruct

# Blogger
BLOGGER_ID=seu_id_aqui
# (IDs específicos por tema opcionais...)

# Facebook
FB_PAGE_TOKEN=seu_token_aqui
FB_PAGE_ID=id_da_sua_pagina

# Redes Sociais (Selenium)
WHATSAPP_CONTATOS=Nome_do_Grupo_ou_Contato
REDDIT_USER=seu_usuario
REDDIT_PASS=sua_senha
```

## 🛠️ Como Usar

### 1. Diagnóstico do Sistema
Antes de rodar o robô, verifique se todas as conexões (IA e Scrapers) estão funcionando:
```bash
python diagnostico.py
```

### 2. Executar o Pipeline Principal
Para rodar o ciclo completo (coletar noticia -> gerar artigo -> publicar -> gerar social):
```bash
python main.py
```

### 3. Gerador por CSV (Opcional)
Se você tiver uma lista de pautas pronta em CSV:
```bash
python gerador_por_csv.py
```

## 📂 Estrutura do Projeto

- `/artigos`: Onde os arquivos HTML gerados são salvos localmente.
- `/social_packs`: Snippets gerados para redes sociais em JSON e Markdown.
- `main.py`: O coração do sistema que coordena todas as fases.
- `gerador.py`: Lógica de prompt e estruturação Gamma AI.
- `coletor.py` / `scrapers.py`: Motores de busca e raspagem de dados.
- `publicador_blogger.py`: Script de conexão com o Blogger.
- `automacao_browser.py`: Gerenciamento do Selenium para tarefas de browser.

## ⚖️ Licença

Este projeto é de uso privado para automação de blogs. Sinta-se à vontade para adaptar para seu próprio uso.

---
*Desenvolvido por William John - Autoridade em Negócios e Tecnologia.*
