"""Local-only real API check, run using backend virtualenv from backend.
Retains synthetic QA fixture only when HIREFLOW_QA_FILE is provided.
"""
import io
import json
import os
import sys
from importlib import import_module
from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4
import httpx
from docx import Document
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
for name in ("auth", "workspace", "resume", "analysis", "job_description", "roadmap", "ai_coach"):
    import_module(f"app.features.{name}.models")
from app.db.database import engine, SessionLocal
from app.features.job_description.models import JobDescription

base=os.environ['HIREFLOW_TEST_URL']
assert urlparse(base).hostname in {'127.0.0.1','localhost'}
assert engine.url.host in {'127.0.0.1','localhost','::1'}
engine.echo=False
client=httpx.Client(base_url=base,headers={'Origin':base},timeout=100)
fixture={'full_name':'Resume QA','email':f'hireflow-resume-{uuid4()}@example.com','password':f'QA-{uuid4()}'}
user_id=None
workspace_id=None
checks=0

def expect(response,status,label):
    global checks
    assert response.status_code==status,(label,response.status_code,response.text[:500])
    checks+=1
    print('PASS',label,flush=True)
    return response.json() if response.content else None

def login(data):
    response=client.post('/api/auth/login',json=data)
    expect(response,200,'sign in QA account')
    client.headers['Cookie']=response.headers['set-cookie'].split(';')[0]

try:
    expect(client.get('/api/resumes'),401,'anonymous history denied')
    expect(client.post('/api/auth/register',json=fixture),201,'create QA account')
    login(fixture)
    session=expect(client.get('/api/session'),200,'current QA workspace')
    user_id=session['user']['id'];workspace_id=session['workspace']['id']
    expect(client.patch('/api/onboarding',json={'interested_field':'Software engineering','experience_level':'Student','career_goal':'Build useful software','dream_companies':[],'daily_learning_minutes':30}),200,'complete QA onboarding')
    assert expect(client.get('/api/resumes'),200,'empty resume history')==[]
    expect(client.post('/api/resumes',files={'file':('qa.txt',b'bad','text/plain')}),400,'unsupported file rejected')
    expect(client.post('/api/resumes',files={'file':('qa.pdf',b'x'*(5*1024*1024+1),'application/pdf')}),400,'oversized file rejected')
    expect(client.post('/api/resumes',files={'file':('qa.pdf',b'not a PDF','application/pdf')}),422,'unreadable PDF rejected')
    folder=Path('storage/resumes')/workspace_id
    assert not list(folder.glob('*')), 'Unreadable upload should not leave a file'
    document=Document()
    for line in ['Resume QA','EXPERIENCE','- worked on Python reporting tools for a student project.','PROJECTS','- helped build a task tracker using JavaScript.','SKILLS','Python, JavaScript','EDUCATION','BTech Computer Science']:
        document.add_paragraph(line)
    data=io.BytesIO();document.save(data)
    first=expect(client.post('/api/resumes',files={'file':('qa-resume.docx',data.getvalue(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}),201,'DOCX upload and text extraction')
    detail=expect(client.get('/api/resumes/'+first['id']),200,'resume detail')
    assert 'Python' in detail['extracted_text']
    expect(client.patch('/api/resumes/'+first['id']+'/active'),200,'set active resume')
    with SessionLocal() as db:
        job=JobDescription(workspace_id=workspace_id,source_type='text',role_title='Python Engineer',company_name='QA Company',raw_text='Seeking Python, SQL and Docker experience to build reliable software services.',normalized_text='Seeking Python, SQL and Docker experience to build reliable software services.')
        db.add(job);db.commit();job_id=str(job.id)
    jobs=expect(client.get('/api/resumes/job-descriptions'),200,'saved job picker')
    assert any(job['id']==job_id for job in jobs)
    report=expect(client.post('/api/resumes/'+first['id']+'/improve',json={'job_description_id':job_id}),200,'real improvement suggestions')
    assert report['total_bullets']>0 and report['keyword_suggestions']
    generated=expect(client.post('/api/resumes/'+first['id']+'/generate-improved-version',json={'job_description_id':job_id}),201,'persist generated text version')
    assert generated['content_type']=='text/plain' and generated['version']==2 and not generated['is_active']
    comparison=expect(client.get('/api/resumes/'+first['id']+'/compare/'+generated['id']),200,'original vs generated comparison')
    assert comparison['total_changes']>0
    identical=expect(client.post('/api/resumes',files={'file':('qa-same.docx',data.getvalue(),'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}),201,'second uploaded version')
    same=expect(client.get('/api/resumes/'+first['id']+'/compare/'+identical['id']),200,'identical-content comparison')
    assert same['total_changes']==0
    expect(client.get('/api/resumes/'+first['id']+'/compare/'+first['id']),400,'same version comparison rejected')
    expect(client.patch('/api/resumes/'+generated['id']+'/active'),200,'activate generated version')
    expect(client.delete('/api/resumes/'+generated['id']),204,'delete generated version without file')
    remaining=expect(client.get('/api/resumes'),200,'remaining active version after deletion')
    assert next(r for r in remaining if r['is_active'])['id']==identical['id']
    expect(client.delete('/api/resumes/'+identical['id']),204,'delete uploaded version')
    expect(client.get('/api/resumes/'+identical['id']),404,'deleted resume no longer accessible')
    expect(client.get('/api/resumes/'+str(uuid4())),404,'unknown resume denied')
    expect(client.patch('/api/resumes/'+first['id']+'/active',headers={'Origin':'https://untrusted.example'}),403,'cross-origin mutation rejected')
    if os.environ.get('HIREFLOW_QA_FILE'):
        generated=expect(client.post('/api/resumes/'+first['id']+'/generate-improved-version',json={'job_description_id':job_id}),201,'browser comparison fixture')
        fixture.update(user_id=user_id,workspace_id=workspace_id,original_id=first['id'],generated_id=generated['id'],job_id=job_id)
        target=Path(os.environ['HIREFLOW_QA_FILE']);target.write_text(json.dumps(fixture));target.chmod(0o600)
        Path('/tmp/hireflow-resume-ui.docx').write_bytes(data.getvalue())
    print(f'{checks} real API checks passed.',flush=True)
finally:
    if user_id and not os.environ.get('HIREFLOW_QA_FILE'):
        for resume in client.get('/api/resumes').json():
            expect(client.delete('/api/resumes/'+resume['id']),204,'cleanup QA resume')
        with engine.begin() as conn:
            conn.execute(text('DELETE FROM workspaces WHERE user_id=:id'),{'id':user_id})
            conn.execute(text('DELETE FROM users WHERE id=:id AND email=:email'),{'id':user_id,'email':fixture['email']})
    client.close()
