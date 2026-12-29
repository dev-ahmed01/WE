FROM python:3.12-slim
WORKDIR /app
COPY apps/api/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements.lock.txt
COPY apps/api/app ./app
COPY apps/api/alembic ./alembic
COPY apps/api/alembic.ini .
COPY function ./function
RUN python3 function/_system/export_manifest.py
COPY apps/api/cms_pg_views.py ./cms_pg_views.py
ENV WE_MANIFEST_PATH=/app/function/modules.manifest.json
RUN useradd -m -u 10001 appuser
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
