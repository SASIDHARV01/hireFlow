import { test } from 'node:test';
import assert from 'node:assert/strict';
import { uploadError, MAX_RESUME_SIZE, generationSchema, comparisonSchema, resumeDetailSchema } from '../src/features/resume/schemas.ts';
const id='a1b2c3d4-1234-4234-8234-123456789012';
test('upload accepts supported types and exact size limit', () => {
  assert.equal(uploadError({name:'resume.PDF',size:MAX_RESUME_SIZE,type:'application/pdf'}),null);
  assert.equal(uploadError({name:'resume.docx',size:1,type:''}),null);
});
test('upload rejects empty, oversized and unsupported documents', () => {
  for(const file of [{name:'resume.txt',size:1,type:'text/plain'},{name:'resume.pdf',size:0,type:'application/pdf'},{name:'resume.pdf',size:MAX_RESUME_SIZE+1,type:'application/pdf'},{name:'resume.pdf',size:1,type:'text/html'}]) assert.ok(uploadError(file));
});
test('generation requires a saved job identifier', () => {
  assert.equal(generationSchema.safeParse({job_description_id:''}).success,false);
  assert.deepEqual(generationSchema.parse({job_description_id:id}),{job_description_id:id});
});
test('resume detail accepts generated text and nullable extracted content', () => {
  const base={id,workspace_id:id,is_active:false,original_filename:'qa.pdf',content_type:'text/plain',file_size_bytes:12,version:2,created_at:'2026-10-06T00:00:00Z',updated_at:'2026-10-06T00:00:00Z'};
  assert.equal(resumeDetailSchema.parse({...base,extracted_text:null}).extracted_text,null);
  assert.equal(resumeDetailSchema.parse({...base,extracted_text:'EXPERIENCE'}).extracted_text,'EXPERIENCE');
});
test('comparison preserves zero changes and empty sides of additions/deletions', () => {
  assert.equal(comparisonSchema.parse({original_resume_id:id,improved_resume_id:id,total_changes:0,changes:[]}).total_changes,0);
  const result=comparisonSchema.parse({original_resume_id:id,improved_resume_id:id,total_changes:1,changes:[{type:'added',original:'',improved:'New bullet'}]});
  assert.equal(result.changes[0].original,'');
});
