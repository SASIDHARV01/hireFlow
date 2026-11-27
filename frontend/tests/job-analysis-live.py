"""Run from backend with its virtualenv against a local frontend/backend."""
import io,json,os,sys
from importlib import import_module
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4
import httpx
from docx import Document
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
from sqlalchemy import text
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'backend'))
for feature in ('auth','workspace','resume','analysis','job_description','roadmap','ai_coach'): import_module(f'app.features.{feature}.models')
from app.db.database import engine
engine.echo=False
base=os.environ['HIREFLOW_TEST_URL'];assert urlparse(base).hostname in {'localhost','127.0.0.1'};assert engine.url.host in {'localhost','127.0.0.1','::1'}
f={'full_name':'Analysis QA','email':f'hireflow-analysis-{uuid4()}@example.com','password':f'QA-{uuid4()}'}
client=httpx.Client(base_url=base,headers={'Origin':base},timeout=150)
checks=0;user_id=None

def expect(r,status,label):
 global checks
 assert r.status_code==status,f'{label}: {r.status_code}: {r.text[:300]}'
 checks+=1;print('PASS '+label,flush=True)
 return r.json() if r.content else None

try:
 for path in ['job-descriptions','analyses']: expect(client.get('/api/'+path),401,'anonymous '+path+' denied')
 expect(client.post('/api/auth/register',json=f),201,'register fixture')
 r=client.post('/api/auth/login',json=f);expect(r,200,'sign in');client.headers['Cookie']=r.headers['set-cookie'].split(';')[0]
 session=expect(client.get('/api/session'),200,'session');user_id=session['user']['id'];workspace_id=session['workspace']['id']
 expect(client.patch('/api/onboarding',json={'interested_field':'Software engineering','experience_level':'Student','career_goal':'Build software','dream_companies':[],'daily_learning_minutes':30}),200,'onboarding')
 for path in ['job-descriptions','analyses']: assert expect(client.get('/api/'+path),200,'empty '+path)==[]
 expect(client.post('/api/job-descriptions/text',json={'role_title':'QA','company_name':'QA','job_description':'short'}),422,'short text rejected')
 job_text='Python Engineer. Required skills: Python, SQL, Docker and PostgreSQL. Build reliable APIs, test software and collaborate on backend services.'
 job=expect(client.post('/api/job-descriptions/text',json={'role_title':'Python Engineer','company_name':'QA Company','job_description':job_text}),201,'text job')
 assert expect(client.get('/api/job-descriptions/'+job['id']),200,'job detail')['raw_text']==job_text
 writer=PdfWriter();page=writer.add_blank_page(width=612,height=792)
 font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
 page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
 stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 40 740 Td (Python Engineer. Required: Python, SQL and Docker.) Tj 0 -20 Td (Build reliable backend APIs and test software.) Tj ET');page[NameObject('/Contents')]=writer._add_object(stream)
 pdf=io.BytesIO();writer.write(pdf)
 pdf_job=expect(client.post('/api/job-descriptions/pdf',files={'file':('qa-role.pdf',pdf.getvalue(),'application/pdf')},data={'role_title':'PDF role','company_name':'QA Company'}),201,'PDF extraction');assert 'Python' in pdf_job['raw_text']
 image=Image.new('RGB',(1300,260),'white');ImageDraw.Draw(image).text((30,30),'Python Engineer\nRequired skills: Python, SQL and Docker.\nBuild reliable backend APIs and test software.',fill='black',font=ImageFont.load_default(size=32),spacing=12)
 png=io.BytesIO();image.save(png,format='PNG')
 image_job=expect(client.post('/api/job-descriptions/image',files={'file':('qa-role.png',png.getvalue(),'image/png')},data={'role_title':'Image role','company_name':'QA Company'}),201,'image OCR');assert 'Python' in image_job['raw_text']
 for kind,mime,ext in [('pdf','application/pdf','pdf'),('image','image/png','png')]: expect(client.post('/api/job-descriptions/'+kind,files={'file':('invalid.'+ext,b'bad',mime)}),422,'invalid '+kind+' rejected')
 expect(client.post('/api/job-descriptions/image',files={'file':('large.png',b'x'*(5*1024*1024+1),'image/png')}),400,'oversized image rejected')
 expect(client.post('/api/job-descriptions/url',json={'role_title':'Local','company_name':'','url':'http://127.0.0.1:8000'}),422,'private URL rejected')
 url_job=expect(client.post('/api/job-descriptions/url',json={'role_title':'Public HTML QA fixture','company_name':'','url':'https://example.com'}),201,'public URL extraction');assert len(url_job['raw_text'])>=50
 doc=Document();doc.add_paragraph('Analysis QA');doc.add_paragraph('EXPERIENCE');doc.add_paragraph('Developed Python and JavaScript applications. Built REST APIs for a student project.');buf=io.BytesIO();doc.save(buf)
 resume=expect(client.post('/api/resumes',files={'file':('analysis-qa.docx',buf.getvalue(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}),201,'upload resume')
 analysis=expect(client.post('/api/analyses',json={'resume_id':resume['id'],'job_description_id':job['id']}),201,'run complete analysis');assert analysis['status']=='completed'
 for key in ['match_score','skill_match_score','semantic_similarity_score']: assert isinstance(analysis[key],(float,int)) and 0<=analysis[key]<=100
 assert analysis['matched_skills'] and analysis['missing_skills'] and analysis['top_skill_gaps'] and analysis['learning_plan']
 assert expect(client.get('/api/analyses/'+analysis['id']),200,'persisted result')['match_score']==analysis['match_score']
 assert len(expect(client.get('/api/analyses'),200,'history'))==1
 assert len(expect(client.get('/api/job-descriptions'),200,'four source histories'))==4
 dashboard=expect(client.get('/api/dashboard'),200,'dashboard updates');assert dashboard['analysis_count']==1
 for field in ['resume_id','job_description_id']:
  payload={'resume_id':resume['id'],'job_description_id':job['id']};payload[field]=str(uuid4());expect(client.post('/api/analyses',json=payload),404,'unknown '+field+' rejected')
 expect(client.get('/api/analyses/'+str(uuid4())),404,'unknown result denied')
 expect(client.post('/api/analyses',headers={'Origin':'https://untrusted.example'},json={'resume_id':resume['id'],'job_description_id':job['id']}),403,'analysis origin rejected')
 expect(client.post('/api/job-descriptions/text',headers={'Origin':'https://untrusted.example'},json={'role_title':'','company_name':'','job_description':job_text}),403,'job origin rejected')
 if os.environ.get('HIREFLOW_QA_FILE'):
  f.update(user_id=user_id,workspace_id=workspace_id,resume_id=resume['id'],job_id=job['id'],analysis_id=analysis['id']);path=Path(os.environ['HIREFLOW_QA_FILE']);path.write_text(json.dumps(f));path.chmod(0o600)
 print(f'{checks} real API checks passed.',flush=True)
finally:
 if user_id and not os.environ.get('HIREFLOW_QA_FILE'):
  auth=httpx.post('http://127.0.0.1:8000/api/v1/auth/login',json={'email':f['email'],'password':f['password']});auth.raise_for_status()
  with httpx.Client(base_url='http://127.0.0.1:8000',headers={'Authorization':'Bearer '+auth.json()['access_token']},timeout=90) as backend:
   for path in ['/api/v1/resumes','/api/v1/job-descriptions']:
    for item in backend.get(path).json(): backend.delete(path+'/'+item['id']).raise_for_status()
  with engine.begin() as conn:
   conn.execute(text('DELETE FROM workspaces WHERE user_id=:id'),{'id':user_id});conn.execute(text('DELETE FROM users WHERE id=:id AND email=:email'),{'id':user_id,'email':f['email']})
 client.close()
