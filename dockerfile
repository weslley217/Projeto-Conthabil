FROM python:3.11-slim

# Instala dependências do sistema (incluindo Chromium e Chromedriver)
RUN apt-get update && apt-get install -y \
    chromium-driver \
    chromium \
    wget \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Define variáveis de ambiente para o Chromium
ENV CHROME_BIN=/usr/bin/chromium
ENV CHROMEDRIVER_BIN=/usr/bin/chromedriver

WORKDIR /code

# Copia os arquivos do projeto
COPY . /code

# Instala as dependências Python
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Expõe a porta da API
EXPOSE 8000

# Comando para rodar a API
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
