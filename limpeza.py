import os
from bs4 import BeautifulSoup

# Defina as pastas (ajuste os caminhos se necessário)
PASTA_HTML = "./supra_db"  # Pasta onde estão seus 8200 arquivos
PASTA_TEXTO_LIMPO = "./supra_limpo"  # Pasta onde os TXTs serão salvos

# Cria a pasta de destino se ela não existir
os.makedirs(PASTA_TEXTO_LIMPO, exist_ok=True)

def limpar_html(caminho_arquivo):
    with open(caminho_arquivo, 'r', encoding='utf-8', errors='ignore') as f:
        html_content = f.read()
    
    soup = BeautifulSoup(html_content, 'lxml')
    
    # 1. Remover elementos que só trazem "ruído"
    for elemento in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
        elemento.decompose()
        
    # 2. Extrair o texto limpo, mantendo uma quebra de linha organizada
    # O separator='\n' garante que os parágrafos não fiquem colados
    texto_limpo = soup.get_text(separator='\n')
    
    # 3. Limpeza extra: remover linhas em branco excessivas
    linhas = [linha.strip() for list_linha in texto_limpo.splitlines() if (linha := list_linha.strip())]
    
    return '\n'.join(linhas)

def processar_todos_arquivos():
    contador = 0
    
    # Percorre a pasta inteira (inclusive subpastas, se houver)
    for raiz, diretorios, arquivos in os.walk(PASTA_HTML):
        for arquivo in arquivos:
            if arquivo.endswith('.html') or arquivo.endswith('.htm'):
                caminho_completo = os.path.join(raiz, arquivo)
                
                # Executa a limpeza
                conteudo_limpo = limpar_html(caminho_completo)
                
                # Define o nome do novo arquivo .txt
                nome_txt = os.path.splitext(arquivo)[0] + ".txt"
                caminho_salvamento = os.path.join(PASTA_TEXTO_LIMPO, nome_txt)
                
                # Salva o texto limpo
                with open(caminho_salvamento, 'w', encoding='utf-8') as f:
                    f.write(conteudo_limpo)
                
                contador += 1
                if contador % 500 == 0:
                    print(f"Progresso: {contador} arquivos limpos...")

    print(f"\nSucesso total! {contador} arquivos HTML foram limpos e salvos em '{PASTA_TEXTO_LIMPO}'.")

if __name__ == "__main__":
    processar_todos_arquivos()