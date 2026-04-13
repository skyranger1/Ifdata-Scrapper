import requests
import pandas as pd
from filters import trimestre_para_nomes, tipo_instituicao, tipo_relatorio, salvar_csv, salvar_csv_merged
from utils import juntar_ifdata


# -------- FETCH INDIVIDUAL --------

def fetch_ifdata(
    ano: int,
    trimestre: int,
    instituicao: int,
    relatorio,
    proxies=None
) -> pd.DataFrame | None:
    """
    Baixa os dados de valores e cadastro da API do IFData,
    faz o join interno e salva um CSV individual em ./historico/.
    Retorna o DataFrame final ou None se não houver dados.
    """

    # -------- CONVERSÕES DOS PARÂMETROS --------
    data      = trimestre_para_nomes(ano, trimestre)
    tipo_inst = tipo_instituicao(instituicao)
    tipo_rel  = tipo_relatorio(relatorio)

    # -------- URLs --------
    url_val = (
        "https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata/IfDataValores"
        "(AnoMes=@AnoMes,TipoInstituicao=@TipoInstituicao,Relatorio=@Relatorio)"
        f"?@AnoMes={data}"
        f"&@TipoInstituicao={tipo_inst}"
        f"&@Relatorio='{tipo_rel}'"
        "&$format=json"
    )

    url_cad = (
        "https://olinda.bcb.gov.br/olinda/servico/IFDATA/versao/v1/odata/IfDataCadastro"
        "(AnoMes=@AnoMes)"
        f"?@AnoMes={data}"
        "&$format=json"
    )

    # -------- REQUISIÇÕES --------
    print(f"\nBaixando valores: {url_val}\n")
    r_val = requests.get(url_val, proxies=proxies, timeout=180)
    r_val.raise_for_status()
    dados_val = r_val.json().get("value", [])

    print(f"Baixando cadastro: {url_cad}\n")
    r_cad = requests.get(url_cad, proxies=proxies, timeout=60)
    r_cad.raise_for_status()
    dados_cad = r_cad.json().get("value", [])

    if not dados_val:
        print(f"Nenhum dado encontrado para {ano} T{trimestre}.")
        return None

    # -------- DATAFRAMES --------
    df_val = pd.json_normalize(dados_val)
    df_cad = pd.json_normalize(dados_cad)

    # -------- JOIN VAL + CAD --------
    df_final = juntar_ifdata(df_val, df_cad)

    # -------- SALVA CSV INDIVIDUAL --------
    salvar_csv(df_final, ano, trimestre)

    return df_final


# -------- MERGE DE MÚLTIPLOS FETCHES --------

def merge_ifdata(dfs: list, sufixo: str = "_merged") -> pd.DataFrame:
    """
    Recebe uma lista de DataFrames retornados por fetch_ifdata,
    ignora os None, concatena e remove duplicatas.
    Salva o resultado em ./historico/ifdata{sufixo}.csv.
    Retorna o DataFrame merged.
    """
    dfs_validos = [df for df in dfs if df is not None]

    if not dfs_validos:
        raise ValueError("Nenhum DataFrame válido para realizar o merge.")

    df_merged = pd.concat(dfs_validos, ignore_index=True).drop_duplicates()

    print(f"\nMerge concluído: {len(df_merged)} linhas ({len(dfs_validos)} relatório(s) combinado(s)).")

    salvar_csv_merged(df_merged, sufixo=sufixo)

    return df_merged