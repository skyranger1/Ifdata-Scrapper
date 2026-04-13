import os
import urllib.parse


def conf_proxy(host="proxy.inf.bndes.net", port=8080, userid=None, password=None):
    """
    Configura proxy HTTP/HTTPS.

    Args:
        host (str): endereço do proxy
        port (int): porta do proxy
        userid (str, opcional): usuário do proxy
        password (str, opcional): senha do proxy

    Retorna:
        dict: dicionário com chaves 'http' e 'https' para requests
    """
    if userid is None:
        userid = input("User ID: ")

    if password is None:
        # input() normal, funciona no Jupyter (atenção: senha será visível)
        password = input(f"Senha de {userid}: ")

    pwd_encoded = urllib.parse.quote(password)
    proxy_url = f"http://{userid}:{pwd_encoded}@{host}:{port}"

    os.environ["HTTP_PROXY"] = proxy_url
    os.environ["HTTPS_PROXY"] = proxy_url

    return {"http": proxy_url, "https": proxy_url}