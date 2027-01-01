"""Regression: site-wide shared content is draft-first and versioned."""
import os
import tempfile
from pathlib import Path

os.environ.setdefault('DATABASE_URL', 'sqlite:///' + str(Path(tempfile.gettempdir()) / 'we_shared_content_test.sqlite'))
os.environ.setdefault('JWT_SECRET', 'test_only_long_random_jwt_secret_for_shared_tests')
os.environ.setdefault('ADMIN_EMAIL', 'owner@example.test')
os.environ.setdefault('ADMIN_PASSWORD', 'local_test_only_password_12345')
os.environ.setdefault('APP_ENVIRONMENT', 'development')

from fastapi.testclient import TestClient
from app.db import Base, engine
from app import main
from app.routers import modules as module_router

class FakeStore:
    def ensure_bucket(self): pass
    def put(self,*args,**kw): pass
    def get(self,*args,**kw): return b''

FUNCTION_MANIFEST={
  'source':'we/function',
  'modules':[
    {'name':'shared_experience','label':'Shared Experience','singleton':True,'table':'shared_experience',
     'admin_form':[{'name':'stat_seats_value','label':'Seats','type':'text'}],
     'columns':[],'sections':[], 'defaults':{'stat_seats_value':'500+'}},
    {'name':'shared_reviews','label':'Shared Reviews','singleton':True,'table':'shared_reviews',
     'admin_form':[{'name':'reviews','label':'Reviews','type':'repeater'},
                   {'name':'spotlight_author','label':'Reviewer','type':'text'}],
     'columns':[],'sections':[],'defaults':{'reviews':[],'spotlight_author':'Original'}}
  ]
}

def test_shared_draft_publish_and_rollback(monkeypatch):
    monkeypatch.setattr(main,'ObjectStore',FakeStore)
    monkeypatch.setattr(module_router,'_fetch_we_manifest',lambda:FUNCTION_MANIFEST)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(main.app) as client:
        login=client.post('/api/auth/login',json={
            'email':'owner@example.test','password':'local_test_only_password_12345'})
        assert login.status_code==200,login.text
        headers={'Authorization':'Bearer '+login.json()['access_token']}
        assert client.get('/_we_live/shared-modules').json()=={}
        assert client.get('/api/shared-content/experience',headers=headers).json()['values']['stat_seats_value']=='500+'
        assert client.put('/api/shared-content/experience',json={'values':{'stat_seats_value':'600+'}}).status_code==401
        draft=client.put('/api/shared-content/experience',headers=headers,json={'values':{'stat_seats_value':'600+'}})
        assert draft.status_code==200,draft.text
        assert client.get('/_we_live/shared-modules').json()=={}
        p1=client.post('/api/shared-content/experience/publish',headers=headers)
        assert p1.status_code==200,p1.text
        assert p1.json()['version']==1
        assert client.get('/_we_live/shared-modules').json()['module_experience_stat_seats_value']=='600+'
        client.put('/api/shared-content/experience',headers=headers,json={'values':{'stat_seats_value':'700+'}})
        # Last published value does not change when draft is edited.
        assert client.get('/_we_live/shared-modules').json()['module_experience_stat_seats_value']=='600+'
        p2=client.post('/api/shared-content/experience/publish',headers=headers)
        assert p2.json()['version']==2
        back=client.post('/api/shared-content/experience/rollback/1',headers=headers)
        assert back.status_code==200
        assert client.get('/_we_live/shared-modules').json()['module_experience_stat_seats_value']=='600+'
        reviews=[{'quote':'Helpful team','author':'A customer','role':'Tenant'}]
        draft=client.put('/api/shared-content/reviews',headers=headers,json={'values':{
            'reviews':reviews,'spotlight_author':'A customer'}})
        assert draft.status_code==200,draft.text
        assert client.get('/_we_live/shared-modules').json().get('module_reviews') is None
        assert client.post('/api/shared-content/reviews/publish',headers=headers).status_code==200
        feed=client.get('/_we_live/shared-modules').json()
        assert feed['module_reviews']==reviews
        assert feed['module_reviews_spotlight_author']=='A customer'
        assert client.put('/api/shared-content/reviews',headers=headers,json={'values':{
            'reviews':[{'quote':'No author'}]}}).status_code==422
