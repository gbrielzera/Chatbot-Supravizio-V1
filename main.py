import os
import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI

# 1. Configuração para Rodar Localmente (Ollama)
# Apontamos para o endereço local do Ollama no seu PC
client = OpenAI(
    base_url='http://localhost:11434/v1/',
    api_key='ollama'  # O Ollama ignora a chave, mas a biblioteca exige qualquer texto
)

PASTA_BANCO_VETORIAL = "./banco_vetorial"

# 2. Conecta ao seu Banco Vetorial de 8390 fragmentos
chroma_client = chromadb.PersistentClient(path=PASTA_BANCO_VETORIAL)
embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = chroma_client.get_collection(name="documentacao_software", embedding_function=embedding_func)

def buscar_contexto(pergunta, top_n=7):
    """Busca os fragmentos mais relevantes no banco de dados"""
    resultados = collection.query(
        query_texts=[pergunta],
        n_results=top_n
    )
    contexto = "\n---\n".join(resultados['documents'][0])
    fontes = [meta['fonte'] for meta in resultados['metadatas'][0]]
    return contexto, fontes

def perguntar_ia(pergunta):
    # Passo A: Busca a informação na sua documentação limpa
    contexto, fontes = buscar_contexto(pergunta)
    
    # Passo B: Prompt do sistema para travar alucinações
    prompt_sistema = (
        "Você é um assistente técnico especialista na documentação do nosso software.\n"
        "Use APENAS o contexto fornecido abaixo para responder à pergunta do usuário de forma clara e objetiva.\n"
        "Se a resposta não puder ser encontrada no contexto, diga honestamente: 'Não encontrei essa informação na documentação.'\n\n"
        f"CONTEXTO DA DOCUMENTAÇÃO:\n{contexto}"
    )
    
    # Passo C: Envia para o modelo local do Ollama
    try:
        resposta = client.chat.completions.create(
            model="qwen3:8b", # Altere aqui caso tenha baixado o 'llama3.2'
            messages=[
                {"role": "system", "content": prompt_sistema},
                {"role": "user", "content": pergunta}
            ],
            temperature=0.2
        )
        
        print("\n🤖 Resposta da IA (Local):")
        print(resposta.choices[0].message.content)
        print("\n📂 Fontes consultadas:", ", ".join(set(fontes)))
        print("\n\n\n\n\n")
        
    except Exception as e:
        print(f"\n❌ Erro ao conectar com o Ollama local: {e}")
        print("Verifique se o Ollama está aberto e rodando no seu computador.")

# 3. Loop do Chat no Terminal
if __name__ == "__main__":
    print("🤖 Chatbot Local da Documentação Ativo! (Digite 'sair' para encerrar)")
    print("-" * 50)
    
    while True:
        pergunta_usuario = input("\n👤 Você: ")
        if pergunta_usuario.lower() == 'sair':
            break
        if not pergunta_usuario.strip():
            continue
            
        print("Buscando no banco de dados local e gerando resposta...")
        perguntar_ia(pergunta_usuario)