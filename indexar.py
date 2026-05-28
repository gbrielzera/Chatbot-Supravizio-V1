import os
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter

# 1. Configuração dos caminhos
PASTA_SUPRA_LIMPO = "./supra_limpo"
PASTA_BANCO_VETORIAL = "./banco_vetorial"

# 2. Inicializa o banco de dados vetorial local
chroma_client = chromadb.PersistentClient(path=PASTA_BANCO_VETORIAL)

# Define o modelo de emmbedding gratuito que rodará no seu computador
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# Cria ou obtém a "tabela" (collection) no banco
collection = chroma_client.get_or_create_collection(
    name="documentacao_software", 
    embedding_function=embedding_func
)

# 3. Configura o cortador de texto (Chunker)
# Cada pedaço terá cerca de 1000 caracteres, com 200 caracteres de sobra nas pontas
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200,
    length_function=len
)

def processar_e_indexar():
    id_contador = 0
    arquivos_processados = 0
    
    print("Iniciando a fragmentação e indexação... Isso pode levar alguns minutos.")
    
    for raiz, _, arquivos in os.walk(PASTA_SUPRA_LIMPO):
        for arquivo in arquivos:
            if arquivo.endswith('.txt'):
                caminho_completo = os.path.join(raiz, arquivo)
                
                with open(caminho_completo, 'r', encoding='utf-8') as f:
                    texto = f.read()
                
                if not texto.strip():
                    continue
                
                # Corta o texto do arquivo em vários pedaços menores
                chunks = text_splitter.split_text(texto)
                
                documentos = []
                metadados = []
                ids = []
                
                for i, chunk in enumerate(chunks):
                    documentos.append(chunk)
                    # Guarda a origem do arquivo para a IA saber de onde tirou a informação
                    metadados.append({"fonte": arquivo, "parte": i})
                    ids.append(f"doc_{id_contador}")
                    id_contador += 1
                
                # Salva o lote de pedaços no banco de dados
                if documentos:
                    collection.add(
                        documents=documentos,
                        metadatas=metadados,
                        ids=ids
                    )
                
                arquivos_processados += 1
                if arquivos_processados % 500 == 0:
                    print(f"Progresso: {arquivos_processados} arquivos processados...")

    print(f"\nConcluído! Banco de dados criado com sucesso em '{PASTA_BANCO_VETORIAL}'.")
    print(f"Total de fragmentos gerados: {id_contador}")

if __name__ == "__main__":
    processar_e_indexar()