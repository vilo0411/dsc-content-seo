/* Regression coverage for gates and task ownership in the production UI. */
const test=require('node:test');
const assert=require('node:assert/strict');
require('../studio/production.js');
const {seoStep,videoStep,taskMatches}=globalThis.StudioProduction;
test('blocked research remains visible even when already attached to a registry article',()=>{
 const first={id:'r1',production:{kind:'seo',id:'bai'},outcome:{state:'finished'}};
 const blocked={id:'r2',result_path:'knowledge/work-requests/r2/result.md',production:{kind:'seo',id:'bai'},outcome:{state:'blocked',code:'serp_config_missing'}};
 const p={req:first,item:{id:'bai'},requests:[blocked,first],tasks:[{request_id:'r2',status:'blocked'}]};
 assert.equal(globalThis.StudioProduction.blockedRequest(p),blocked);
 p.tasks=[{request_id:'r1',status:'done'}];
 assert.equal(globalThis.StudioProduction.blockedRequest(p),null);
});
test('outline approval unlocks drafting; draft still needs review',()=>{
 assert.equal(seoStep({status:'Outline-Approved',docs:[{stage:'outline'}]}),2);
 assert.equal(seoStep({status:'Outline-Approved',docs:[{stage:'outline'},{stage:'draft'}]}),3);
 assert.equal(seoStep({status:'Finalized',docs:[{stage:'draft'},{stage:'final'}]}),4);
});
test('stale script approval blocks later video steps even if old output exists',()=>{
 assert.equal(videoStep({workflow:{output:true,scene:true,script_approved:false}}),1);
 assert.equal(videoStep({workflow:{script_approved:true,prepared:true}}),3);
 assert.equal(videoStep({workflow:{script_approved:true,scene:true}}),4);
 assert.equal(videoStep({workflow:{script_approved:true,output:true}}),5);
 assert.equal(videoStep({workflow:{script_approved:true,video_approved:true}}),6);
});
test('tasks follow their request, exact file or verified production binding',()=>{
 const subject={kind:'seo',id:'bai',requestId:'req1',paths:['knowledge/outline.md']};
 assert.equal(taskMatches({request_id:'req1'},subject,[]),true);
 assert.equal(taskMatches({context:{path:'knowledge/outline.md'}},subject,[]),true);
 assert.equal(taskMatches({request_id:'req2'},subject,[{id:'req2',production:{kind:'seo',id:'bai'}}]),true);
 assert.equal(taskMatches({request_id:'unrelated',context:{ref:'other'}},subject,[]),false);
 assert.equal(taskMatches({context:{ref:'video1'}},{kind:'video',id:'video1'},[]),true);
});
