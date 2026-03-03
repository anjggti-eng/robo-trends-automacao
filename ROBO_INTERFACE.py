import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
import threading
import sys
import os
import io
import contextlib

# Força o uso de UTF-8 para evitar erros de Unicode em ambientes Windows
os.environ["PYTHONIOENCODING"] = "utf-8"

# Redirecionador de Console para o Tkinter
class ConsoleRedirector(io.TextIOBase):
    def __init__(self, widget):
        self.widget = widget

    def write(self, string):
        if string:
            # Usa root.after para garantir segurança entre threads ao atualizar a UI
            try:
                self.widget.master.after(0, lambda: self._safe_write(string))
            except:
                pass
        return len(string)

    def _safe_write(self, string):
        try:
            self.widget.insert(tk.END, string)
            self.widget.see(tk.END)
        except:
            pass

class RoboApp:
    def get_base_path(self):
        """ Retorna o caminho base do executável ou script, ajustando se estiver em /dist """
        if getattr(sys, 'frozen', False):
            path = os.path.dirname(sys.executable)
        else:
            path = os.path.dirname(os.path.abspath(__file__))
        
        # Se o executável estiver dentro de 'dist', sobe um nível para encontrar as pastas do projeto
        if os.path.basename(path).lower() == "dist":
            path = os.path.dirname(path)
            
        return path

    def __init__(self, root):
        self.root = root
        self.root.title("roblog • Premium Command Center")
        self.root.geometry("1100x950")
        self.root.configure(bg="#0d1117")
        
        # Cores Premium
        self.colors = {
            "bg": "#0d1117",
            "card": "#161b22",
            "accent": "#2f81f7",
            "success": "#238636",
            "warning": "#d29922",
            "text": "#c9d1d9",
            "text_bright": "#ffffff",
            "border": "#30363d"
        }

        # Estilos Customizados
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configurar estilo Dark para widgets padrão
        self.style.configure("TFrame", background=self.colors["bg"])
        self.style.configure("TLabelframe", background=self.colors["bg"], foreground=self.colors["accent"], bordercolor=self.colors["border"])
        self.style.configure("TLabelframe.Label", background=self.colors["bg"], foreground=self.colors["accent"], font=("Segoe UI", 10, "bold"))
        
        # Botões Customizados
        self.style.configure("Premium.TButton", padding=10, relief="flat", background=self.colors["accent"], foreground="#fff", font=("Segoe UI", 10, "bold"))
        self.style.map("Premium.TButton", background=[('active', '#1f6feb'), ('disabled', '#21262d')])
        
        self.style.configure("Success.TButton", padding=10, relief="flat", background=self.colors["success"], foreground="#fff", font=("Segoe UI", 10, "bold"))
        self.style.map("Success.TButton", background=[('active', '#2ea043'), ('disabled', '#21262d')])
        
        self.style.configure("Diag.TButton", padding=10, relief="flat", background="#30363d", foreground="#fff", font=("Segoe UI", 10, "bold"))
        self.style.map("Diag.TButton", background=[('active', '#484f58'), ('disabled', '#21262d')])

        # Layout Principal com Scroll
        main_container = tk.Frame(self.root, bg=self.colors["bg"])
        main_container.pack(fill="both", expand=True)

        # Header Glassmorphism Style
        header_frame = tk.Frame(main_container, bg="#161b22", height=100)
        header_frame.pack(fill="x")
        
        header_content = tk.Frame(header_frame, bg="#161b22")
        header_content.pack(pady=20, padx=40, fill="x")

        title_label = tk.Label(header_content, text="ROBLOG • COMMAND CENTER", bg="#161b22", fg=self.colors["accent"], font=("Inter", 22, "bold"))
        title_label.pack(side="left")

        # Botão Reset no Header
        self.btn_reset = ttk.Button(header_content, text="RESET API", style="Premium.TButton", command=self.reset_api)
        self.btn_reset.pack(side="right")

        # Corpo da Aplicação
        body_frame = tk.Frame(main_container, bg=self.colors["bg"], padx=40, pady=20)
        body_frame.pack(fill="both", expand=True)

        # --- GRID LAYOUT ---
        # SEÇÃO: POSTAGEM INDIVIDUAL
        manual_frame = tk.LabelFrame(body_frame, text=" ⚡ FAST PUBLISH ", bg=self.colors["bg"], padx=20, pady=20)
        manual_frame.pack(fill="x", pady=(0, 20))

        # Assunto e Blog em linha
        row1 = tk.Frame(manual_frame, bg=self.colors["bg"])
        row1.pack(fill="x")

        # Coluna Assunto
        col_assunto = tk.Frame(row1, bg=self.colors["bg"])
        col_assunto.pack(side="left", fill="x", expand=True, padx=(0, 20))
        tk.Label(col_assunto, text="Topic Content:", bg=self.colors["bg"], fg=self.colors["text"], font=("Segoe UI", 9)).pack(anchor="w")
        self.entry_assunto = tk.Entry(col_assunto, font=("Segoe UI", 12), bg=self.colors["card"], fg=self.colors["text_bright"], insertbackground="white", borderwidth=1, relief="solid", highlightthickness=1, highlightbackground=self.colors["border"])
        self.entry_assunto.pack(fill="x", pady=5)

        # Coluna Blog
        col_blog = tk.Frame(row1, bg=self.colors["bg"])
        col_blog.pack(side="left", padx=(0, 20))
        tk.Label(col_blog, text="Destination Blog:", bg=self.colors["bg"], fg=self.colors["text"], font=("Segoe UI", 9)).pack(anchor="w")
        
        self.blogs = {
            "Destaques William John (Pautas)": "pautas",
            "Finanças Pessoais": "financas",
            "Renda Extra": "renda_extra",
            "Tecnologia Prática": "tecnologia_pratica",
            "Carreiras e Negócios": "carreiras_negocios"
        }
        self.combo_blog = ttk.Combobox(col_blog, values=list(self.blogs.keys()), state="readonly", width=35)
        self.combo_blog.set("Destaques William John (Pautas)")
        self.combo_blog.pack(pady=5)

        # Botão Manual
        self.btn_manual = ttk.Button(row1, text="🚀 PUBLISH NOW", style="Success.TButton", command=self.run_manual)
        self.btn_manual.pack(side="left", pady=(15, 0))

        # --- SEÇÃO: AUTOMATION & TOOLS ---
        tools_frame = tk.Frame(body_frame, bg=self.colors["bg"])
        tools_frame.pack(fill="x", pady=10)

        # Bloco Automação
        auto_block = tk.LabelFrame(tools_frame, text=" 🤖 AI AUTOMATION ", bg=self.colors["bg"], padx=20, pady=20)
        auto_block.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.btn_run = ttk.Button(auto_block, text="🔍 SCAN TRENDS", style="Premium.TButton", command=self.run_now)
        self.btn_run.pack(side="left", padx=5, fill="x", expand=True)
        
        self.btn_auto = ttk.Button(auto_block, text="🕒 24H AUTO-MODE", style="Premium.TButton", command=self.run_auto)
        self.btn_auto.pack(side="left", padx=5, fill="x", expand=True)

        # Bloco Batch
        batch_block = tk.LabelFrame(tools_frame, text=" 📂 BATCH TOOLS ", bg=self.colors["bg"], padx=20, pady=20)
        batch_block.pack(side="left", fill="both", expand=True, padx=(10, 0))
        
        self.btn_upload = ttk.Button(batch_block, text="CSV Batch", style="Diag.TButton", command=self.upload_csv)
        self.btn_upload.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_diag = ttk.Button(batch_block, text="Diagnostic", style="Diag.TButton", command=self.run_diag)
        self.btn_diag.pack(side="left", padx=5, fill="x", expand=True)

        # --- SEÇÃO: SOCIAL MEDIA HUB ---
        social_frame = tk.LabelFrame(body_frame, text=" 📡 SOCIAL MEDIA HUB ", bg=self.colors["bg"], padx=20, pady=15)
        social_frame.pack(fill="x", pady=(0, 10))

        self.btn_social_config = ttk.Button(social_frame, text="⚙️ Config Social", style="Diag.TButton", command=self.run_config_social)
        self.btn_social_config.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_social_pack = ttk.Button(social_frame, text="📱 Gerar Social Pack", style="Premium.TButton", command=self.run_social_pack)
        self.btn_social_pack.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_fb_test = ttk.Button(social_frame, text="🔵 Testar Facebook", style="Diag.TButton", command=self.run_fb_test)
        self.btn_fb_test.pack(side="left", padx=5, fill="x", expand=True)

        self.btn_wa_test = ttk.Button(social_frame, text="💬 Testar WhatsApp", style="Diag.TButton", command=self.run_wa_test)
        self.btn_wa_test.pack(side="left", padx=5, fill="x", expand=True)

        # --- CONSOLE AREA ---
        console_frame = tk.Frame(body_frame, bg=self.colors["bg"])
        console_frame.pack(fill="both", expand=True, pady=(20, 0))

        tk.Label(console_frame, text="SYSTEM INTELLIGENCE LOG:", bg=self.colors["bg"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).pack(anchor="w")
        
        # ScrolledText estilizado
        self.console = scrolledtext.ScrolledText(
            console_frame, 
            height=18, 
            bg="#010409", 
            fg="#79c0ff", 
            padx=15, 
            pady=15,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            font=("Consolas", 11),
            undo=True
        )
        self.console.pack(fill="both", expand=True, pady=10)

        # Redirecionar sys.stdout e sys.stderr
        self.redirector = ConsoleRedirector(self.console)
        # sys.stdout = self.redirector
        # sys.stderr = self.redirector


    def log(self, text):
        # Garante segurança entre threads
        self.root.after(0, lambda: self._safe_log(text))

    def _safe_log(self, text):
        self.console.insert(tk.END, text + "\n")
        self.console.see(tk.END)

    def run_in_thread(self, target_func, *args):
        def task():
            self.lock_ui()
            try:
                # Garante que estamos na pasta correta
                base_path = self.get_base_path()
                os.chdir(base_path)
                
                # Captura o print do script para o console do Tkinter
                with contextlib.redirect_stdout(self.redirector), contextlib.redirect_stderr(self.redirector):
                    try:
                        target_func(*args)
                    except Exception as e:
                        print(f"\n[FALHA NO PROCESSO] {str(e)}")
            except Exception as e:
                self.root.after(0, lambda: self.log(f"[ERRO DE SISTEMA] {e}"))
            finally:
                self.root.after(0, self.unlock_ui)

        threading.Thread(target=task, daemon=True).start()

    def lock_ui(self):
        for btn in [self.btn_run, self.btn_auto, self.btn_upload,
                    self.btn_manual, self.btn_diag, self.btn_social_config,
                    self.btn_social_pack, self.btn_fb_test, self.btn_wa_test]:
            btn.state(['disabled'])

    def unlock_ui(self):
        for btn in [self.btn_run, self.btn_auto, self.btn_upload,
                    self.btn_manual, self.btn_diag, self.btn_social_config,
                    self.btn_social_pack, self.btn_fb_test, self.btn_wa_test]:
            btn.state(['!disabled'])

    def run_manual(self):
        assunto = self.entry_assunto.get().strip()
        blog_nome = self.combo_blog.get()
        tema_cod = self.blogs[blog_nome]
        
        if not assunto:
            messagebox.showwarning("Aviso", "Por favor, digite um assunto.")
            return

        # Importação Dinâmica para garantir que PyInstaller capture tudo
        try:
            from gerador_manual import postagem_manual
            self.log(f"--- Iniciando Postagem Manual: {assunto} ---")
            self.run_in_thread(postagem_manual, assunto, tema_cod)
        except Exception as e:
            self.log(f"[ERRO DE IMPORT] {e}")

    def upload_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if file_path:
            try:
                from gerador_por_csv import processar_csv_pautas
                self.log(f"--- Processando Lote CSV: {file_path} ---")
                self.run_in_thread(processar_csv_pautas, file_path)
            except Exception as e:
                self.log(f"[ERRO DE IMPORT] {e}")

    def run_now(self):
        try:
            from main import executar_pipeline
            self.log("--- Executando Busca de Tendências Real-Time ---")
            self.run_in_thread(executar_pipeline)
        except Exception as e:
            self.log(f"[ERRO DE IMPORT] {e}")

    def run_auto(self):
        try:
            from servico_automacao import iniciar_automacao
            self.log("--- Modo 24h Ativado ---")
            # Usa o intervalo padrão de 30 minutos ou o que estiver no script
            self.run_in_thread(iniciar_automacao, 30)
        except Exception as e:
            self.log(f"[ERRO DE IMPORT] {e}")

    def run_diag(self):
        try:
            from diagnostico import diagnostico
            self.log("--- Iniciando Diagnóstico do Sistema ---")
            self.run_in_thread(diagnostico)
        except Exception as e:
            self.log(f"[ERRO DE IMPORT] {e}")

    def reset_api(self):
        if messagebox.askyesno("Confirmar", "Deseja realmente deletar o token de acesso Google?"):
            if os.path.exists("token.pickle"):
                os.remove("token.pickle")
                self.log("[RESET] Token removido. O robo pedira novo acesso no proximo post.")
            else:
                self.log("[INFO] Nenhum token encontrado.")

    def run_config_social(self):
        """Abre o wizard de configuracao de redes sociais."""
        try:
            from configurar_social import main as config_main
            self.log("--- Abrindo Configurador de Redes Sociais ---")
            self.run_in_thread(config_main)
        except Exception as e:
            self.log(f"[ERRO] {e}")

    def run_social_pack(self):
        """Gera Social Pack para o assunto digitado no campo Topic Content."""
        assunto = self.entry_assunto.get().strip()
        blog_nome = self.combo_blog.get()
        tema_cod = self.blogs.get(blog_nome, "pautas")

        if not assunto:
            messagebox.showwarning("Aviso", "Digite um assunto/titulo no campo Topic Content.")
            return

        def _gerar():
            from gerador_social import gerar_pack_social, salvar_pack_local
            self.log(f"[SOCIAL] Gerando pack para: {assunto}")
            pack = gerar_pack_social(assunto, assunto, tema=tema_cod)
            if pack:
                caminho = salvar_pack_local(assunto, pack)
                self.log(f"[SOCIAL] Pack salvo em: {caminho}")
                self.log("[SOCIAL] Copie os textos da pasta social_packs/ e poste nas redes!")
            else:
                self.log("[SOCIAL] Erro ao gerar pack. Verifique se o LM Studio esta rodando.")

        self.run_in_thread(_gerar)

    def run_fb_test(self):
        """Testa o token do Facebook e faz um post de teste."""
        def _testar():
            from publicador_facebook import verificar_token, publicar_facebook
            self.log("[FACEBOOK] Verificando token...")
            valido = verificar_token()
            if valido:
                self.log("[FACEBOOK] Token OK! Enviando post de teste...")
                publicar_facebook(
                    mensagem="[TESTE RoboTrends] Sistema de publicacao automatica ativo!",
                    link_artigo="https://vetor-digital.blogspot.com",
                    tema="pautas"
                )
            else:
                self.log("[FACEBOOK] Token invalido. Configure FB_PAGE_TOKEN no arquivo .env")

        self.run_in_thread(_testar)

    def run_wa_test(self):
        """Abre o WhatsApp Web para configurar a sessao (scan QR Code)."""
        def _testar():
            import os as _os
            from automacao_browser import AutomaçãoNavegador
            contatos = [c.strip() for c in _os.getenv("WHATSAPP_CONTATOS", "").split(",") if c.strip() and c.strip() != "Anotacoes"]
            if not contatos:
                self.log("[WHATSAPP] Configure WHATSAPP_CONTATOS no .env primeiro.")
                return
            self.log(f"[WHATSAPP] Abrindo para {len(contatos)} contato(s)...")
            auto = AutomaçãoNavegador()
            auto.postar_whatsapp(contatos, "[TESTE RoboTrends] Automacao WhatsApp funcionando!")
            self.log("[WHATSAPP] Teste concluido!")

        self.run_in_thread(_testar)

if __name__ == "__main__":
    # Importacoes fantasmas para o PyInstaller localizar TODAS as dependencias
    import openai
    import googleapiclient
    import bs4
    import requests
    import dotenv
    import selenium
    import webdriver_manager
    # Novos modulos
    import gerador_social
    import publicador_facebook
    import automacao_browser
    import configurar_social
    
    root = tk.Tk()
    app = RoboApp(root)
    root.mainloop()
