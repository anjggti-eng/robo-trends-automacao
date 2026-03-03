import os
import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

class AutomaçãoNavegador:
    def __init__(self):
        self.driver = None
        self.options = Options()
        # Pasta para salvar a sessão (login) e não precisar de QR Code toda vez
        self.perfil_path = os.path.join(os.getcwd(), "selenium_profile")
        self.options.add_argument(f"user-data-dir={self.perfil_path}")
        self.options.add_argument("--disable-gpu")
        self.options.add_argument("--no-sandbox")
        # Mantém o navegador aberto para você ver o processo
        self.options.add_experimental_option("detach", True)

    def iniciar_driver(self):
        if not self.driver:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=self.options)
            self.driver.maximize_window()

    def fechar(self):
        if self.driver:
            self.driver.quit()
            self.driver = None

    def postar_whatsapp(self, contatos, mensagem):
        """
        Envia mensagem para uma lista de contatos ou nomes de grupos.
        IMPORTANTE: Na primeira vez, você precisará escanear o QR Code.
        """
        self.iniciar_driver()
        self.driver.get("https://web.whatsapp.com")
        
        print("[WHATSAPP] Aguardando carregamento (escaneie o QR Code se necessário)...")
        # Espera o campo de busca ficar visível (indica que logou)
        wait = WebDriverWait(self.driver, 120)
        try:
            wait.until(EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')))
        except:
            print("[WHATSAPP] Erro: Tempo esgotado para login.")
            return

        for contato in contatos:
            print(f"[WHATSAPP] Enviando para: {contato}...")
            try:
                # 1. Busca o contato
                caixa_busca = self.driver.find_element(By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]')
                caixa_busca.click()
                caixa_busca.clear()
                caixa_busca.send_keys(contato)
                time.sleep(2)
                caixa_busca.send_keys(Keys.ENTER)
                time.sleep(2)

                # 2. Digita e envia a mensagem
                # Localiza a caixa de texto do chat
                caixa_texto = self.driver.find_element(By.XPATH, '//footer//div[@contenteditable="true"][@data-tab="10"]')
                caixa_texto.click()
                
                # Para mensagens multi-linha, usamos Shift+Enter
                for linha in mensagem.split('\n'):
                    caixa_texto.send_keys(linha)
                    caixa_texto.send_keys(Keys.SHIFT + Keys.ENTER)
                
                caixa_texto.send_keys(Keys.ENTER)
                print(f"[WHATSAPP] ✅ Sucesso para {contato}")
                time.sleep(3)
            except Exception as e:
                print(f"[WHATSAPP] ❌ Erro ao enviar para {contato}: {e}")

    def postar_reddit(self, subreddit, usuario, senha, titulo, texto):
        """
        Faz login no Reddit e posta em um subreddit.
        """
        self.iniciar_driver()
        self.driver.get("https://www.reddit.com/login/")
        wait = WebDriverWait(self.driver, 40)

        try:
            # Login
            wait.until(EC.presence_of_element_located((By.ID, "login-username"))).send_keys(usuario)
            self.driver.find_element(By.ID, "login-password").send_keys(senha)
            self.driver.find_element(By.ID, "login-password").send_keys(Keys.ENTER)
            print("[REDDIT] Aguardando login...")
            time.sleep(10)

            # Vai para o subreddit de postagem
            self.driver.get(f"https://www.reddit.com/r/{subreddit}/submit")
            print(f"[REDDIT] Preparando postagem em r/{subreddit}...")
            
            # Título
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "textarea"))).send_keys(titulo)
            
            # Texto (Body)
            # O Reddit às vezes usa editores ricos complexos, tentamos o método mais comum
            body = self.driver.find_element(By.XPATH, '//div[@role="textbox"]')
            body.click()
            body.send_keys(texto)
            
            print("[REDDIT] Postagem preenchida. Por segurança, você deve clicar em 'Post' ou aguardar...")
            # self.driver.find_element(By.XPATH, '//button[text()="Post"]').click() # Descomente para enviar automático
            
        except Exception as e:
            print(f"[REDDIT] ❌ Erro: {e}")

if __name__ == "__main__":
    # Teste rápido de interface (os dados reais virão do projeto)
    robo = AutomaçãoNavegador()
    # robo.postar_whatsapp(["Meus Contatos"], "Teste de automação robô trends!")
