import json
import anvil.secrets
import anvil.users
import requests


try:
    from apps.ComprasMV.client_code.Globals.utils import check_email
    from apps.ComprasMV.client_code.Globals.exceptions import (
        ApiException,
        AuthenticationFailed,
        NotLoggedInException,
    )
except:
    from ..Globals.utils import check_email
    from ..Globals.exceptions import (
        ApiException,
        AuthenticationFailed,
        NotLoggedInException,
    )

DEBUG = False


class TagoneClient:
    TAGONE_DOMAIN = anvil.secrets.get_secret("TAGONE_DOMAIN")
    BASE_URL = f"https://{TAGONE_DOMAIN}/odata"

    def __init__(self, use_user_cookie=True):
        if DEBUG:
            print("init called, use_user_cookie:", use_user_cookie)
        self.session = requests.Session()
        if use_user_cookie:
            user = anvil.users.get_user()
            cookie = anvil.secrets.decrypt_with_key("COOKIE_KEY", user["tagone_cookie"])
            if cookie:
                self.set_cookie(cookie)

    def set_cookie(self, cookie):
        if DEBUG:
            print("_update_cookie called: cookie set?", cookie is not None)
            print("cookie:", cookie)
        if cookie:
            for c in cookie.split(";"):
                self.session.cookies.set(c.split("=")[0], c.split("=")[1])
            # self.session.cookies.set("TagOneCookie", cookie)
        else:
            self.session.cookies.clear()

    def get_cookie(self):
        cookie_dict = self.session.cookies.get_dict(domain=self.TAGONE_DOMAIN)
        found = ["%s=%s" % (name, value) for (name, value) in cookie_dict.items()]
        if DEBUG:
            print("cookies:", ";".join(found))
        return ";".join(found)
        # return self.session.cookies.get("TagOneCookie")

    def do_login(self, username, password):
        """
        Faz login com TagOne
        Se usuário não existe, é incluído ao fazer login.
        """
        if DEBUG:
            print('do_login called with username="{}"'.format(username))
        username = username.upper()
        url = f"{self.BASE_URL}/Usuario/Login(UserName='{username}',PassWord='{password}',Remember=true)"
        if DEBUG:
            print("url:", url)
        resp = self.session.get(url)
        if resp.status_code == 400:
            print("auth failed, status_code:", resp.status_code)
            raise AuthenticationFailed("Usuário ou senha inválidos!")
        if resp.status_code != 200:
            print("auth failed, status_code:", resp.status_code)
            print(resp.text)
            raise ApiException("Erro desconhecido ao autenticar no TagOne")

        return self.get_user_data()

    def get_user_data(self):
        if DEBUG:
            print("get_user_data called")
        url = f"{self.BASE_URL}/Usuario/GetLoggedClaims"
        claims = {
            "username": "http://schemas.xmlsoap.org/ws/2005/05/identity/claims/name",
            "empresas": "Empresas",
            "empresa_padrao": "EmpresaPadrao",
            "nome": "FullName",
            "email": "Email",
            "codigo_perfil": "Perfil",
        }
        resp = self.session.get(url)
        if resp.status_code == 401:
            self.set_cookie(None)
            raise NotLoggedInException("Autorização negada, faça login no TagOne")
        if resp.status_code != 200:
            print("auth failed, status_code:", resp.status_code)
            print(resp.text)
            raise ApiException("Erro desconhecido ao consultar no TagOne")

        logged_claims = resp.json()

        # usa claims do tagone e converte em um dict
        self.user_data = dict(
            [
                (field, logged_claims["Values"][logged_claims["Keys"].index(key)])
                for field, key in claims.items()
            ]
        )
        self.user_data["username"] = self.user_data["username"].upper()
        self.user_data["empresa_padrao"] = int(self.user_data["empresa_padrao"])
        self.user_data["empresas"] = [
            int(e) for e in self.user_data["empresas"].split(",")
        ]
        if not check_email(self.user_data["email"]):
            self.user_data["email"] = None

        return self.user_data

    def do_logout(self):
        self.set_cookie(None)
        self.user_data = None


def tagone_http(method: str, url: str, payload: dict = None):
    client = TagoneClient()
    url = url.replace("    ", "").replace("\n", "")
    if method == "GET":
        resp = client.session.get(client.BASE_URL + url)
    elif method == "POST":
        resp = client.session.post(client.BASE_URL + url, json=payload)
    elif method == "DELETE":
        resp = client.session.delete(client.BASE_URL + url, json=payload)
    else:
        raise Exception(f"Method {method} not implemented")
    try:
        data = resp.json()
    except:
        return resp.text
    return data["value"] if "value" in data else data


@anvil.server.callable
def tagone_get(url):
    return tagone_http("GET", url)


@anvil.server.callable
def tagone_post(url, payload):
    return tagone_http("POST", url, payload)


@anvil.server.callable
def tagone_delete(url, payload):
    return tagone_http("DELETE", url, payload)


@anvil.server.callable
def tagone_upload_anexo(codigo_produto: int, content: anvil.BlobMedia):
    print("tagone_upload_anexo called")
    client = TagoneClient()

    payload = {"CodigoProduto": codigo_produto, "Observacao": "", "CodigoAnexoTipo": 1}

    files = {
        "Anexo": (None, json.dumps(payload), "application/json"),
        "file": (content.name, content.get_bytes(), "application/octet-stream"),
    }

    resp = client.session.post(client.BASE_URL + "/Anexo/Upload", files=files)

    try:
        data = resp.json()
    except:
        return resp.text
    return data["value"] if "value" in data else data
