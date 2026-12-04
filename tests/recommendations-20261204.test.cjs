const assert = require('node:assert/strict');
const fs = require('node:fs'),path = require('node:path'),vm=require('node:vm');
const {filterCatalog,heightValue}=require('../app.js');
const rows=require('../data/catalog.json');
const expected = [
'simsun_v503_12','apple_kai_12','nokia_dct3_1999','renoufangsong-16','hzk_hzk16','hanyi-pixel-xingkai15','simsun_v303_12','wenquanyi_song_16','sony_psp_bwfont_16x18','mingliu_native_13','fusion10','wqx_nc1020_12','hbf_Beijing16','hzk_hzk12','ark12','zpix12','samsung_r208_16','firefly_sung_14','wqx_pc505_14x15','gnu_unifont_16'];
const ids=rs=>rs.map(r=>r.id);
const manifest=require('../data/update-recommendations-20261204.json');
assert.deepEqual(manifest.afterRecommendedIds,expected);
assert.equal(rows.length,273);
assert.equal(rows.filter(r=>r.priority>0).length,20);
for(const [i,id] of expected.entries())assert.equal(rows.find(r=>r.id===id).priority,20-i);
for(const r of rows.filter(r=>!expected.includes(r.id)))assert.equal(r.priority,0);
assert.deepEqual(ids(filterCatalog(rows,{}).slice(0,20)),expected);
const context={window:{}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../data/catalog.js'),'utf8'),context);
assert.equal(JSON.stringify(context.window.FONT_CATALOG),JSON.stringify(rows));
const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
assert.deepEqual([...html.matchAll(/<article[^>]*data-row-id="([^"]+)"/g)].map(m=>m[1]),ids(filterCatalog(rows,{})));
for(const mode of ['height','height-desc','name','recent'])assert.deepEqual(ids(filterCatalog(rows,{},'',mode)),ids(filterCatalog(rows.map(r=>({...r,priority:0})),{},'',mode)));
for(const h of ['12','16']){const matching=filterCatalog(rows,{height:[h]});assert(matching.every(r=>heightValue(r)===h));assert.deepEqual(ids(matching.filter(r=>r.priority>0)),expected.filter(id=>heightValue(rows.find(r=>r.id===id))===h))}
assert.equal(rows.find(r=>r.id==='sony-g90-original').priority,0);
console.log('Exact approved twenty, 273 total, static/dynamic order, filters, and manual sorts passed.');
