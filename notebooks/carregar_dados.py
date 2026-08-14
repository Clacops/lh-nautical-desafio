import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, types

# Carrega o arquivo .env que está na raiz do projeto
load_dotenv()

# Puxa as credenciais de forma segura pelas variáveis de ambiente
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

# Monta a string de conexão de forma segura
STRING_CONEXAO = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Caminho dos seus CSVs
PASTA_CSVS = r"C:\Users\Clarice\OneDrive\Documentos\INCIDIUM\desafio\lh_nautical"

def carregar_dados_para_banco():
    engine = create_engine(STRING_CONEXAO)
    
    arquivos = [f for f in os.listdir(PASTA_CSVS) if f.endswith(".csv")]
    print(f"Total de arquivos CSV encontrados: {len(arquivos)}")
    
    for arquivo in arquivos:
        nome_tabela = os.path.splitext(arquivo)[0].lower()
        caminho_completo = os.path.join(PASTA_CSVS, arquivo)
        
        print(f"Carregando: {nome_tabela}...")
        df = pd.read_csv(caminho_completo)
        
        # Mapeamento para garantir que colunas numéricas longas entrem como texto
        tipos_colunas = {
            'phone': types.VARCHAR(50),
            'tax_id': types.VARCHAR(50),
            'cpf': types.VARCHAR(50),
            'nfe_access_key': types.VARCHAR(100),
            'barcode_ean': types.VARCHAR(50)
        }
        
        # Carregamento robusto para o banco
        df.to_sql(
            name=nome_tabela, 
            con=engine, 
            if_exists='append', 
            index=False,
            dtype=tipos_colunas
        )
        print(f"-> Tabela '{nome_tabela}' carregada!")

    print("\nProcesso de carregamento completo concluído com sucesso!")

if __name__ == "__main__":
    carregar_dados_para_banco()