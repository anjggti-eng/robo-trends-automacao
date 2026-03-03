import time
import subprocess
import sys
import os

# Configuração para evitar erros de Unicode no Windows Console
if sys.stdout.encoding.lower() != 'utf-8':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())

def iniciar_automacao(intervalo_minutos=20):
    """
    Mantem o Robo de Trends rodando continuamente em intervalos definidos.
    """
    segundos = intervalo_minutos * 60
    
    print("="*50)
    print(f"[STATUS] AGENTE DE AUTOMACAO ATIVADO")
    print(f"[INFO] Intervalo de atualizacao: {intervalo_minutos} minutos")
    print("="*50)

    try:
        while True:
            print(f"\n[{time.strftime('%H:%M:%S')}] [CICLO] Iniciando busca de noticias e geracao SEO...")
            
            # Executa o pipeline principal diretamente (importado e recarregado)
            try:
                import main
                import importlib
                importlib.reload(main)
                main.executar_pipeline()
                print(f"\n[SUCESSO] Ciclo finalizado com sucesso.")
            except Exception as e:
                print(f"\n[ERRO] Falha ao executar o pipeline: {e}")
                import traceback
                traceback.print_exc()
            
            print(f"\n[AGUARDANDO] Proximo ciclo em {intervalo_minutos} minutos...")
            time.sleep(segundos)
            
    except KeyboardInterrupt:
        print("\n\n[PARADO] Automacao interrompida. Ate logo!")

if __name__ == "__main__":
    # Garante que estamos na pasta correta
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Inicia com o intervalo configurado
    iniciar_automacao(intervalo_minutos=20)
