import itertools
import sys
import time


def loading(stop_event, mensagem="Carregando"):

    spinner = itertools.cycle(["|", "/", "-", "\\"])

    while not stop_event.is_set():
        sys.stdout.write(f"\r{mensagem} {next(spinner)}")
        sys.stdout.flush()
        time.sleep(0.1)

    sys.stdout.write("\r")
    sys.stdout.flush()


def juntar_ifdata(df_val, df_cad):

    # garante que a coluna usada no merge existe
    if "CodInst" not in df_cad.columns:
        raise ValueError("df_cad não possui coluna 'CodInst' para merge")

    df_final = df_val.merge(
        df_cad,
        on="CodInst",
        how="left"
    )

    return df_final