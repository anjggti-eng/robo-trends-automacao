import os
import json
from datetime import datetime

def atualizar_index_html():
    """
    Gera uma Dashboard Premium e moderna para visualizar os artigos.
    """
    pasta_artigos = "artigos"
    arquivo_index = "index.html"
    
    if not os.path.exists(pasta_artigos):
        print(f"Pasta {pasta_artigos} não encontrada.")
        return

    # Lista todos os arquivos JSON (onde estão os dados dos artigos)
    arquivos_json = [f for f in os.listdir(pasta_artigos) if f.endswith('.json')]
    
    # Ordena por data de modificação (mais recentes primeiro)
    arquivos_json.sort(key=lambda x: os.path.getmtime(os.path.join(pasta_artigos, x)), reverse=True)

    artigos_data = []
    for arq in arquivos_json:
        try:
            with open(os.path.join(pasta_artigos, arq), 'r', encoding='utf-8') as f:
                data = json.load(f)
                data['filename'] = arq.replace('.json', '.html') # Referência ao HTML que geramos
                data['date'] = datetime.fromtimestamp(os.path.getmtime(os.path.join(pasta_artigos, arq))).strftime('%d/%m/%Y %H:%M')
                artigos_data.append(data)
        except:
            continue

    html_content = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Intelligence Factory | Global Trend Analytics</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-hover: #1d4ed8;
            --secondary: #64748b;
            --bg: #f8fafc;
            --card: #ffffff;
            --border: #e2e8f0;
            --text-main: #0f172a;
            --text-muted: #64748b;
            --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
            --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
            --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
        }

        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }

        .container { max-width: 1400px; margin: 0 auto; padding: 40px 20px; }

        /* Header Section */
        header {
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
            margin-bottom: 60px;
            padding-bottom: 30px;
            border-bottom: 1px solid var(--border);
        }

        .brand h1 { 
            font-size: 2.5rem; 
            font-weight: 800; 
            letter-spacing: -1.5px;
            color: var(--text-main);
            margin-bottom: 4px;
        }

        .brand p { color: var(--text-muted); font-weight: 400; font-size: 1.1rem; }

        .status-badge {
            display: flex;
            align-items: center;
            gap: 8px;
            background: #dcfce7;
            color: #166534;
            padding: 8px 16px;
            border-radius: 99px;
            font-size: 0.875rem;
            font-weight: 600;
        }

        .pulse {
            width: 10px;
            height: 10px;
            background: #22c55e;
            border-radius: 50%;
            box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7);
            animation: pulse-green 2s infinite;
        }

        @keyframes pulse-green {
            0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
            70% { transform: scale(1); box-shadow: 0 0 0 10px rgba(34, 197, 94, 0); }
            100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
        }

        /* Stats Section */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 24px;
            margin-bottom: 60px;
        }

        .stat-card {
            background: var(--card);
            padding: 24px;
            border-radius: 20px;
            border: 1px solid var(--border);
            box-shadow: var(--shadow-sm);
        }

        .stat-card span { color: var(--text-muted); font-size: 0.875rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }
        .stat-card h3 { font-size: 2rem; font-weight: 700; margin-top: 8px; color: var(--text-main); }

        /* Articles Grid */
        .section-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 30px; display: flex; align-items: center; gap: 12px; }
        .section-title::before { content: ''; display: block; width: 4px; height: 24px; background: var(--primary); border-radius: 4px; }

        .articles-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
            gap: 32px;
        }

        .article-card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 24px;
            overflow: hidden;
            text-decoration: none;
            color: inherit;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: flex;
            flex-direction: column;
            position: relative;
        }

        .article-card:hover {
            transform: translateY(-8px);
            box-shadow: var(--shadow-lg);
            border-color: var(--primary);
        }

        .card-header {
            height: 220px;
            background: #f1f5f9;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 4rem;
            position: relative;
            overflow: hidden;
        }

        .card-header::after {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, transparent 0%, rgba(0,0,0,0.03) 100%);
        }

        .tag {
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(4px);
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 0.75rem;
            font-weight: 700;
            color: var(--primary);
            text-transform: uppercase;
            letter-spacing: 1px;
            z-index: 2;
        }

        .card-body { padding: 32px; flex-grow: 1; }
        .card-body h2 { font-size: 1.75rem; font-weight: 700; line-height: 1.25; margin-bottom: 16px; color: var(--text-main); }
        .card-body p { color: var(--text-muted); font-size: 1.05rem; line-height: 1.6; margin-bottom: 24px; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }

        .card-footer {
            padding: 24px 32px;
            border-top: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 500;
        }

        .author { display: flex; align-items: center; gap: 10px; color: var(--text-main); }
        .author-img { width: 28px; height: 28px; background: var(--primary); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 12px; font-weight: 800; }
        .date { color: var(--text-muted); font-size: 0.875rem; }

        .btn-read {
            color: var(--primary);
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 6px;
            transition: gap 0.2s;
        }
        .btn-social {
            background: #f1f5f9;
            color: var(--text-main);
            padding: 10px 16px;
            border-radius: 12px;
            font-size: 0.875rem;
            font-weight: 600;
            text-decoration: none;
            display: flex;
            align-items: center;
            gap: 8px;
            transition: all 0.2s;
        }
        .btn-social:hover {
            background: #e2e8f0;
            transform: scale(1.05);
        }
        .article-card:hover .btn-read { gap: 10px; }

        /* Empty State */
        .empty { grid-column: 1 / -1; text-align: center; padding: 120px 0; border: 2px dashed var(--border); border-radius: 32px; }
        .empty h3 { font-size: 1.5rem; margin-bottom: 10px; }
        .empty p { color: var(--text-muted); }

        @media (max-width: 1024px) {
            .stats-grid { grid-template-columns: repeat(2, 1fr); }
            header { flex-direction: column; align-items: flex-start; gap: 20px; }
        }

        @media (max-width: 640px) {
            .stats-grid { grid-template-columns: 1fr; }
            .articles-grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="brand">
                <h1>Intelligence Factory</h1>
                <p>Monitoramento Global e Geração Estratégica AI-Powered • 2026</p>
            </div>
            <div class="status-badge">
                <div class="pulse"></div>
                SISTEMA OPERACIONAL
            </div>
        </header>

        <section class="stats-grid">
            <div class="stat-card">
                <span>Total de Papers</span>
                <h3>""" + str(len(artigos_data)) + """</h3>
            </div>
            <div class="stat-card">
                <span>Model Intelligence</span>
                <h3>Meta Llama 3</h3>
            </div>
            <div class="stat-card">
                <span>Monitoramento</span>
                <h3>24/7 Ativo</h3>
            </div>
            <div class="stat-card">
                <span>Próxima Rodada</span>
                <h3>Sincronizando...</h3>
            </div>
        </section>

        <h2 class="section-title">Relatórios Estratégicos Recentes</h2>
        
        <div class="articles-grid">
    """

    if not artigos_data:
        html_content += """
        <div class="empty">
            <h3>Nenhum relatório encontrado</h3>
            <p>O robô está processando as tendências globais no momento.</p>
        </div>
        """
    else:
        for art in artigos_data:
            titulo = art.get('titulo', 'Analyzing Market Trends')
            resumo = art.get('resumo', 'Aprofundamento estratégico sobre os novos movimentos do setor...')
            data_str = art.get('date', '--/--/--')
            filename = art.get('filename', '#')
            tema = art.get('tema', 'Intelligence').upper()
            
            icon = "📊" if "FINAN" in tema else ("🤖" if "IA" in tema else "⚽")
            
            # Busca Pack Social correspondente
            nome_limpo = arq.replace('.json', '').lower()
            caminho_social_md = f"social_packs/{nome_limpo}.md"
            social_link_html = ""
            if os.path.exists(caminho_social_md):
                social_link_html = f'<a href="{caminho_social_md}" class="btn-social" onclick="event.stopPropagation();">📱 Social Pack</a>'
            
            html_content += f"""
            <div class="article-card" onclick="window.location.href='artigos/{filename}'" style="cursor: pointer;">
                <div class="card-header">
                    <span class="tag">{tema}</span>
                    {icon}
                </div>
                <div class="card-body">
                    <h2>{titulo}</h2>
                    <p>{resumo}</p>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div class="btn-read">Acessar Inteligência &rarr;</div>
                        {social_link_html}
                    </div>
                </div>
                <div class="card-footer">
                    <div class="author">
                        <div class="author-img">AI</div>
                        <span>Strategist AI</span>
                    </div>
                    <span class="date">{data_str}</span>
                </div>
            </div>
            """

    html_content += """
        </div>
    </div>
</body>
</html>
    """

    with open(arquivo_index, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"✨ Dashboard Premium atualizada: '{arquivo_index}'")

if __name__ == "__main__":
    atualizar_index_html()
