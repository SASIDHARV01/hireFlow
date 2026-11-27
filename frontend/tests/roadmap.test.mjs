import test from 'node:test';
import assert from 'node:assert/strict';
import { roadmapSchema, statusUpdateSchema, roadmapGenerateSchema, orderedItems, statusLabel } from '../src/features/roadmap/schemas.ts';
const id='00000000-0000-4000-8000-000000000001';
const item={id,skill:'SQL',title:'Learn SQL',description:null,priority:'high',estimated_days:3,position:1,status:'not_started',started_at:null,completed_at:null};
const roadmap={id,workspace_id:id,analysis_id:id,title:'QA',status:'active',progress_percentage:0,items:[],completed_at:null,created_at:'2026-10-06',updated_at:'2026-10-06'};
test('accepts zero/partial/complete progress and nullable lifecycle dates',()=>{
 for (const value of [0,33.33,100]) assert.equal(roadmapSchema.parse({...roadmap,progress_percentage:value,items:[item]}).progress_percentage,value);
 assert.equal(roadmapSchema.safeParse({...roadmap,progress_percentage:101}).success,false);
 assert.equal(roadmapSchema.safeParse({...roadmap,items:[{...item,position:'one'}]}).success,false);
});
test('status mutations allow only supported transitions',()=>{
 for(const status of ['not_started','in_progress','completed']) assert.equal(statusUpdateSchema.parse({status}).status,status);
 for(const status of ['active','done','',null]) assert.equal(statusUpdateSchema.safeParse({status}).success,false);
});
test('generation requires a real analysis identifier',()=>{
 assert.equal(roadmapGenerateSchema.safeParse({analysis_id:''}).success,false);
 assert.equal(roadmapGenerateSchema.safeParse({analysis_id:id}).success,true);
});
test('timeline ordering does not mutate server state',()=>{
 const list=[{...item,position:3},{...item,position:1}];assert.deepEqual(orderedItems(list).map(x=>x.position),[1,3]);assert.equal(list[0].position,3);
 assert.equal(statusLabel('not_started'),'Not started');assert.equal(statusLabel('custom'),'custom');
});
