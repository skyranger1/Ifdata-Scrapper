import os
import pandas as pd


# -------- CONVERSÕES DE PARÂMETROS --------

def trimestre_para_nomes(ano: int, trimestre: int) -> str:
    mapa = {1: "03", 2: "06", 3: "09", 4: "12"}
    if trimestre not in mapa:
        raise ValueError("Trimestre deve ser 1, 2, 3 ou 4.")
    return f"{ano}{mapa[trimestre]}"


def tipo_instituicao(instituicao: int) -> str:
    validos = {1, 2, 3, 4}
    if instituicao not in validos:
        raise ValueError("Tipo da instituição deve ser 1, 2, 3 ou 4.")
    return str(instituicao)


def tipo_relatorio(relatorio) -> str:
    if relatorio == "T":
        return "T"
    try:
        relatorio = int(relatorio)
    except (ValueError, TypeError):
        raise ValueError(f"Tipo do relatório inválido: {relatorio!r}")
    if relatorio not in range(1, 100):
        raise ValueError(f"Tipo do relatório inválido: {relatorio!r}")
    return str(relatorio)


# -------- PERSISTÊNCIA --------

def salvar_csv(df: pd.DataFrame, ano: int, trimestre: int, sufixo: str = "") -> str:
    """
    Salva o DataFrame em ./historico/ifdata_{ano}_T{trimestre}{sufixo}.csv.
    Retorna o caminho do arquivo salvo.
    """
    pasta = "./historico"
    os.makedirs(pasta, exist_ok=True)

    nome_arquivo = f"ifdata_{ano}_T{trimestre}{sufixo}.csv"
    caminho = os.path.join(pasta, nome_arquivo)

    df.to_csv(caminho, index=False)
    print(f"\nArquivo salvo em: {caminho}")
    return caminho


def salvar_csv_merged(df: pd.DataFrame, sufixo: str = "_merged") -> str:
    """
    Salva o DataFrame resultante de um merge em ./historico/ifdata{sufixo}.csv.
    Retorna o caminho do arquivo salvo.
    """
    pasta = "./historico"
    os.makedirs(pasta, exist_ok=True)

    nome_arquivo = f"ifdata{sufixo}.csv"
    caminho = os.path.join(pasta, nome_arquivo)

    df.to_csv(caminho, index=False)
    print(f"\nArquivo merged salvo em: {caminho}")
    return caminho