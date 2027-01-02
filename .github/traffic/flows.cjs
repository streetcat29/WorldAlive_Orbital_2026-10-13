/* Run from the site root with Node 18+. No network, browser, or installed packages. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const load = path => fs.readFileSync(path,'utf8');
const read = path => JSON.parse(load(path));
const data = {born:read('data/born.json'), world:read('data/world.json'), timeline:read('data/timeline.json')};
const sixty = require('../../sixty/sixty.js');
const story = sixty.buildStory(data,{year:1990},2027);
assert.match(story.scenes[0].caption,/5,298,962,018/);
assert.equal(story.change.delta,2916462875);
const missing = sixty.buildStory(data,{year:2027},2027);
assert(!missing.scenes[0].caption.includes('World Bank estimate for 2027'));
const nodes = {};
const node = id => nodes[id] ??= {style:{},classList:{add(){},remove(){}},querySelectorAll:()=>[],setAttribute(k,v){this[k]=v}};
const document = {getElementById:node, body:node('body'),addEventListener(){}};
const WP = {S:{data:data.world,mode:'density',cityDataReady:true,cIndex:{}},setMode(m){this.S.mode=m},repaint(){},fl:()=>'',short:String,livePop:c=>c.pop};
const window = {WP};
const ctx = vm.createContext({document,window,history:{replaceState(){}},location:{hash:'#daily',pathname:'/'},setInterval,clearInterval,clearTimeout,setTimeout,localStorage:{getItem(){return null}}});
vm.runInContext(load('timeline.js'),ctx);
window.WPTL._T.data=data.timeline;
window.WPTL.open(1900);
async function test(){
 await new Promise(resolve=>setImmediate(resolve));
 assert.match(node('tlWorld').textContent,/1\.63 billion/);
 node('tlPlay').onclick();
 try {assert.equal(node('tlPlay')['aria-label'],'Pause timeline')} finally {window.WPTL.close()}
 assert.equal(WP.S.mode,'density');
 const app=load('app.js');
 const hash=app.slice(app.indexOf('function applyHash()'),app.indexOf('\n}',app.indexOf('const [cpart, citypart]'))+2);
 let arg;
 window.WPGAME={open(o){arg=o}};
 ctx.S=WP.S;
 vm.runInContext(hash+';applyHash()',ctx);
 assert.equal(arg.daily,true);
 vm.runInContext(load('game.js'),ctx);
 // Stub the visual round after the seeded deck has been constructed.
 document.querySelector=()=>null;
 node('gmBoard').querySelector=()=>null;
 window.WPGAME.open(arg);
 assert.equal(window.WPGAME._G.mode,'daily');
 assert.equal(window.WPGAME._G.dailyRounds.length,10);
 window.WPGAME.close();
 let clicked,copy;
 const button = {classList:{add(){}},addEventListener(_,fn){clicked=fn}};
 const status={};
 document.querySelectorAll=()=>[{querySelector:k=>k==='button'?button:k==='cite'?{textContent:'Fixed source'}:status}];
 ctx.navigator={clipboard:{writeText:async t=>{copy=t}}};
 vm.runInContext(load('citation.js'),ctx);
 await clicked();
 assert.equal(copy,'Fixed source');
 ctx.navigator.clipboard.writeText=async()=>{throw Error('denied')};
 await clicked();
 assert.match(status.textContent,/Select and copy/);
 console.log('Birth year, missing year, timeline, daily deep link, ten rounds and clipboard checks passed.');
}
test().catch(e=>{console.error(e);process.exitCode=1});
