FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-impress fonts-noto-cjk && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/ppt
COPY requirements-library.txt cloud/requirements.txt ./
RUN pip install --no-cache-dir -r requirements-library.txt -r requirements.txt
COPY scripts/ scripts/
COPY references/ references/
COPY cloud/app.py cloud/app.py
RUN useradd -m -u 10001 studio && mkdir /files && chown studio /files
USER studio
ENV PYTHONDONTWRITEBYTECODE=1
CMD ["python","-m","uvicorn","cloud.app:app","--host","0.0.0.0","--port","8080","--no-access-log"]
