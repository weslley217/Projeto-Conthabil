import os
import re
import time
import shutil
import urllib.parse
from datetime import datetime
from typing import Optional

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "conthabil-dom-bot/1.0"})

def _basename_from_url(url: str) -> str:
    path = urllib.parse.urlparse(url).path
    return os.path.basename(path)

def parse_data_publicacao_from_url(url: str) -> Optional[datetime]:
    """
    Extrai data do padrão dom_YYYYMMDD*.pdf
    Retorna datetime.date ou None.
    """
    m = re.search(r"dom_(\d{8})", url)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y%m%d").date()
    except ValueError:
        return None

def download_pdf(url: str, dest_dir: str, timeout: int = 60) -> str:
    os.makedirs(dest_dir, exist_ok=True)
    fname = _basename_from_url(url) or f"dom_{int(time.time())}.pdf"
    dest = os.path.join(dest_dir, fname)

    with SESSION.get(url, stream=True, timeout=timeout) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 64):
                if chunk:
                    f.write(chunk)
    if os.path.getsize(dest) < 1024:
        raise RuntimeError(f"Arquivo muito pequeno (suspeito): {dest}")
    return dest

@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(3), reraise=True)
def upload_to_0x0(file_path: str, timeout: int = 120) -> str:
    """
    Faz upload para 0x0.st via multipart form-data.
    Retorna a URL curta (texto puro).
    """
    with open(file_path, "rb") as f:
        r = SESSION.post("https://0x0.st", files={"file": f}, timeout=timeout)
    r.raise_for_status()
    url = r.text.strip()
    if not url.startswith("https://0x0.st/"):
        raise RuntimeError(f"Resposta inesperada do 0x0.st: {url}")
    return url
