FROM python:3.12-slim AS approved-site
WORKDIR /site
COPY do-not-touch ./do-not-touch
COPY do-not-touch/tools ./tools
COPY public ./public
COPY function ./function
RUN pip install --no-cache-dir -r do-not-touch/requirements-build.txt
ENV EMLEN_OUT=/out
RUN python3 tools/build.py
# tools/ is only needed at build time for the approved site stage above

FROM python:3.12-slim
WORKDIR /app
COPY do-not-touch/apps/api/requirements*.txt ./
RUN pip install --no-cache-dir -r requirements.lock.txt
COPY do-not-touch/apps/api/app ./app
COPY do-not-touch/apps/api/alembic ./alembic
COPY do-not-touch/apps/api/alembic.ini .
COPY do-not-touch/apps/api/cms_pg_views.py ./cms_pg_views.py
COPY function ./function
COPY do-not-touch/tools/export_manifest.py ./export_manifest.py
RUN python3 export_manifest.py
COPY --from=approved-site /out/ /app/site-approved/
ENV WE_MANIFEST_PATH=/app/function/modules.manifest.json \
    WE_APPROVED_ROOT=/app/site-approved \
    WE_LIVE_ROOT=/data/we-live \
    PYTHONUNBUFFERED=1
RUN useradd -m -u 10001 appuser && mkdir -p /data/we-live && chown -R appuser:appuser /data/we-live
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
