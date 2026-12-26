# Ban Cheker by RataLife
# Made by RataLife
#
# API en Python que revisa si una cuenta de Free Fire esta baneada.
# Usa el mismo endpoint que la pagina oficial https://ff.garena.com/en/support/
#
# Made by RataLife

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import requests

# Made by RataLife
APP_NAME = "Ban Cheker by RataLife"
SIGNATURE = "Made by RataLife"
VERSION = "1.0.0"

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

app = FastAPI(
    title=APP_NAME,
    description=f"{APP_NAME} - {SIGNATURE}",
    version=VERSION,
)


# Made by RataLife
def base_response():
    """Base de todas las respuestas. Lleva la firma de la API."""
    return {
        "api": APP_NAME,
        "signature": SIGNATURE,
        "version": VERSION,
    }


# Made by RataLife
def validate_uid(uid: str):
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
def check_ban(uid: str, lang: str = "en"):
    """Consulta el endpoint oficial y arma la respuesta."""
    resp = base_response()
    resp["uid"] = uid
    resp["lang"] = lang

    ok, error = validate_uid(uid)
    if not ok:
        resp["status"] = "error"
        resp["valid"] = False
        resp["message"] = error
        return JSONResponse(status_code=400, content=resp)

    try:
        r = requests.get(
            UPSTREAM_URL,
            params={"lang": lang, "uid": uid},
            headers=UPSTREAM_HEADERS,
            timeout=15,
        )
        data = r.json()
    except Exception as e:
        resp["status"] = "error"
        resp["message"] = f"Error al consultar el servidor: {e}"
        return JSONResponse(status_code=502, content=resp)

    # La pagina devuelve {"status":"success","data":{"is_banned":0|1,"period":N}}
    # (Made by RataLife)
    if data.get("status") != "success":
        resp["status"] = "error"
        resp["message"] = data.get("msg") or WRONG_ACCOUNT_MESSAGE
        return JSONResponse(status_code=404, content=resp)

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

    # Copia en consola (Made by RataLife)
    print(f"[{APP_NAME}] uid={uid} banned={is_banned} period={period}")
    return resp


# Made by RataLife
@app.get("/api/check-ban={uid}")
def check_ban_eq(uid: str, lang: str = "en"):
    """Endpoint principal: /api/check-ban={id}"""
    return check_ban(uid, lang)


# Made by RataLife
@app.get("/api/check-ban/{uid}")
def check_ban_slash(uid: str, lang: str = "en"):
    """Alias del endpoint: /api/check-ban/{id}"""
    return check_ban(uid, lang)


# Made by RataLife
@app.get("/")
def home(request: Request):
    """Info de la API."""
    resp = base_response()
    resp["name"] = APP_NAME
    resp["made_by"] = "RataLife"
    resp["endpoints"] = [
        "/api/check-ban={id}",
        "/api/check-ban/{id}",
    ]
    resp["id_rules"] = f"Solo numeros, de {MIN_DIGITS} a {MAX_DIGITS} digitos."
    resp["example"] = str(request.base_url).rstrip("/") + "/api/check-ban=579828998"
    return resp


# Made by RataLife
if __name__ == "__main__":
    import uvicorn

    print(f"=== {APP_NAME} ({SIGNATURE}) ===")
    print("Servidor en http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)
