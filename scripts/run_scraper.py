import os
import requests
from scraper.dom_scraper import scrape_dom
from app.services.uploader import upload_to_0x0
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://localhost:8000")
DOWNLOAD_DIR = "downloads"

def main():
    pdf_urls = scrape_dom(DOWNLOAD_DIR)
    for url in pdf_urls:
        filename = url.split("/")[-1]
        local_path = os.path.join(DOWNLOAD_DIR, filename)
        # Aguarda o arquivo ser baixado
        for _ in range(10):
            if os.path.exists(local_path):
                break
            import time; time.sleep(1)
        if not os.path.exists(local_path):
            print(f"Arquivo não encontrado: {local_path}")
            continue
        uploaded_url = upload_to_0x0(local_path)
        if uploaded_url:
            print(f"Arquivo {filename} enviado: {uploaded_url}")
            # Envia para a API
            data = {
                "competencia": filename[:7],  # Ajuste conforme padrão do nome
                "data_publicacao": filename[:10],  # Ajuste conforme padrão do nome
                "url": uploaded_url
            }
            resp = requests.post(f"{API_URL}/diarios/", json=data)
            if resp.ok:
                print("Salvo no banco:", resp.json())
            else:
                print("Erro ao salvar no banco:", resp.text)
        else:
            print(f"Falha no upload de {filename}")

if __name__ == "__main__":
    main()
