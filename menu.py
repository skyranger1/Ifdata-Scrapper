import threading
import ipywidgets as widgets
from IPython.display import display
from proxy import conf_proxy
from scraper import fetch_ifdata, merge_ifdata
from utils import loading


def menu():
    titulo = widgets.HTML("<h1>IFData Downloader</h1>")

    # -------- OPÇÃO DE MERGE --------
    fazer_merge = widgets.Checkbox(value=False, description="Merge dos relatórios")

    # -------- PROXY --------
    usar_proxy = widgets.Checkbox(value=True, description="Usar proxy")
    userid = widgets.Text(description="User ID:")
    senha = widgets.Password(description="Senha:")

    def toggle_proxy_fields(change):
        vis = "" if change["new"] else "none"
        userid.layout.display = vis
        senha.layout.display = vis

    userid.layout.display = "" if usar_proxy.value else "none"
    senha.layout.display = "" if usar_proxy.value else "none"
    usar_proxy.observe(toggle_proxy_fields, names="value")

    # -------- LINHAS DE RELATÓRIO --------
    linhas = []
    container = widgets.VBox([])

    def criar_linha(index=0):
        lbl = widgets.HTML(f"<b>Relatório {index + 1}</b>")

        ano = widgets.IntText(
            value=2023,
            description="Ano:",
            layout=widgets.Layout(width="150px")
        )
        trimestre = widgets.Dropdown(
            options=[1, 2, 3, 4],
            description="Trimestre:",
            layout=widgets.Layout(width="160px")
        )
        instituicao = widgets.Dropdown(
            options={
                "Conglomerados Prudenciais e Instituições Independentes": 1,
                "Conglomerados Financeiros e Instituições Independentes": 2,
                "Instituições Individuais": 3,
                "Instituições com Operações de Câmbio": 4,
            },
            description="Instituição:",
            layout=widgets.Layout(width="420px")
        )
        relatorio = widgets.Dropdown(
            options={
                "Resumo": 1,
                "Ativo": 2,
                "Passivo": 3,
                "Resultado": 4,
                "Todos": "T",
            },
            description="Relatório:",
            layout=widgets.Layout(width="200px")
        )
        btn_remover = widgets.Button(
            description="✕ Remover",
            button_style="danger",
            layout=widgets.Layout(width="110px")
        )

        box = widgets.VBox([
            lbl,
            widgets.HBox([ano, trimestre]),
            widgets.HBox([instituicao, relatorio]),
            btn_remover,
            widgets.HTML("<hr style='border:1px solid #ddd; margin:6px 0'>"),
        ])

        entrada = dict(lbl=lbl, ano=ano, trimestre=trimestre,
                       instituicao=instituicao, relatorio=relatorio, box=box)

        def on_remover(b, e=entrada):
            if len(linhas) > 1:
                linhas.remove(e)
                atualizar_container()

        btn_remover.on_click(on_remover)
        return entrada

    def atualizar_container():
        for i, linha in enumerate(linhas):
            linha["lbl"].value = f"<b>Relatório {i + 1}</b>"
        container.children = [l["box"] for l in linhas]

    linhas.append(criar_linha(0))
    atualizar_container()

    btn_adicionar = widgets.Button(
        description="+ Adicionar Relatório",
        button_style="info",
        layout=widgets.Layout(width="200px")
    )

    def on_adicionar(b):
        linhas.append(criar_linha(len(linhas)))
        atualizar_container()

    btn_adicionar.on_click(on_adicionar)

    # -------- BOTÃO PRINCIPAL --------
    botao = widgets.Button(
        description="Baixar IFData",
        button_style="success",
        layout=widgets.Layout(width="160px")
    )
    output = widgets.Output()

    def executar(b):
        with output:
            output.clear_output()

            proxies = None
            if usar_proxy.value:
                proxies = conf_proxy(userid=userid.value, password=senha.value)

            resultados = []

            for i, linha in enumerate(linhas):
                print(f"\n[{i + 1}/{len(linhas)}] Baixando Relatório {i + 1}...")

                stop_event = threading.Event()
                t = threading.Thread(
                    target=loading,
                    args=(stop_event, f"Baixando relatório {i + 1}"),
                    daemon=True
                )
                t.start()

                try:
                    df = fetch_ifdata(
                        ano=linha["ano"].value,
                        trimestre=linha["trimestre"].value,
                        instituicao=linha["instituicao"].value,
                        relatorio=linha["relatorio"].value,
                        proxies=proxies,
                    )
                finally:
                    stop_event.set()
                    t.join()

                if df is not None:
                    print(f"  ✔ Relatório {i + 1} baixado ({len(df)} linhas).")
                    resultados.append(df)
                else:
                    print(f"  ✘ Relatório {i + 1} sem dados.")

            if not resultados:
                print("\nNenhum dado foi baixado.")
                return

            if fazer_merge.value and len(resultados) > 1:
                merge_ifdata(resultados)
            elif not fazer_merge.value and len(resultados) > 1:
                print(f"\n{len(resultados)} relatórios salvos individualmente (merge desativado).")
            else:
                print("\nDownload concluído com sucesso!")

    botao.on_click(executar)

    # -------- LAYOUT --------
    display(
        titulo,
        widgets.HTML("<b><h2>Relatórios</h2></b>"),
        container,
        btn_adicionar,
        widgets.HTML("<hr>"),
        fazer_merge,
        usar_proxy,
        userid,
        senha,
        botao,
        output,
    )