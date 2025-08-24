import os
import re
import time
import pathlib
import requests
from datetime import date, timedelta
from urllib.parse import urlparse
from dotenv import load_dotenv

# --- Selenium ---
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- Resiliência no upload ---
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
DOWNLOAD_DIR = pathlib.Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

OXO_ENDPOINT = "https://0x0.st"  # exigência do projeto


# --------- utilidades ---------
def prev_month_info():
    # return 2024, 6, "2024-06"
    first = date.today().replace(day=1)
    last_prev = first - timedelta(days=1)
    comp = f"{last_prev.year:04d}-{last_prev.month:02d}"
    return last_prev.year, last_prev.month, comp


def mes_nome_portugues(m: int) -> str:
    nomes = [
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    return nomes[m - 1]


def infer_date_from_url(url: str) -> str | None:
    m = re.search(r"dom_(\d{8})", url)
    if not m:
        return None
    y, mth, d = m.group(1)[0:4], m.group(1)[4:6], m.group(1)[6:8]
    return f"{y}-{mth}-{d}"


def filename_from_url(url: str) -> str:
    return pathlib.Path(urlparse(url).path).name or "arquivo.pdf"


def save_stream(url: str, dest: pathlib.Path):
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10),
       retry=retry_if_exception_type(requests.HTTPError))
def upload_to_0x0(file_path: pathlib.Path) -> str:
    with open(file_path, "rb") as f:
        r = requests.post(OXO_ENDPOINT, files={"file": f}, timeout=60)
    r.raise_for_status()
    return r.text.strip()


def post_api(competencia: str, data_publicacao: str, url_publica: str):
    payload = {
        "competencia": competencia,
        "data_publicacao": data_publicacao,
        "url": url_publica,
    }
    r = requests.post(f"{API_URL}/diarios/", json=payload, timeout=30)
    r.raise_for_status()
    return r.json()


# --------- scraper principal ---------
def coletar_links_mes_anterior() -> list[str]:
    ano, mes, comp = prev_month_info()

    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-software-rasterizer")
    chrome_options.add_argument("--window-size=1280,2000")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=chrome_options
    )

    driver.get("https://www.natal.rn.gov.br/dom")

    try:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(2)

        try:
            # Seletores corretos: name="mes" e name="ano"
            select_mes = Select(driver.find_element(By.NAME, "mes"))
            select_ano = Select(driver.find_element(By.NAME, "ano"))
            select_mes.select_by_value(f"{mes:02d}")
            select_ano.select_by_value(str(ano))

            # Encontra o formulário que contém os selects de mês e ano
            form = driver.find_element(By.XPATH, "//form[.//select[@name='mes'] and .//select[@name='ano']]")
            btn_pesquisar = form.find_element(By.XPATH, ".//button[@type='submit']")
            btn_pesquisar.click()

            WebDriverWait(driver, 30).until(
                EC.presence_of_all_elements_located((By.TAG_NAME, "a"))
            )
            time.sleep(2)
        except Exception as e:
            print(f"[aviso] não consegui usar filtro do site: {e}")

        # coleta links de PDFs, mas apenas os da pasta DOM/anexos
        anchors = driver.find_elements(By.CSS_SELECTOR, 'a[href$=".pdf"]')
        links = []
        for a in anchors:
            href = a.get_attribute("href") or ""
            if href.lower().endswith(".pdf") and "DOM/anexos" in href:
                links.append(href)

        unique_links = list(dict.fromkeys(links))

        print(f"✅ Competência detectada: {comp}")
        print(f"🔗 Total de links de publicações encontrados: {len(unique_links)}")
        for lk in unique_links:
            print(f"📄 {lk}")

        return unique_links

    finally:
        driver.quit()


def main():
    ano, mes, competencia = prev_month_info()
    outdir = DOWNLOAD_DIR / competencia
    outdir.mkdir(parents=True, exist_ok=True)

    links = coletar_links_mes_anterior()
    if not links:
        print("⚠️ Nenhuma publicação encontrada para o mês anterior.")
        return

    ok, erros = 0, 0
    for url in links:
        try:
            data_pub = infer_date_from_url(url) or f"{ano:04d}-{mes:02d}-01"
            fname = filename_from_url(url)
            dest = outdir / fname

            save_stream(url, dest)
            print(f"[ok] baixado: {dest}")

            try:
                public_url = upload_to_0x0(dest)
                print(f"[ok] enviado 0x0.st: {public_url}")
            except requests.HTTPError as e:
                if e.response is not None and e.response.status_code == 451:
                    print("[erro] 0x0.st retornou 451 (UNAVAILABLE FOR LEGAL REASONS).")
                    print("      Rode o scraper em outra rede (VPN ou cloud).")
                    raise
                raise

            obj = post_api(competencia, data_pub, public_url)
            print(f"[ok] salvo na API: id={obj.get('id')}")

            ok += 1

        except Exception as ex:
            print(f"[erro] {ex}")
            erros += 1

    print("\nResumo:")
    print(f"  Baixados+Salvos na API: {ok}")
    print(f"  Erros                 : {erros}")


if __name__ == "__main__":
    run_scraper = os.getenv("RUN_SCRAPER", "false").lower() == "true"
    if run_scraper:
        main()
    else:
        print("⚠️ RUN_SCRAPER não está ativo. Scraper não será executado.")
