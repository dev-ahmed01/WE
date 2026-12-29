FROM python:3.12-slim AS approved-site
WORKDIR /site
COPY do-not-touch ./do-not-touch
COPY tools ./tools
COPY public ./public
COPY function ./function
RUN pip install --no-cache-dir -r do-not-touch/requirements-build.txt
ENV EMLEN_OUT=/out
RUN python3 tools/build.py

FROM python:3.12-slim
WORKDIR /app
COPY apps/api/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements.lock.txt
COPY apps/api/app ./app
COPY apps/api/alembic ./alembic
COPY apps/api/alembic.ini .
COPY apps/api/cms_pg_views.py ./cms_pg_views.py
COPY function ./function
RUN python3 function/_system/export_manifest.py
COPY --from=approved-site /out/ /app/site-approved/
ENV WE_MANIFEST_PATH=/app/function/modules.manifest.json \
    WE_APPROVED_ROOT=/app/site-approved \
    WE_LIVE_ROOT=/data/we-live \
    PYTHONUNBUFFERED=1
RUN useradd -m -u 10001 appuser && mkdir -p /data/we-live && chown -R appuser:appuser /data/we-live
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
