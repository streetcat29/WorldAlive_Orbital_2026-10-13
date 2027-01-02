const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const code = fs.readFileSync(process.argv[2] || 'privacy-consent.js', 'utf8');
function boot({path='/methodology/', attestation='methodology', choice=null, signal=false, query='', hash='', form=false, storageBlocked=false}={}) {
  const elements = new Map(), scripts = [], stored = new Map();
  if (choice) stored.set('wa_privacy_consent_v1', choice);
  let reloads=0;
  function element(tag) {
    const el={tag, dataset:{}, children:[], events:{}, isConnected:true, focus(){}, setAttribute(){}, addEventListener(name,fn){this.events[name]=fn;}, append(...nodes){this.children.push(...nodes);}, querySelector(name){return this.children.find(x=>x.tag===name);}, remove(){this.removed=true;}};
    Object.defineProperty(el,'id',{set(v){elements.set(v,el);},get(){return Array.from(elements).find(x=>x[1]===el)?.[0];}});
    return el;
  }
  const head=element('head'), orig=head.append;
  head.append=function(...nodes){for(const x of nodes)if(x.tag==='script')scripts.push(x);orig.call(this,...nodes);};
  const footer=element('footer');
  const document={head, body:element('body'), currentScript:{dataset:{waPage:attestation}}, readyState:'complete', activeElement:element('a'), cookie:'', createElement:element, addEventListener(){}, querySelector(s){return s==='body > footer'?footer:s.startsWith('form,')&&form?element('form'):null;}};
  const location={pathname:path,search:query,hash,hostname:'www.theworldalive.com',protocol:'https:',origin:'https://www.theworldalive.com',reload(){reloads++;}};
  const window={addEventListener(){}};
  const localStorage={getItem(k){if(storageBlocked)throw Error('blocked');return stored.get(k)??null;},setItem(k,v){if(storageBlocked)throw Error('blocked');stored.set(k,v);}};
  vm.runInNewContext(code,{document,location,window,localStorage,navigator:{globalPrivacyControl:signal}});
  return {scripts,stored,window,click(id){elements.get(id).events.click();},get reloads(){return reloads;}};
}
let t=boot();assert.equal(t.scripts.length,0);assert.equal(t.window['ga-disable-G-5MH4QVCEC5'],true);
t.click('wa-consent-accept');assert.equal(t.scripts.length,1);assert.equal(t.window.waConsentDataLayer.length,4);assert.equal(t.window.waConsentDataLayer[0][2].ad_storage,'denied');
t.click('wa-consent-reject');assert.equal(t.reloads,1);assert.equal(t.window.waConsentDataLayer,undefined);assert.equal(t.window['ga-disable-G-5MH4QVCEC5'],true);
t=boot();t.click('wa-consent-reject');assert.equal(t.scripts.length,0);assert.equal(t.stored.get('wa_privacy_consent_v1'),'denied');
for(const options of [{path:'/about/',attestation:'about'},{path:'/born/'},{path:'/life/'},{path:'/embed/widget.html'},{query:'?test=1'},{hash:'#example'},{form:true},{signal:true},{attestation:'missing'},{storageBlocked:true}]) {
 const t=boot({...options,choice:'granted'}); assert.equal(t.scripts.length,0,JSON.stringify(options)); t.click('wa-consent-accept');assert.equal(t.scripts.length,0,JSON.stringify(options));
}
console.log('PASS: mocked consent flow, no requests before opt-in; rejection, withdrawal, personal routes, query/hash, GPC, missing attestation and blocked storage.');
