import test from 'node:test';
import assert from 'node:assert/strict';
import { jobTextSchema, jobUrlSchema, jobFileError, jobDetailSchema } from '../src/features/job-description/schemas.ts';
import { analysisSchema, analysisCreateSchema, scoreLabel } from '../src/features/analysis/schemas.ts';
const metadata = { role_title: '', company_name: '' };
test('job text enforces trimmed text and metadata bounds', () => {
 assert.equal(jobTextSchema.safeParse({...metadata, job_description:' '.repeat(60)}).success,false);
 assert.equal(jobTextSchema.safeParse({...metadata, job_description:'a'.repeat(50)}).success,true);
 assert.equal(jobTextSchema.safeParse({...metadata, job_description:'a'.repeat(30001)}).success,false);
 assert.equal(jobTextSchema.safeParse({...metadata, role_title:'x'.repeat(151),job_description:'a'.repeat(50)}).success,false);
});
test('URL input allows only HTTP(S)', () => {
 for (const url of ['javascript:alert(1)','file:///tmp/job','ftp://example.com/job']) assert.equal(jobUrlSchema.safeParse({...metadata,url}).success,false);
 assert.equal(jobUrlSchema.safeParse({...metadata,url:'https://example.com/job'}).success,true);
});
test('upload validation enforces source type, empty files and size boundaries', () => {
 assert.equal(jobFileError({name:'ROLE.PNG',size:5*1024*1024,type:'image/png'},'image'),null);
 assert.ok(jobFileError({name:'role.png',size:5*1024*1024+1,type:'image/png'},'image'));
 assert.ok(jobFileError({name:'role.pdf',size:0,type:'application/pdf'},'pdf'));
 assert.ok(jobFileError({name:'role.png',size:100,type:'image/png'},'pdf'));
 assert.ok(jobFileError({name:'role.jpg',size:100,type:'image/png'},'image'));
});
const id='00000000-0000-4000-8000-000000000001';
test('analysis explicitly requires both selected source identifiers', () => {
 assert.equal(analysisCreateSchema.safeParse({resume_id:'',job_description_id:id}).success,false);
 assert.equal(analysisCreateSchema.safeParse({resume_id:id,job_description_id:id}).success,true);
});
test('analysis keeps absent results distinct from zero scores and empty lists', () => {
 const result={id,workspace_id:id,resume_id:id,job_description_id:id,status:'pending',match_score:null,skill_match_score:0,semantic_similarity_score:null,resume_skills:null,job_description_skills:null,matched_skills:[],missing_skills:null,strengths:null,weaknesses:null,skill_gaps:null,top_skill_gaps:[],learning_plan:null,created_at:'2026-10-06T00:00:00Z',updated_at:'2026-10-06T00:00:00Z'};
 assert.deepEqual(analysisSchema.parse(result),result);
 assert.equal(scoreLabel(null),'Unavailable');assert.equal(scoreLabel(0),'0%');
 assert.equal(analysisSchema.safeParse({...result,match_score:101}).success,false);
 assert.equal(analysisSchema.safeParse({...result,top_skill_gaps:[{skill:'SQL'}]}).success,false);
});
test('saved jobs support all sources with nullable extracted fields', () => {
 assert.equal(jobDetailSchema.safeParse({id,workspace_id:id,role_title:null,company_name:null,source_type:'image',source_url:null,original_filename:'job.png',content_type:'image/png',raw_text:'Python role',normalized_text:null,created_at:'2026-10-06',updated_at:'2026-10-06'}).success,true);
});
