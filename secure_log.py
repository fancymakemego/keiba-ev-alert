"""記録（亀AI推奨＝有料情報を含む）を暗号化して log/YYYY-MM-DD.enc に保存する。

鍵は環境変数 LOG_KEY（GitHub Secrets。好きな長い文字列）から作る。公開リポジトリでも中身は読めない。
"""
import base64
import hashlib
import json
import os
import pathlib

from cryptography.fernet import Fernet

LOG_DIR = pathlib.Path(__file__).parent / "log"


def _f():
    key = os.environ.get("LOG_KEY")
    if not key:
        raise RuntimeError("LOG_KEY が未設定")
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(key.encode()).digest()))


# 午前の部と午後の部は同時に動くので、部ごとに別ファイル（DATE-am.enc / DATE-pm.enc）にする。
# 同じファイルを両方が作ると、後から保存する方が git の衝突で消えていた（2026-11〜12 の午後の部）。
def _files(date):
    return sorted(LOG_DIR.glob(f"{date}*.enc"))


def _read(p):
    return json.loads(_f().decrypt(p.read_bytes()))


def load(date):
    recs = []
    for p in _files(date):
        recs += _read(p)
    return recs


def append(date, rec, part="all"):
    p = LOG_DIR / f"{date}-{part}.enc"
    recs = _read(p) if p.exists() else []
    recs.append(rec)
    LOG_DIR.mkdir(exist_ok=True)
    p.write_bytes(_f().encrypt(json.dumps(recs, ensure_ascii=False).encode()))


def dates():
    return sorted({p.stem[:10] for p in LOG_DIR.glob("*.enc")})
