# -*- coding: utf-8 -*-
import os
import sys
import re
import json
import hmac
import time
import uuid
import base64
import random
import string
import hashlib
import threading
import unicodedata
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

urllib3.disable_warnings()

# ═══════════════════════════════════════════════════════════════
#  CONFIG
# ═══════════════════════════════════════════════════════════════
THREADS_COUNT = 8
DEFAULT_REGION = "BD"
NAME_PREFIX = "STARK"
PASSWORD_PREFIX = "FOUK_BY_STARK_"

API_BASE = "https://100067.connect.garena.com"
MAJOR_BASE = "https://loginbp.ppmainecoonghj.com"
API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

REGION_LANG = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
    "SAC": "es", "VN": "vi", "TW": "zh", "BR": "pt",
}

DEVICES = [
    ("SM-S918B", "Jio", "Adreno 740"),
    ("SM-S908B", "Airtel", "Adreno 730"),
    ("OnePlus 11", "Airtel", "Adreno 740"),
    ("Xiaomi 13 Pro", "BSNL", "Adreno 660"),
    ("Pixel 7 Pro", "Vodafone", "Mali-G78"),
    ("Nothing Phone 2", "Jio", "Adreno 730"),
]

COOKIES = [
    "datadome=y23Z3X17pgkMHEt5zY8dqxC6BIf7WJMgC0RXNbqifHT7t9zajKe_hegFb1Ie9_7JixXpz7FRGVodOn~mWPk_NrqIIhUOXDYqKOahzoRQcyEy77GWEMcdA9_MqPJeM5qv",
    "datadome=oYpIhVco_RFvLHe_T9KFd5wuY0gcQuNfrlt4rHJY5QOkwv4TGt8gPMK32MbHuBdzJyfXnXlfzNZT_2tHr2kys8AMYT2~T71QP1S78_7Pdx4JLOXdSrflPT6cOX2vsyJh",
]

_XOR_KEYSTREAM = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

FIELD_22 = bytes.fromhex(
    "4747524501010100620200001052aa0d669c6a368f08338060d2ee0690053af84a41edcd3558556ec10f24f4"
    "6c93ac64ca41a16732c46a2cb071246a79b8929032f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e"
    "1a0d80819fef8aabf03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb8ffc0517"
    "ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdbd66534d5a061359cdfd1fb680cd37918"
    "df9fdb3cf7d80067b0a3506c90063cf62b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821"
    "be800883abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe2ec41ceb880cd862"
    "49eb71693f79f0bccf9e590c3fae12519fe08c7a1905d0927690109e0df28574bb14847225db1a59230e6662"
    "ed7730e15ff9a6c815cb41b420edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f74862f82c21d6694bac53f8ce"
    "80312a30068a6276a641c19b11d0305c6fe2f531ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d"
    "4171e38f9ac0b173f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86c976591a"
    "9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc675936391312f688f89627845df222a91156"
    "555225be36f9714a0ba50246d0f003bda3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c143965"
    "44a930b98ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4629612287d4ee3ec"
    "5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe5d4872b2e98e651510c971667f3aca8b59f3e9d5"
    "0e43"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "accounts.json")
TXT_PATH = os.path.join(BASE_DIR, "accounts.txt")

_tl = threading.local()


# ═══════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════
def _get_session():
    s = getattr(_tl, "s", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        ad = HTTPAdapter(
            max_retries=Retry(total=0, connect=0, read=0, status=0),
            pool_connections=20,
            pool_maxsize=40,
        )
        s.mount("https://", ad)
        s.mount("http://", ad)
        s.headers.update({"Connection": "Keep-Alive", "Accept-Encoding": "gzip, deflate"})
        _tl.s = s
    return s


def _sign(payload: str) -> str:
    return hmac.new(API_HEX_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _encrypt(raw: bytes) -> bytes:
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(raw, AES.block_size))


def _varint(n: int) -> bytes:
    if n < 0:
        return b""
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _proto(fields: dict) -> bytes:
    out = bytearray()
    for fn, v in fields.items():
        if isinstance(v, int):
            out.extend(_varint((fn << 3) | 0) + _varint(v))
        elif isinstance(v, (str, bytes)):
            ev = v.encode() if isinstance(v, str) else v
            out.extend(_varint((fn << 3) | 2) + _varint(len(ev)) + ev)
    return bytes(out)


def _make_name(prefix=NAME_PREFIX) -> str:
    clean = unicodedata.normalize("NFKD", prefix).encode("ascii", "ignore").decode("ascii")
    clean = "".join(c for c in clean if c.isalnum())
    if not clean or not clean[0].isalpha():
        clean = "A" + clean
    combo = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
    return f"{clean[:8]}_{combo}"


def _make_password() -> str:
    s = "".join(random.choice(string.ascii_letters + string.digits) for _ in range(8))
    return f"{PASSWORD_PREFIX}{s}"


def _field14(open_id: str) -> bytes:
    ob = open_id.encode("utf-8")
    return bytes(ob[i] ^ _XOR_KEYSTREAM[i % 32] for i in range(len(ob)))


def _login_proto(open_id, access_token, lang, region) -> bytes:
    model, carrier, gpu = random.choice(DEVICES)
    android_ver = random.choice(["11", "12", "13", "14"])
    api_lvl = 30 + int(android_ver) - 11
    ip = f"{random.randint(1, 223)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"
    fields = {
        3: datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        4: "free fire",
        5: 4,
        7: "1.132.1",
        8: "2019116753",
        9: f"Android OS {android_ver} / API-{api_lvl} (SP1A.210812.016.C2)",
        10: "Handheld",
        11: model,
        12: 1280,
        13: 720,
        14: "240",
        15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX AVX2 | 2400 | 4",
        16: random.choice([5951, 6000, 6100, 5500, 6500]),
        17: gpu,
        18: "OpenGL ES 3.1 v1.46",
        19: f"Google|{uuid.uuid4()}",
        20: ip,
        21: lang,
        22: open_id,
        23: "4",
        24: "Handheld",
        25: model,
        26: region,
        29: access_token,
        30: 1,
        41: carrier,
        42: "WIFI",
        92: random.choice([19788, 20000, 21000]),
        93: "android_max",
        97: 1,
        98: 1,
        99: "4",
        100: "4",
        104: 77149,
        105: 1,
    }
    return _encrypt(_proto(fields))


# ═══════════════════════════════════════════════════════════════
#  FAST ACCOUNT CREATION (Guest -> Token -> MajorRegister -> MajorLogin JWT)
# ═══════════════════════════════════════════════════════════════
def create_one(region="BD", stop_evt=None):
    reg = str(region or DEFAULT_REGION).upper()
    lang = REGION_LANG.get(reg, "en")
    session = _get_session()

    try:
        if stop_evt and stop_evt.is_set():
            return None

        dev_model, _, _ = random.choice(DEVICES)
        ua = f"GarenaMSDK/4.0.44({dev_model} ;Android 13;{lang};{reg};app 2.127.1 2019118047;)"
        password = _make_password()
        name = _make_name()

        # 1) Guest Register
        reg_body = '{"app_id":100067,"client_type":2,"password":"%s","source":2}' % password
        rh = {
            "Host": "100067.connect.garena.com",
            "User-Agent": ua,
            "Cookie": random.choice(COOKIES),
            "Accept": "application/json",
            "Content-Type": "application/json; charset=utf-8",
            "Authorization": f"Signature {_sign(reg_body)}",
        }
        r = session.post(f"{API_BASE}/api/v2/oauth/guest:register", headers=rh, data=reg_body, timeout=10)
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        uid = j["data"]["uid"]

        if stop_evt and stop_evt.is_set():
            return None

        # 2) Token Grant
        dev_id = f"02-{uuid.uuid4()}"
        tok_body = (
            '{"client_id":100067,"client_secret":"%s","client_type":2,'
            '"device_id":"%s","password":"%s","response_type":"token","uid":%s}'
        ) % (API_HEX_KEY, dev_id, password, uid)
        th = dict(rh)
        th["Authorization"] = f"Signature {_sign(tok_body)}"
        r = session.post(f"{API_BASE}/api/v2/oauth/guest/token:grant", headers=th, data=tok_body, timeout=10)
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        access_token = j["data"]["access_token"]
        open_id = j["data"]["open_id"]

        if stop_evt and stop_evt.is_set():
            return None

        # 3) MajorRegister
        mh = {
            "Host": "loginbp.ppmainecoonghj.com",
            "User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": "1789535859",
            "Authorization": f"Bearer {access_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": "OB55",
            "Content-Type": "application/octet-stream",
            "X-Unity-Version": "2018.4.12f1",
        }
        reg_ok = False
        for cand_name in (name, _make_name("PLY")):
            enc_reg = _encrypt(_proto({
                1: cand_name,
                2: access_token,
                3: open_id,
                5: 102000007,
                6: 4,
                7: 1,
                13: 1,
                14: _field14(open_id),
                15: lang,
                16: 1,
                22: FIELD_22,
            }))
            r = session.post(f"{MAJOR_BASE}/MajorRegister", headers=mh, data=enc_reg, timeout=10)
            if r.status_code == 200:
                name = cand_name
                reg_ok = True
                break
            if "dirty" not in (r.text or "").lower():
                break
        if not reg_ok:
            return None

        # 4) MajorLogin + ChooseRegion (if lock_region doesn't match target server)
        enc_login = _login_proto(open_id, access_token, lang, reg)
        r = session.post(f"{MAJOR_BASE}/MajorLogin", headers=mh, data=enc_login, timeout=10)
        if r.status_code != 200 or len(r.content) < 20:
            return None

        m = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", r.content)
        if not m:
            return None
        jwt_token = m.group(0).decode("utf-8", errors="ignore")

        pb = jwt_token.split(".")[1]
        pb += "=" * ((4 - len(pb) % 4) % 4)
        claims = json.loads(base64.urlsafe_b64decode(pb))

        lock_reg = str(claims.get("lock_region") or claims.get("noti_region") or "").upper()
        target_aliases = ["IND", "IN"] if reg == "IND" else [reg]
        if lock_reg not in target_aliases:
            ch_hdr = dict(mh)
            ch_hdr["Authorization"] = f"Bearer {jwt_token}"
            for reg_try in target_aliases:
                cr = session.post(f"{MAJOR_BASE}/ChooseRegion", headers=ch_hdr, data=_encrypt(_proto({1: reg_try})), timeout=10)
                if cr.status_code == 200:
                    r2 = session.post(f"{MAJOR_BASE}/MajorLogin", headers=mh, data=enc_login, timeout=10)
                    if r2.status_code == 200:
                        m2 = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", r2.content)
                        if m2:
                            jwt_token = m2.group(0).decode("utf-8", errors="ignore")
                            pb2 = jwt_token.split(".")[1]
                            pb2 += "=" * ((4 - len(pb2) % 4) % 4)
                            claims = json.loads(base64.urlsafe_b64decode(pb2))
                    break

        acc_id = claims.get("account_id") or claims.get("external_id") or claims.get("uid")
        if not acc_id:
            return None

        return {
            "uid": str(uid),
            "password": password,
            "account_id": str(acc_id),
            "name": name,
            "region": reg,
            "jwt_token": jwt_token,
            "date_created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception:
        return None


def save_accounts(accounts):
    have_txt = set()
    if os.path.exists(TXT_PATH):
        try:
            with open(TXT_PATH, "r", encoding="utf-8") as f:
                for ln in f:
                    if ":" in ln:
                        have_txt.add(ln.strip().split(":", 1)[0])
        except Exception:
            pass
    with open(TXT_PATH, "a", encoding="utf-8") as f:
        for a in accounts:
            if a["uid"] not in have_txt:
                f.write(f"{a['uid']}:{a['password']}\n")
                have_txt.add(a["uid"])

    existing = []
    if os.path.exists(JSON_PATH):
        try:
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                existing = json.load(f) or []
        except Exception:
            existing = []
    have_json = {str(a.get("uid")) for a in existing if isinstance(a, dict)}
    for a in accounts:
        if a["uid"] not in have_json:
            existing.append(a)
            have_json.add(a["uid"])
    tmp = JSON_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)
    os.replace(tmp, JSON_PATH)


def _select_options():
    print("\n=== SERVER SELECTION ===")
    print("  [1] Bangladesh (BD)")
    print("  [2] India (IND)")
    while True:
        s_ch = input("Select Server (1/2): ").strip().upper()
        if s_ch in ("1", "BD"):
            region = "BD"
            break
        if s_ch in ("2", "IND", "IN"):
            region = "IND"
            break
        print("Invalid choice! Enter 1 (BD) or 2 (IND).")

    print("\n=== ACCOUNT COUNT ===")
    print("  [1] 4 Accounts")
    print("  [2] 8 Accounts")
    while True:
        c_ch = input("How many accounts? (1=4 / 2=8): ").strip()
        if c_ch == "1":
            target_count = 4
            break
        if c_ch == "2":
            target_count = 8
            break
        if c_ch.isdigit() and int(c_ch) > 0:
            target_count = int(c_ch)
            break
        print("Invalid choice! Enter 1 (4 accounts) or 2 (8 accounts).")

    return region, target_count


def main():
    region, target_count = _select_options()

    print(f"\nGenerating {target_count} accounts ({region})...", flush=True)
    t0 = time.time()
    accounts = []
    lock = threading.Lock()
    stop = threading.Event()

    def worker():
        fails = 0
        while not stop.is_set():
            res = create_one(region, stop_evt=stop)
            if res:
                fails = 0
                with lock:
                    if len(accounts) >= target_count:
                        stop.set()
                        return
                    accounts.append(res)
                    n = len(accounts)
                    print(f"[{n}/{target_count}] {res['name']} | {res['uid']}:{res['password']} | ID:{res['account_id']}", flush=True)
                    if n >= target_count:
                        stop.set()
                        return
            else:
                fails += 1
                if fails > 20:
                    return
                time.sleep(0.05)

    with ThreadPoolExecutor(max_workers=THREADS_COUNT) as ex:
        futs = [ex.submit(worker) for _ in range(THREADS_COUNT)]
        for f in futs:
            f.result()

    accounts = accounts[:target_count]
    if accounts:
        save_accounts(accounts)
    print(f"Done: {len(accounts)}/{target_count} in {time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    main()