"""Workspace by Emlen unified API. Live snapshots are served only after approved-template publication.

Stage 4 modularization: this module now only creates the FastAPI app,
configures the lifespan/startup check and CORS, and mounts the domain
routers in app/routers/*.py. Every route's path, method, status code and
handler body is unchanged from the former monolithic version of this
file -- see docs/architecture/MAIN_ROUTER_SPLIT.md for exactly how the
split was done and verified (byte-for-byte extraction, route-table diff,
full test suite).
"""
from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .db import SessionLocal
from .security import seed_admin
from .storage import ObjectStore
from .cms_bootstrap import recover_activation

from .routers import health, auth, users, leads, modules, shared_content


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    if s.app_environment == 'production' and (
        len(s.jwt_secret) < 32
        or not s.database_url.startswith('postgresql+psycopg://')
        or any('CHANGE_ME' in value for value in (
            s.jwt_secret, s.database_url, s.admin_password, s.s3_secret_key,
        ))
    ):
        raise RuntimeError('Production requires configured secrets and PostgreSQL')
    with SessionLocal() as db:
        seed_admin(db)
    ObjectStore().ensure_bucket()
    if os.environ.get('WE_LIVE_ROOT'):
        with SessionLocal() as db:
            recover_activation(db)
    yield

app = FastAPI(title='Workspace by Emlen Page Manager API', version='10.0', lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[get_settings().cors_origin], allow_methods=['GET','POST','PUT','PATCH','DELETE'], allow_headers=['Authorization','Content-Type'])

for _router_module in (health, auth, users, leads, modules, shared_content):
    app.include_router(_router_module.router)
