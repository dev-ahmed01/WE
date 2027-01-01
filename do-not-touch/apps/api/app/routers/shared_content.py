"""Approved, site-wide shared module drafts and publications.

Uses the existing module_pages/module_publications tables; no second CMS,
remote integration, migration or public write access. The public endpoint
serves only the active approved snapshot, never unsaved drafts.
"""
import json
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import audit, fail
from ..models import ModulePage, ModulePublication, User, utcnow
from ..security import admin, current_user
from .modules import _module_specs

router = APIRouter()
KINDS = ('experience', 'reviews')
PAGE_SLUG = {'experience':'we-shared-experience', 'reviews':'we-shared-reviews'}

class SharedDraft(BaseModel):
    values: dict = Field(default_factory=dict)

def spec_for(kind):
    if kind not in KINDS:
        fail(404, 'Shared module not found')
    spec = _module_specs().get('shared_' + kind)
    if not spec:
        fail(503, 'Shared function definition missing from deployed manifest')
    return spec

def page_for(db, kind, lock=False):
    stmt = select(ModulePage).where(ModulePage.module_name == 'shared_' + kind,
                                  ModulePage.deleted_at.is_(None))
    if lock:
        stmt = stmt.with_for_update()
    return db.scalar(stmt)

def validate(kind, spec, values):
    field_names = {f['name'] for f in spec['admin_form']}
    if set(values) - field_names:
        fail(422, 'Unsupported shared fields')
    for key, value in values.items():
        if kind == 'reviews' and key == 'reviews':
            if not isinstance(value,list) or len(value)>12:
                fail(422,'Reviews must be a list of at most 12 entries')
            for review in value:
                if not isinstance(review,dict) or not review.get('quote') or not review.get('author'):
                    fail(422,'Each review requires quote and author')
                if set(review)-{'quote','author','role'}:
                    fail(422,'Unsupported review fields')
                if any(not isinstance(v,str) or len(v)>1000 for v in review.values()):
                    fail(422,'Invalid review text')
        elif not isinstance(value,str) or len(value)>3000:
            fail(422,'Shared value must be text (max 3000 characters): '+key)

def page_json(kind, spec, page, db):
    pub=db.get(ModulePublication,page.active_publication_id) if page and page.active_publication_id else None
    return {'kind':kind,'fields':spec['admin_form'],
            'values':(page.values if page else spec.get('defaults',{})),
            'published':bool(pub),'version':pub.version if pub else 0,
            'updated_at':page.updated_at.isoformat() if page else None}

@router.get('/api/shared-content/{kind}')
def read_shared(kind:str,db:Session=Depends(get_db),_:User=Depends(current_user)):
    spec=spec_for(kind)
    return page_json(kind,spec,page_for(db,kind),db)

@router.put('/api/shared-content/{kind}')
def save_shared(kind:str,payload:SharedDraft,db:Session=Depends(get_db),user:User=Depends(admin)):
    spec=spec_for(kind)
    validate(kind,spec,payload.values)
    page=page_for(db,kind,True)
    if not page:
        page=ModulePage(module_name='shared_'+kind, title='Shared '+kind.title(),
                        slug=PAGE_SLUG[kind], public_path=None, values={},
                        status='draft')
        db.add(page)
        db.flush()
    page.values=payload.values
    page.updated_at=utcnow()
    audit(db,user,'shared_content_save',kind,{'fields':list(payload.values)})
    db.commit()
    db.refresh(page)
    return page_json(kind,spec,page,db)

@router.post('/api/shared-content/{kind}/publish')
def publish_shared(kind:str,db:Session=Depends(get_db),user:User=Depends(admin)):
    spec=spec_for(kind)
    page=page_for(db,kind,True)
    if not page:
        fail(409,'Save shared content before publishing')
    values=page.values or {}
    validate(kind,spec,values)
    prior=db.scalar(select(ModulePublication.version).where(
        ModulePublication.page_id==page.id).order_by(ModulePublication.version.desc()).limit(1))
    pub=ModulePublication(module_name='shared_'+kind,page_id=page.id,slug=page.slug,
                          version=(prior or 0)+1,html=json.dumps(values,ensure_ascii=False))
    db.add(pub)
    db.flush()
    page.active_publication_id=pub.id
    page.status='published'
    page.updated_at=utcnow()
    audit(db,user,'shared_content_publish',kind,{'version':pub.version})
    db.commit()
    db.refresh(page)
    return page_json(kind,spec,page,db)

@router.post('/api/shared-content/{kind}/rollback/{version}')
def rollback_shared(kind:str,version:int,db:Session=Depends(get_db),user:User=Depends(admin)):
    spec=spec_for(kind)
    page=page_for(db,kind,True)
    if not page:
        fail(404,'No published shared module')
    target=db.scalar(select(ModulePublication).where(
        ModulePublication.page_id==page.id,ModulePublication.version==version))
    if not target:
        fail(404,'Shared publication not found')
    page.active_publication_id=target.id
    page.values=json.loads(target.html)
    page.status='published'
    page.updated_at=utcnow()
    audit(db,user,'shared_content_rollback',kind,{'version':version})
    db.commit()
    db.refresh(page)
    return page_json(kind,spec,page,db)

@router.get('/_we_live/archive-index')
def public_archive_index(db:Session=Depends(get_db)):
    """Pick published property and solution records automatically for archives.

    The listing is derived from active CMS publications, never manually curated
    archive module rows, draft data or preserved legacy snapshots.
    """
    result={'properties':[],'solutions':[]}
    pages=db.scalars(select(ModulePage).where(
        ModulePage.module_name.in_(['properties','solution']),
        ModulePage.deleted_at.is_(None),
        ModulePage.active_publication_id.is_not(None),
        ModulePage.status=='published')).all()
    for page in pages:
        if not page.public_path or page.legacy_page_id is not None:
            continue
        if not db.get(ModulePublication,page.active_publication_id):
            continue
        route=page.public_path
        if not route.startswith('/') or not route.endswith('/') or '..' in route:
            continue
        key='properties' if page.module_name=='properties' else 'solutions'
        result[key].append({'title':page.title[:200],'href':route})
    return JSONResponse(result,headers={'Cache-Control':'no-store, max-age=0',
                                         'X-Robots-Tag':'noindex, nofollow'})


@router.get('/_we_live/shared-modules')
def public_shared(db:Session=Depends(get_db)):
    # No login, no drafts, no metadata and no fields outside the function files.
    result={}
    for kind in KINDS:
        spec=spec_for(kind)
        page=page_for(db,kind)
        if not page or not page.active_publication_id:
            continue
        pub=db.get(ModulePublication,page.active_publication_id)
        if not pub:
            continue
        try:
            values=json.loads(pub.html)
        except (TypeError,ValueError):
            continue
        if not isinstance(values,dict):
            continue
        validate(kind,spec,values)
        if kind=='experience':
            result.update({'module_experience_'+k:v for k,v in values.items()})
        else:
            result['module_reviews']=values.get('reviews',[])
            result.update({'module_reviews_'+k:v for k,v in values.items()
                           if k != 'reviews'})
    return JSONResponse(result,headers={'Cache-Control':'no-store, max-age=0',
                                         'X-Robots-Tag':'noindex, nofollow'})
