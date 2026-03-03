import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# Escopos necessários
SCOPES = ['https://www.googleapis.com/auth/blogger']

def obter_servico_blogger():
    """
    Autentica e retorna o serviço da API do Blogger com limpeza automática de token inválido.
    """
    creds = None
    
    # Tenta carregar o token existente
    if os.path.exists('token.pickle'):
        try:
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)
            
            # 🔥 CORREÇÃO 403: Se o escopo salvo for diferente do atual, apaga o token e pede login de novo
            if creds and hasattr(creds, 'scopes'):
                if not set(creds.scopes) == set(SCOPES):
                    print("🔄 Escopo mudou ou permissões insuficientes. Reiniciando autenticação...")
                    os.remove('token.pickle')
                    creds = None
        except Exception as e:
            print(f"⚠️ Erro ao ler token: {e}. Resetando...")
            if os.path.exists('token.pickle'): os.remove('token.pickle')
            creds = None
    
    # Se não houver credenciais válidas, inicia o fluxo de login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except:
                os.remove('token.pickle')
                return obter_servico_blogger() # Tenta novamente do zero
        else:
            if not os.path.exists('client_secrets.json'):
                print("❌ ERRO: Arquivo 'client_secrets.json' não encontrado!")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file('client_secrets.json', SCOPES)
            # prompt='consent' garante que apareça a caixa para marcar a permissão de escrita
            creds = flow.run_local_server(
                port=0, 
                timeout_seconds=300, 
                prompt='consent',
                access_type='offline'
            )
        
        # Salva o novo token
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    service = build('blogger', 'v3', credentials=creds)
    
    try:
        user_info = service.users().get(userId='self').execute()
        print(f"👤 Autenticado como: {user_info.get('displayName')} ({user_info.get('url')})")
    except:
        pass

    return service

def publicar_blogger(titulo, conteudo, blog_id=None, tags=None):
    """
    Publica um artigo no Blogger.
    """
    # Limpa o ID para remover espaços acidentais
    blog_id = str(blog_id or os.getenv("BLOGGER_ID")).strip()
    if not blog_id or blog_id == "None":
        return False

    service = obter_servico_blogger()
    if not service: return False

    body = {
        'kind': 'blogger#post',
        'title': titulo,
        'content': conteudo
    }

    if tags:
        if isinstance(tags, str):
            body['labels'] = [t.strip() for t in tags.split(",") if t.strip()]
        else:
            body['labels'] = tags

    try:
        # Tenta publicar direto
        request = service.posts().insert(blogId=blog_id, body=body, isDraft=False)
        result = request.execute()
        url = result.get('url')
        print(f"✅ Artigo publicado no Blogger! Link: {url}")
        return url
    except Exception as e:
        error_msg = str(e)
        if "403" in error_msg:
            print(f"\n🚫 ACESSO NEGADO PELO GOOGLE (403)")
            print(f"O blog ID {blog_id} foi encontrado, mas você não deu permissão de ESCRITA.")
            print("\nCOMO RESOLVER EM 30 SEGUNDOS:")
            print("1. Feche esta janela preta.")
            print("2. DELETE o arquivo 'token.pickle' na pasta do robô.")
            print("3. Rode o robô novamente.")
            print("4. NO NAVEGADOR: Marque a caixa 'Visualizar, editar e excluir seus blogs'.")
            print("   (Se você não marcar essa caixa azul, o robô não consegue postar!)")
        else:
            print(f"❌ Erro ao publicar no Blogger: {e}")
        return None
