from datetime import date, datetime
import pandas as pd
import logging
import unicodedata
import os
import re

def obter_primeira_evolucao(dataframe: pd.DataFrame) -> pd.DataFrame:
    #Função responsável por filtrar a primeira evolução do dia classificada como 'S'

    primeira_evolucao = (
    dataframe.groupby('NR_ATENDIMENTO')['DT_EVOLUCAO'].min().reset_index()
    )

    resultado = dataframe.merge(
        primeira_evolucao,
        on=['NR_ATENDIMENTO', 'DT_EVOLUCAO'],
        how='inner'
    )[[colum for colum in dataframe.columns]]

    total_atendimentos_aptos = resultado.shape[0]
    lista_atendimentos = resultado['NR_ATENDIMENTO'].to_list()
    print("\n=== RELATÓRIO DE PROCESSAMENTO ===")
    print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"Total de atendimentos aptos: {total_atendimentos_aptos}")
    print(f"Atendimentos: {lista_atendimentos}")
    
    return resultado

def preprocessar_texto(texto):
    if pd.isna(texto):
        return ''
    texto = str(texto).lower()
    texto = re.sub(r'[^a-záàâãéèêíïóôõöúçñ\s]', ' ', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def preprocessar_texto_v2(texto):
    if pd.isna(texto):
        return ''
    # Converte para string e maiúsculas
    texto = str(texto).upper()
    # Remove acentos usando normalização Unicode
    texto = ''.join(c for c in unicodedata.normalize('NFKD', texto) if unicodedata.category(c) != 'Mn')
    # Remove caracteres que não sejam letras ou espaços
    texto = re.sub(r'[^A-Z\s]', ' ', texto)
    # Normaliza espaços
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def formatar_ascii(text):
    formatted_text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ASCII')
    return formatted_text.lower()

def remover_quebra_texto(texto):
    texto = re.sub(r'\s*\n\s*', ' ', texto)
    return texto 

def limpar_html(texto):
    soup = BeautifulSoup(str(texto), "html.parser")
    texto_limpo = soup.get_text(separator=' ')
    texto_limpo = re.sub(r'\s+', ' ', texto_limpo).strip()
    return texto_limpo

def salvar_arquivo(df, path, file_name):

    file_path = os.path.join(path) + file_name
    df.to_excel(file_path)

#Função para extrair X palavras pré e Y palavras pós a cada termo encontrado na evolução
def extrair_contexto_por_palavras(texto, pre=4, pos=3):
    expressoes_positivas = [
        r'TOT\s+SOB\s+VM',
        r'TQT\s+SOB\s+VM', 
        r'IOT\s+SOB\s+VM',
        r'TOT\s+EM\s+VM',
        r'TQT\s+EM\s+VM',
        r'EVOLUI\s+EM\s+VM',
        r'ASPIRAR\s+VAS',
        r'ASPIRACAO\s+.*\s+VAS',
        r'SISTEMA\s+FECHADO',
        r'TRACH\s+CARE',
        r'ASPIRO\s+.*\s+SECRECAO',
        r'ASPIRADO\s+.*\s+SECRECAO',
        r'HIPERSECRETIVO',
        r'NECESSIDADE\s+.*\s+ASPIRACAO'
    ]

    expressoes_negativas = [
        r'SEM\s+NECESSIDADE\s+ASPIR',
        r'NAO\s+ASPIR'
    ]

    if not isinstance(texto, str):
        return None

    resultados_positivos = []
    resultados_negativos = []

    # verifica negativos
    for padrao in expressoes_negativas:
        if re.search(padrao, texto):
            resultados_negativos.append(padrao)

    # verifica positivos e extrai contexto
    palavras = texto.split()
    for padrao in expressoes_positivas:
        match = re.search(padrao, texto)
        if match:
            # encontra índice da primeira palavra do match
            inicio_char = match.start()
            fim_char = match.end()

            # calcula contexto em palavras
            palavras_idx = [m.start() for m in re.finditer(r'\S+', texto)]
            i = next((idx for idx, pos in enumerate(palavras_idx) if pos >= inicio_char), 0)
            contexto = " ".join(palavras[max(0, i - pre):min(len(palavras), i + pos + 1)])
            resultados_positivos.append(contexto)

    if resultados_positivos:
        return " ".join(resultados_positivos)
    elif resultados_negativos:
        return " ".join(resultados_negativos)
    else:
        return ""