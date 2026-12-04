const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createFavoriteStore,bindSpecimenDetails}=require('../app.js');
const rows=require('../data/catalog.json'),curation=require('../data/curation.json');
const ids=new Set(rows.map(r=>r.id));
assert.equal(rows.length,require('../data/release-psa.json').totalRows-require('../data/curation.json').postPsaRemovedIds.length-require('../data/curation.json').postEfontRemovedIds.length+26+require('../data/release-mstar18.json').addedIds.length+require('../data/release-san5.json').addedIds.length+require('../data/release-windows32.json').addedIds.length+require('../data/release-ps2-china.json').addedIds.length+require('../data/release-sunplus.json').addedIds.length+require('../data/release-samsung-r208.json').addedIds.length+require('../data/release-hpux-sung.json').addedIds.length+require('../data/release-hpux-song.json').addedIds.length+require('../data/release-aix-isas-cns.json').addedIds.length+require('../data/release-phone-gdr.json').addedIds.length+require('../data/release-p802.json').addedIds.length-require('../data/release-p802.json').mergedIds.length-require('../data/curation.json').postSolarisGb2312RemovedIds.length+require('../data/release-alcatel715.json').addedIds.length+require('../data/release-psp-bwfont.json').addedIds.length+require('../data/release-mrobe-mr100.json').addedIds.length+require('../data/release-samsung-ypt6.json').addedIds.length+require('../data/release-sc-song13.json').addedIds.length+require('../data/release-ms-song14.json').addedIds.length+require('../data/release-xelibri14.json').addedIds.length+require('../data/release-hitech-adp3.json').addedIds.length+require('../data/release-approved-four.json').addedIds.length+require('../data/release-simsun-versions.json').addedIds.length+require('../data/release-emperor-dos.json').addedIds.length+require('../data/release-motorola-advisor.json').addedIds.length+require('../data/release-wonder-ent702ve.json').addedIds.length+require('../data/release-zhenhan-v300.json').addedIds.length+require('../data/release-palm-cjkos-gbk24.json').addedIds.length+require('../data/release-h01.json').addedIds.length+require('../data/release-gtwin.json').addedIds.length+require('../data/release-jqk.json').addedIds.length+require('../data/release-cxdos.json').addedIds.length+require('../data/release-rongta.json').addedIds.length+require('../data/release-cipherlab.json').addedIds.length+require('../data/release-idec.json').addedIds.length+require('../data/release-mitsubishi-got1000.json').addedIds.length);assert.equal(curation.removedIds.length,34);
for(const id of [...curation.removedIds,...Object.keys(curation.merged)])assert(!ids.has(id));
assert(ids.has('taipeil24'),'Do not confuse separate Taipei l24 entry');
for(const [old,id] of Object.entries(curation.merged))assert(rows.find(r=>r.id===id).relatedSources.length);
const store=createFavoriteStore(()=>({getItem:()=>JSON.stringify([...Object.keys(curation.merged),'removed']),setItem(){}}),ids,curation.merged);
assert.deepEqual(store.ids,Object.values(curation.merged));
function el(){const handlers={};return{handlers,scrollLeft:0,scrollTop:0,classList:{add(){}},setAttribute(){},focus(){},addEventListener(n,f){handlers[n]=f;}};}
const image=el(),scroll=el();let opens=0;bindSpecimenDetails(image,scroll,'测试',()=>opens++);
const ev=(extras={})=>({preventDefault(){},detail:1,clientX:0,clientY:0,...extras});
image.handlers.pointerdown(ev());image.handlers.click(ev());assert.equal(opens,1);
image.handlers.pointerdown(ev());image.handlers.pointermove(ev({clientX:20}));image.handlers.click(ev());assert.equal(opens,1);
image.handlers.pointerdown(ev());scroll.scrollLeft=20;scroll.handlers.scroll();image.handlers.click(ev());assert.equal(opens,1);
image.handlers.pointerdown(ev());image.handlers.pointercancel();image.handlers.click(ev());assert.equal(opens,1);
image.handlers.keydown(ev({key:'Enter'}));image.handlers.keydown(ev({key:' '}));assert.equal(opens,3);
const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
assert(html.includes('id="detail-content" class="dialog-body"'));assert(html.includes('aria-label="字形对比内容"'));assert(html.includes('aria-label="关于本站内容"'));
const css=fs.readFileSync(path.join(__dirname,'../styles.css'),'utf8');assert(css.includes('dialog[open]{display:flex;flex-direction:column}'));assert(css.includes('.dialog-body{flex:1 1 auto;min-height:0;min-width:0;overflow:auto;'));
console.log('Curation tests passed: 34 exclusions, 4 merges/provenance/favorites, pointer/keyboard/scroll suppression, fixed-header modal structure. Not a real-browser visual test.');

const stale=createFavoriteStore(()=>({getItem:()=>JSON.stringify(['monotype_bitmap_hk','pixels_han_main']),setItem(){}}),ids,curation.merged);assert.deepEqual(stale.ids,['pixels_han_main']);assert(!ids.has('monotype_bitmap_hk'));

const removedHanyi=createFavoriteStore(()=>({getItem:()=>JSON.stringify(['hanyi-pixel-power','hanyi-pixel-invasion','hanyi-pixel13']),setItem(){}}),ids,curation.merged);assert.deepEqual(removedHanyi.ids,['hanyi-pixel13']);

// Legacy SimSun favorites now resolve to the identified 5.03 bitmap, not Founder.
for (const size of [12,14]) {
 assert.equal(curation.merged[`simsun_native_${size}`],`simsun_v503_${size}`);
}
const simsunFavorites=createFavoriteStore(()=>({getItem:()=>JSON.stringify(['simsun_native_12','simsun_native_14','founder_pixel12','founder_pixel14']),setItem(){}}),ids,curation.merged);
assert.deepEqual(simsunFavorites.ids,['simsun_v503_12','simsun_v503_14','founder_pixel12','founder_pixel14']);
