# Conthabil DOM Bot

Automação para baixar os Diários Oficiais do Município de Natal/RN, fazer upload para o serviço 0x0.st e armazenar os dados em uma API com banco PostgreSQL.

## Funcionalidades

- Baixa todos os PDFs do Diário Oficial do mês anterior do site da Prefeitura de Natal/RN.
- Faz upload automático dos arquivos para https://0x0.st.
- Salva as URLs públicas, competência e data de publicação em um banco PostgreSQL via API FastAPI.
- Disponibiliza endpoints públicos para consulta e filtro dos arquivos.

## Pré-requisitos

- [Docker](https://www.docker.com/) e [Docker Compose](https://docs.docker.com/compose/)
- (Opcional) Python 3.11+ e Chrome/Chromedriver para execução local

## Instalação

1. Clone o repositório:
    ```sh
    git clone https://github.com/seu-usuario/conthabil-dom-bot.git
    cd conthabil-dom-bot
    ```

2. Copie o arquivo de variáveis de ambiente:
    ```sh
    cp .env.example .env
    ```
   Edite o [.env](http://_vscodecontentref_/1) conforme necessário.

## Uso com Docker

1. Suba a API e o banco:
    ```sh
    docker-compose up --build
    ```

2. Execute o scraper (em outro terminal):
    ```sh
    docker-compose exec api python scripts/run_scraper.py
    ```
   Ou, localmente:
    ```sh
    python scripts/run_scraper.py
    ```

## Uso local (sem Docker)

1. Crie e ative um ambiente virtual:
    ```sh
    python -m venv .venv
    source .venv/bin/activate  # Linux/macOS
    .venv\Scripts\activate     # Windows
    ```

2. Instale as dependências:
    ```sh
    pip install -r requirements.txt
    ```

3. Suba o banco PostgreSQL (pode usar Docker):
    ```sh
    docker-compose up db
    ```

4. Execute a API:
    ```sh
    uvicorn app.api:app --reload
    ```

5. Execute o scraper:
    ```sh
    python scripts/run_scraper.py
    ```

## Variáveis de ambiente

- `DATABASE_URL`: URL de conexão do PostgreSQL
- [API_URL](http://_vscodecontentref_/2): URL da API (ex: http://localhost:8000)
- `RUN_SCRAPER`: Defina como `true` para rodar o scraper ao executar o script principal

Veja [.env.example](http://_vscodecontentref_/3) para mais detalhes.

## Endpoints da API

- `POST /diarios/` — Adiciona um novo registro
- `GET /diarios/` — Lista todos os arquivos
- `GET /diarios/?competencia=AAAA-MM` — Filtra por competência (mês/ano)

Acesse a documentação interativa em:  
[http://localhost:8000/docs](http://localhost:8000/docs)

## Observações

- O serviço 0x0.st pode bloquear uploads de algumas redes brasileiras. Se receber erro 451, rode o scraper em uma VPN ou servidor cloud.
- Os arquivos no 0x0.st são temporários (veja as regras no site).

## Deploy

Você pode fazer deploy da API facilmente em plataformas como Railway, Render, Fly.io, etc.  
Veja instruções no próprio serviço ou peça um passo a passo detalhado.

---
