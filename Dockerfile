FROM python:3.13-slim

WORKDIR /app

# copy requirements first so docker can cache the install step
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY rackforge/ rackforge/
COPY templates/ templates/

# don't run as root. /data is where the sqlite file goes
RUN useradd --create-home app && mkdir /data && chown app /data
USER app
ENV RACKFORGE_DB=/data/rackforge.db

EXPOSE 8000

# slim doesn't come with curl so just use python
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "rackforge.api:app", "--host", "0.0.0.0", "--port", "8000"]
