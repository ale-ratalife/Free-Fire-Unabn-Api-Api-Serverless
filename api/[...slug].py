# Ban Cheker by RataLife
# Made by RataLife
#
# Version 2: serverless para Vercel.
# Codigo puro (solo libreria estandar de Python). Sin backend extra.
# Cada peticion se consulta al momento, sin base de datos ni cache.
#
# Uso en Vercel: subir esta carpeta y listo.
# Endpoint: https://tu-proyecto.vercel.app/api/check-ban={id}
#
# Made by RataLife

import json
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler

# Made by RataLife
APP_NAME = "Ban Cheker by RataLife"
SIGNATURE = "Made by RataLife"
VERSION = "2.0.0-serverless"

# Endpoint oficial que usa la pagina de soporte (Made by RataLife)
UPSTREAM_URL = "https://ff.garena.com/api/antihack/check_banned"
UPSTREAM_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "X-Requested-With": "B6FksShzIgjfrYImLpTsadjS86sddhFH",
    "Referer": "https://ff.garena.com/en/support/",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
}

# Limites de la ID (Made by RataLife): 8 a 11 digitos. Si excede, no sirve.
MIN_DIGITS = 8
MAX_DIGITS = 11

# Mensajes de la pagina oficial, segun el periodo de baneo (Made by RataLife)
PERIOD_MESSAGES = {
    1: "We have confirmed that this account has used hack(s) and has been banned in this week.",
    2: "We have confirmed that this account has used hack(s) and has been banned in this month.",
    3: "We have confirmed that this account has used hack(s) and has been banned in recent 3 months.",
    4: "We have confirmed that this account has used hack(s) and has been banned in recent 6 months.",
    5: "We have confirmed that this account has used hack(s) and has been banned in recent year.",
    6: "We have confirmed that this account has used hack(s) and has already been banned.",
}
NOT_BANNED_MESSAGE = (
    "There is currently not enough evidence to prove that this account "
    "is using hacks. Thank you for the support!"
)
WRONG_ACCOUNT_MESSAGE = "No matched account."


# Made by RataLife
def base_response():
    """Base de todas las respuestas. Lleva la firma de la API."""
    return {
        "api": APP_NAME,
        "signature": SIGNATURE,
        "version": VERSION,
    }


# Made by RataLife
def validate_uid(uid):
    """Revisa que la ID sea numerica y tenga entre 8 y 11 digitos."""
    uid = (uid or "").strip()
    if not uid.isdigit():
        return False, "La ID debe tener solo numeros."
    if len(uid) < MIN_DIGITS or len(uid) > MAX_DIGITS:
        return False, (
            f"ID invalida. Debe tener entre {MIN_DIGITS} y {MAX_DIGITS} digitos "
            f"(recibidos: {len(uid)})."
        )
    return True, ""


# Made by RataLife
def fetch_ban(uid, lang="en"):
    """Consulta el endpoint oficial. Devuelve el JSON o lanza error."""
    query = urllib.parse.urlencode({"lang": lang, "uid": uid})
    req = urllib.request.Request(
        f"{UPSTREAM_URL}?{query}", headers=UPSTREAM_HEADERS, method="GET"
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode("utf-8"))


# Made by RataLife
def check_ban(uid, lang="en"):
    """Arma la respuesta. Devuelve (codigo_http, dict)."""
    resp = base_response()
    resp["uid"] = uid
    resp["lang"] = lang

    ok, error = validate_uid(uid)
    if not ok:
        resp["status"] = "error"
        resp["valid"] = False
        resp["message"] = error
        return 400, resp

    try:
        data = fetch_ban(uid, lang)
    except urllib.error.HTTPError as e:
        resp["status"] = "error"
        resp["message"] = f"El servidor respondio con codigo {e.code}."
        return 502, resp
    except Exception as e:
        resp["status"] = "error"
        resp["message"] = f"Error al consultar el servidor: {e}"
        return 502, resp

    # La pagina devuelve {"status":"success","data":{"is_banned":0|1,"period":N}}
    # (Made by RataLife)
    if data.get("status") != "success":
        resp["status"] = "error"
        resp["message"] = data.get("msg") or WRONG_ACCOUNT_MESSAGE
        return 404, resp

    info = data.get("data") or {}
    is_banned = bool(info.get("is_banned"))
    period = int(info.get("period") or 0)

    resp["status"] = "success"
    resp["valid"] = True
    resp["is_banned"] = is_banned
    resp["banned"] = is_banned
    resp["ban_period"] = period
    if is_banned:
        resp["message"] = PERIOD_MESSAGES.get(period, PERIOD_MESSAGES[6])
    else:
        resp["message"] = NOT_BANNED_MESSAGE

    # Copia en consola de Vercel (Made by RataLife)
    print(f"[{APP_NAME}] uid={uid} banned={is_banned} period={period}")
    return 200, resp


# Made by RataLife
def route(path, query):
    """Resuelve la ruta de la peticion. Devuelve (codigo_http, dict)."""
    parsed = urllib.parse.urlparse(path)
    clean = parsed.path
    qs = urllib.parse.parse_qs(parsed.query)
    lang = (qs.get("lang") or query.get("lang") or ["en"])[0]

    # Ruta raiz: info de la API (Made by RataLife)
    if clean in ("/", "/api", "/api/"):
        resp = base_response()
        resp["name"] = APP_NAME
        resp["made_by"] = "RataLife"
        resp["endpoints"] = ["/api/check-ban={id}", "/api/check-ban/{id}"]
        resp["id_rules"] = f"Solo numeros, de {MIN_DIGITS} a {MAX_DIGITS} digitos."
        resp["example"] = "/api/check-ban=579828998"
        return 200, resp

    # Endpoint principal: /api/check-ban={id} y alias /api/check-ban/{id}
    # (Made by RataLife)
    marker = "/api/check-ban="
    if marker in clean:
        uid = clean.split(marker, 1)[1].split("/", 1)[0]
        return check_ban(uid, lang)

    marker = "/api/check-ban/"
    if marker in clean:
        uid = clean.split(marker, 1)[1].split("/", 1)[0]
        return check_ban(uid, lang)

    # Forma extra: /api?uid={id} (Made by RataLife)
    if clean in ("/api/index", "/api/index.py"):
        uid = (qs.get("uid") or qs.get("id") or [""])[0]
        if uid:
            return check_ban(uid, lang)

    resp = base_response()
    resp["status"] = "error"
    resp["message"] = "Ruta no encontrada. Usa /api/check-ban={id}"
    return 404, resp


# Made by RataLife
class handler(BaseHTTPRequestHandler):
    """Handler serverless de Vercel. Made by RataLife."""

    # Made by RataLife
    def _send(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()
        self.wfile.write(body)

    # Made by RataLife
    def do_OPTIONS(self):
        self._send(204, {})

    # Made by RataLife
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}
        code, data = route(self.path, query)
        self._send(code, data)

    # Made by RataLife
    def log_message(self, fmt, *args):
        # Silencio: Vercel ya guarda sus propios logs (Made by RataLife)
        return
