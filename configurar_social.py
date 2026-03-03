"""
CONFIGURADOR INTERATIVO - RoboTrends Social
Preenche automaticamente o .env com seus dados de WhatsApp e Reddit.
Execute: python configurar_social.py
"""
import os
import sys

ENV_FILE = ".env"

def ler_env():
    dados = {}
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for linha in f:
                linha = linha.strip()
                if "=" in linha and not linha.startswith("#"):
                    chave, valor = linha.split("=", 1)
                    dados[chave.strip()] = valor.strip()
    return dados

def salvar_env(dados):
    # Lê o arquivo original
    linhas_originais = []
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            linhas_originais = f.readlines()

    # Substitui as linhas que já existem
    chaves_atualizadas = set()
    novas_linhas = []
    for linha in linhas_originais:
        atualizou = False
        for chave, valor in dados.items():
            if linha.strip().startswith(chave + "="):
                novas_linhas.append(f"{chave}={valor}\n")
                chaves_atualizadas.add(chave)
                atualizou = True
                break
        if not atualizou:
            novas_linhas.append(linha)

    # Adiciona as chaves novas (que não existiam no arquivo)
    for chave, valor in dados.items():
        if chave not in chaves_atualizadas:
            novas_linhas.append(f"{chave}={valor}\n")

    with open(ENV_FILE, "w", encoding="utf-8") as f:
        f.writelines(novas_linhas)

def titulo(texto):
    print()
    print("=" * 55)
    print(f"  {texto}")
    print("=" * 55)

def main():
    print()
    print("  ██████╗  ██████╗ ██████╗  ██████╗ ")
    print("  ██╔══██╗██╔═══██╗██╔══██╗██╔═══██╗")
    print("  ██████╔╝██║   ██║██████╔╝██║   ██║")
    print("  ██╔══██╗██║   ██║██╔══██╗██║   ██║")
    print("  ██║  ██║╚██████╔╝██████╔╝╚██████╔╝")
    print("  CONFIGURADOR DE REDES SOCIAIS v1.0 ")
    print()
    print("  Este wizard vai configurar o disparo automatico")
    print("  de mensagens para WhatsApp e Reddit.")
    print()

    dados_atuais = ler_env()
    novos_dados = {}

    # ────────────────────────────────────────
    titulo("PASSO 1: WHATSAPP WEB")
    # ────────────────────────────────────────
    print()
    print("  O robo va abrir o WhatsApp Web no Chrome.")
    print("  Na PRIMEIRA vez, voce escaneia o QR Code.")
    print("  Nas proximas vezes, entra automaticamente.")
    print()
    print("  Informe os nomes EXATOS dos contatos ou grupos")
    print("  (como aparecem no WhatsApp), separados por virgula.")
    print()
    print("  Exemplo: Meus Negocios,Grupo Financeiro,Joao Silva")
    print()
    wa_atual = dados_atuais.get("WHATSAPP_CONTATOS", "")
    if wa_atual and wa_atual != "Anotações":
        print(f"  [atual: {wa_atual}]")
    
    wa_input = input("  Contatos/Grupos WhatsApp (Enter para pular): ").strip()
    if wa_input:
        novos_dados["WHATSAPP_CONTATOS"] = wa_input

    # ────────────────────────────────────────
    titulo("PASSO 2: REDDIT")
    # ────────────────────────────────────────
    print()
    print("  O robo vai fazer login no Reddit e postar.")
    print("  Suas credenciais ficam APENAS no arquivo .env")
    print("  (nao sao enviadas para lugar nenhum).")
    print()

    reddit_atual = dados_atuais.get("REDDIT_USER", "")
    configurar_reddit = input("  Deseja configurar o Reddit? (s/n): ").strip().lower()
    if configurar_reddit == "s":
        ru = input("  Usuario Reddit: ").strip()
        rp = input("  Senha Reddit: ").strip()
        rs = input("  Subreddit padrao [brasildicas]: ").strip() or "brasildicas"
        if ru and rp:
            novos_dados["REDDIT_USER"] = ru
            novos_dados["REDDIT_PASS"] = rp
            novos_dados["REDDIT_SUBREDDIT"] = rs
            print(f"  [OK] Reddit configurado: u/{ru} -> r/{rs}")

    # ────────────────────────────────────────
    titulo("PASSO 3: TESTE AO VIVO")
    # ────────────────────────────────────────
    print()
    
    if novos_dados:
        salvar_env(novos_dados)
        print("  [OK] Configuracoes salvas no .env!")
    else:
        print("  Nenhuma configuracao nova. Mantendo dados atuais.")

    print()
    teste = input("  Deseja testar o WhatsApp agora? (s/n): ").strip().lower()
    if teste == "s":
        contatos_str = novos_dados.get("WHATSAPP_CONTATOS") or dados_atuais.get("WHATSAPP_CONTATOS")
        if not contatos_str:
            print("  Nenhum contato configurado. Pule para o proximo passo.")
        else:
            contatos = [c.strip() for c in contatos_str.split(",") if c.strip()]
            mensagem = (
                "*[ROBO TRENDS - TESTE]*\n\n"
                "✅ Configuracao concluida com sucesso!\n"
                "O robo esta pronto para disparar noticias automaticamente.\n\n"
                "Este e um teste de conectividade."
            )
            print()
            print("  Abrindo WhatsApp Web... Aguarde.")
            print("  (Escaneie o QR Code se for a primeira vez)")
            print()
            try:
                from automacao_browser import AutomaçãoNavegador
                auto = AutomaçãoNavegador()
                auto.postar_whatsapp(contatos, mensagem)
                print()
                print("  [OK] Mensagem enviada! Verifique seu WhatsApp.")
            except Exception as e:
                print(f"  [ERRO] {e}")

    print()
    titulo("CONFIGURACAO CONCLUIDA!")
    print()
    print("  Proximos passos:")
    print("  1. Rode o robo normalmente: python main.py")
    print("  2. A cada noticia gerada, o robo vai:")
    print("     -> Gerar o artigo no Blogger")
    print("     -> Criar os recortes de todas as redes sociais")
    print("     -> Disparar automaticamente no WhatsApp/Reddit")
    print()

if __name__ == "__main__":
    main()
