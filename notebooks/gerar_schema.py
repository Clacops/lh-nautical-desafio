import csv
import os

# Caminho onde estão os arquivos CSV (ajuste se necessário para a sua pasta)
PASTA_CSVS = r"C:\Users\Clarice\OneDrive\Documentos\INCIDIUM\desafio\lh_nautical"
ARQUIVO_SAIDA = os.path.join(PASTA_CSVS, "schema.sql")

def inferir_tipo_dado(valor):
    """Infere o tipo de dado SQL com base no valor de uma célula."""
    if valor is None or valor.strip() == "":
        return None
    
    # Remove espaços
    valor = valor.strip()
    
    # Tenta identificar Inteiro
    try:
        int(valor)
        return "INTEGER"
    except ValueError:
        pass

    # Tenta identificar Decimal/Numérico
    try:
        # Substitui vírgula por ponto caso venha no formato brasileiro
        float(valor.replace(",", "."))
        return "NUMERIC"
    except ValueError:
        pass

    # Se não for número, assume texto padrão
    return "VARCHAR(255)"

def analisar_colunas_csv(caminho_arquivo):
    """Lê o CSV usando a biblioteca padrão 'csv' para determinar colunas e tipos."""
    with open(caminho_arquivo, mode="r", encoding="utf-8") as f:
        # Detecta o delimitador automaticamente se necessário, ou usa vírgula
        sample = f.read(2048)
        f.seek(0)
        
        try:
            dialect = csv.Sniffer().sniff(sample)
            delimitador = dialect.delimiter
        except Exception:
            delimitador = ","

        leitor = csv.reader(f, delimiter=delimitador)
        cabecalho = next(leitor, None)
        
        if not cabecalho:
            return []

        # Pega algumas linhas de amostra para inferir os tipos
        amostras_linhas = []
        for i, linha in enumerate(leitor):
            if i < 50:  # Olha até 50 linhas para ter boa precisão
                amostras_linhas.append(linha)
            else:
                break

        tipos_colunas = []
        for col_idx, nome_coluna in enumerate(cabecalho):
            # Limpa o nome da coluna para evitar caracteres inválidos no SQL
            nome_limpo = nome_coluna.strip().lower().replace(" ", "_").replace("-", "_")
            
            tipo_encontrado = "VARCHAR(255)" # Tipo padrão de segurança
            
            # Testa os valores da coluna nas linhas de amostra
            for linha in amostras_linhas:
                if col_idx < len(linha):
                    tipo_inferido = inferir_tipo_dado(linha[col_idx])
                    if tipo_inferido:
                        tipo_encontrado = tipo_inferido
                        if tipo_inferido == "VARCHAR(255)":
                            # Se achou texto, já pode parar de procurar para essa coluna
                            break
                            
            tipos_colunas.append((nome_limpo, tipo_encontrado))
            
        return tipos_colunas

def gerar_schema_sql():
    """Varre a pasta, lê os CSVs e gera o arquivo schema.sql consolidado."""
    instrucoes_sql = []
    
    # Lista todos os arquivos na pasta
    arquivos = os.listdir(PASTA_CSVS)
    
    for arquivo in arquivos:
        if arquivo.endswith(".csv"):
            nome_tabela = os.path.splitext(arquivo)[0].lower()
            caminho_completo = os.path.join(PASTA_CSVS, arquivo)
            
            print(f"Processando tabela: {nome_tabela}...")
            colunas = analisar_colunas_csv(caminho_completo)
            
            if colunas:
                linhas_def = []
                for nome_col, tipo_col in colunas:
                    linhas_def.append(f"    {nome_col} {tipo_col}")
                
                # Monta o comando CREATE TABLE para o PostgreSQL
                sql_tabela = f"CREATE TABLE IF NOT EXISTS {nome_tabela} (\n" + ",\n".join(linhas_def) + "\n);\n"
                instrucoes_sql.append(sql_tabela)

    # Escreve o resultado no arquivo schema.sql
    with open(ARQUIVO_SAIDA, mode="w", encoding="utf-8") as f_out:
        f_out.write("\n".join(instrucoes_sql))
        
    print(f"\nSucesso! Arquivo 'schema.sql' gerado em: {ARQUIVO_SAIDA}")

if __name__ == "__main__":
    gerar_schema_sql()