"""Local API lifecycle tests; use the backend virtualenv from backend/."""
import io,json,os,sys
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4
import httpx
from docx import Document
from sqlalchemy import text
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'backend'))
for name in ('auth','workspace','resume','analysis','job_description','roadmap','ai_coach'): import_module(f'app.features.{name}.models')
from app.db.database import engine,SessionLocal
from app.features.analysis.models import Analysis
engine.echo=False
base=os.environ['HIREFLOW_TEST_URL'];assert urlparse(base).hostname in {'127.0.0.1','localhost'};assert engine.url.host in {'localhost','127.0.0.1','::1'}
f={'full_name':'Roadmap QA','email':f'hireflow-roadmap-{uuid4()}@example.com','password':f'QA-{uuid4()}'}
c=httpx.Client(base_url=base,headers={'Origin':base},timeout=150)
checks=0;user_id=None;other_id=None

def expect(r,status,label):
 global checks
 assert r.status_code==status,f'{label}: {r.status_code} {r.text[:300]}'
 checks+=1;print('PASS '+label,flush=True)
 return r.json() if r.content else None

def login(client,fixture):
 r=client.post('/api/auth/login',json=fixture);expect(r,200,'sign in');client.headers['Cookie']=r.headers['set-cookie'].split(';')[0]

try:
 expect(c.get('/api/roadmaps'),401,'anonymous denied')
 expect(c.post('/api/auth/register',json=f),201,'register QA');login(c,f)
 session=expect(c.get('/api/session'),200,'QA session');user_id=session['user']['id'];workspace_id=session['workspace']['id']
 expect(c.patch('/api/onboarding',json={'interested_field':'Software engineering','experience_level':'Student','career_goal':'Build reliable software','dream_companies':[],'daily_learning_minutes':30}),200,'onboarding')
 assert expect(c.get('/api/roadmaps'),200,'empty list')==[]
 doc=Document();doc.add_paragraph('Roadmap QA');doc.add_paragraph('Developed Python and JavaScript applications and built REST APIs.');buf=io.BytesIO();doc.save(buf)
 resume=expect(c.post('/api/resumes',files={'file':('roadmap-qa.docx',buf.getvalue(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}),201,'resume fixture')
 job=expect(c.post('/api/job-descriptions/text',json={'role_title':'Backend Engineer','company_name':'QA Company','job_description':'Required: Python, SQL, PostgreSQL and Docker. Build reliable backend applications and test REST APIs.'}),201,'job fixture')
 analysis=expect(c.post('/api/analyses',json={'resume_id':resume['id'],'job_description_id':job['id']}),201,'real analysis fixture');assert analysis['learning_plan']
 endpoint='/api/roadmaps/from-analysis/'+analysis['id']
 with ThreadPoolExecutor(max_workers=2) as pool:
  responses=list(pool.map(lambda _: c.post(endpoint),range(2)))
 assert sorted(r.status_code for r in responses)==[201,409],[(r.status_code,r.text[:100]) for r in responses]
 roadmap=expect(next(r for r in responses if r.status_code==201),201,'first generation')
 expect(next(r for r in responses if r.status_code==409),409,'concurrent duplicate rejected')
 assert roadmap['completed_at'] is None and roadmap['progress_percentage']==0
 assert len(expect(c.get('/api/roadmaps'),200,'single persisted roadmap'))==1
 roadmap_id=roadmap['id'];items=roadmap['items'];assert items
 path='/api/roadmaps/'+roadmap_id
 def update(item,status): return c.patch(path+'/items/'+item['id'],json={'status':status})
 first=expect(update(items[0],'in_progress'),200,'start first step');assert first['started_at'] and first['completed_at'] is None
 detail=expect(c.get(path),200,'in-progress persisted');assert detail['status']=='in_progress' and detail['progress_percentage']==0
 expect(update(items[0],'completed'),200,'complete first step')
 partial=expect(c.get(path),200,'partial progress persisted');assert partial['progress_percentage']==round(100/len(items),2)
 for item in items[1:]: expect(update(item,'completed'),200,'complete next step')
 complete=expect(c.get(path),200,'completion survives reload');assert complete['status']=='completed' and complete['progress_percentage']==100 and complete['completed_at']
 expect(update(items[0],'in_progress'),200,'reopen completed step')
 reopened=expect(c.get(path),200,'reopened progress');assert reopened['status']=='in_progress' and reopened['completed_at'] is None and reopened['progress_percentage']<100
 for item in items: expect(update(item,'not_started'),200,'reset step')
 reset=expect(c.get(path),200,'reset persisted');assert reset['status']=='active' and reset['progress_percentage']==0 and reset['completed_at'] is None
 expect(update(items[0],'invalid'),422,'invalid status rejected')
 expect(c.patch(path+'/items/'+str(uuid4()),json={'status':'completed'}),404,'unknown item denied')
 expect(c.get('/api/roadmaps/'+str(uuid4())),404,'unknown roadmap denied')
 expect(c.post('/api/roadmaps/from-analysis/'+str(uuid4())),404,'unknown analysis denied')
 expect(c.patch(path+'/items/'+items[0]['id'],json={'status':'completed'},headers={'Origin':'https://untrusted.example'}),403,'status origin denied')
 expect(c.post(endpoint,headers={'Origin':'https://untrusted.example'}),403,'generation origin denied')
 with SessionLocal() as db:
  empty=Analysis(workspace_id=workspace_id,resume_id=resume['id'],job_description_id=job['id'],status='completed',learning_plan=[]);db.add(empty);db.commit();empty_id=str(empty.id)
 expect(c.post('/api/roadmaps/from-analysis/'+empty_id),422,'empty learning plan denied')
 other={'full_name':'Isolation QA','email':f'hireflow-roadmap-other-{uuid4()}@example.com','password':f'QA-{uuid4()}'}
 with httpx.Client(base_url=base,headers={'Origin':base},timeout=90) as second:
  expect(second.post('/api/auth/register',json=other),201,'second QA account');login(second,other);other_id=second.get('/api/session').json()['user']['id']
  assert expect(second.get('/api/roadmaps'),200,'other workspace empty')==[]
  expect(second.get(path),404,'cross-account detail denied')
  expect(second.post(endpoint),404,'cross-account generation denied')
  expect(second.patch(path+'/items/'+items[0]['id'],json={'status':'completed'}),404,'cross-account update denied')
 dashboard=expect(c.get('/api/dashboard'),200,'dashboard reflects roadmap');assert dashboard['roadmap_count']==1
 if os.environ.get('HIREFLOW_QA_FILE'):
  f.update(user_id=user_id,workspace_id=workspace_id,analysis_id=analysis['id'],roadmap_id=roadmap_id)
  target=Path(os.environ['HIREFLOW_QA_FILE']);target.write_text(json.dumps(f));target.chmod(0o600)
 print(f'{checks} real API checks passed.',flush=True)
finally:
 if other_id:
  with engine.begin() as conn:
   conn.execute(text('DELETE FROM workspaces WHERE user_id=:id'),{'id':other_id});conn.execute(text('DELETE FROM users WHERE id=:id'),{'id':other_id})
 if user_id and not os.environ.get('HIREFLOW_QA_FILE'):
  auth=httpx.post('http://127.0.0.1:8000/api/v1/auth/login',json={'email':f['email'],'password':f['password']});auth.raise_for_status()
  with httpx.Client(base_url='http://127.0.0.1:8000',headers={'Authorization':'Bearer '+auth.json()['access_token']},timeout=90) as backend:
   for path in ['/api/v1/resumes','/api/v1/job-descriptions']:
    for item in backend.get(path).json(): backend.delete(path+'/'+item['id']).raise_for_status()
  with engine.begin() as conn:
   conn.execute(text('DELETE FROM workspaces WHERE user_id=:id'),{'id':user_id});conn.execute(text('DELETE FROM users WHERE id=:id AND email=:email'),{'id':user_id,'email':f['email']})
 c.close()
