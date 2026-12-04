const assert = require('node:assert/strict');
const {filterCatalog,missingNotice,formatData,safeSourceUrl} = require('../app.js');
const rows = [
{name:'A', family:'甲', width:12,height:12,scripts:['简体中文'],styles:['黑体'],uses:['终端']},
{name:'B', family:'乙', width:16,height:16,scripts:['繁体中文'],styles:['宋体'],uses:['终端']},
{name:'C', family:'乙', width:8,height:12,scripts:['繁体中文'],styles:['黑体'],uses:['游戏']}
];
assert.equal(filterCatalog(rows,{}).length,3);
assert.equal(filterCatalog(rows,{scripts:['简体中文','繁体中文']}).length,3);
assert.deepEqual(filterCatalog(rows,{scripts:['繁体中文'],styles:['黑体']}).map(x=>x.name),['C']);
assert.deepEqual(filterCatalog(rows,{height:['12']}).map(x=>x.name),['A','C']);
assert.equal(filterCatalog(rows,{uses:['没有的用途']}).length,0);
assert.deepEqual(filterCatalog(rows,{},'乙').map(x=>x.name),['C','B']);
assert.deepEqual(filterCatalog(rows,{},'','height-desc').map(x=>x.name),['B','A','C']);
assert.deepEqual(filterCatalog(rows,{},'','name').map(x=>x.name),['A','B','C']);
assert.deepEqual(filterCatalog(rows,{height:['12'],scripts:['繁体中文']}).map(x=>x.name),['C']);
assert.deepEqual(filterCatalog(rows,{height:['16']}).map(x=>x.name),['B']);
assert.equal(filterCatalog(rows,{height:[]}).length,3);
assert.equal(filterCatalog(rows,{height:['99']}).length,0);
const extremeRows = [{...rows[0],name:'tiny',width:6,height:6},{...rows[0],name:'large',width:48,height:48}];
assert.deepEqual(filterCatalog(extremeRows,{height:['6']}).map(x=>x.name),['tiny']);
assert.deepEqual(filterCatalog(extremeRows,{height:['48']}).map(x=>x.name),['large']);
assert.equal(rows[0].name,'A');
assert.equal(missingNotice({missing:[]}), '');
assert.equal(missingNotice({hanMissing:['视'],asciiMissing:['A'],missing:['视','A']}), '中文缺字：视；拉丁字符／符号缺字：A。对应位置留空，不借用其他字体补齐。');
assert.equal(missingNotice({missing:['天']}), '缺字：天。对应位置留空，不借用其他字体补齐。');
assert.equal(formatData({nested:{pixels:[6,8]}}),'nested：pixels：6、8');
assert.equal(safeSourceUrl('javascript:alert(1)'),null);
assert.equal(safeSourceUrl('data:text/html,bad'),null);
assert.equal(safeSourceUrl('/relative'),null);
assert.equal(safeSourceUrl('https://littlelimit.net/k6x8.htm'),'https://littlelimit.net/k6x8.htm');
assert.equal(missingNotice({asciiMissing:['A'],missing:['A'],omittedEmptyLines:['ascii']}), '拉丁字符／符号缺字：A。拉丁字符行全部缺失，样图省略该空白行；不借用其他字体补齐。');
console.log('Filter tests passed: single height across different widths, OR within other groups, AND across groups, family, empty, sort and no mutation.');

const actualRows=require('../data/catalog.json');
for(const [id,height] of [['hanyi-pixel9',9],['hanyi-pixel11',11],['hanyi-pixel13',13],['hanyi-pixel-xingkai15',15]]) {
 const row=actualRows.find(r=>r.id===id);assert(require('../app.js').filterCatalog(actualRows,{height:[String(height)]}).some(r=>r.id===id));assert.equal(require('../app.js').dimensions(row),`设计字高 ${height}px`);
}
assert(require('../app.js').missingNotice(actualRows.find(r=>r.id==='hanyi-pixel11')).includes('未绘制（原字体有字形）'));

for(const n of [12,14]){const r=actualRows.find(r=>r.id===`psa_c_screen_${n}`);assert(require('../app.js').filterCatalog(actualRows,{height:[String(n)]}).includes(r));assert.equal(require('../app.js').heightValue(r),String(n));}

// AIX filters by measured Han ink height without rewriting its original cell.
{
 const api=require('../app.js'), r=actualRows.find(r=>r.id==='aix_isas_cns_24');
 assert.equal(api.heightValue(r),'24');
 assert.equal(api.dimensions(r),'24px字面 · 存储 26×27');
 assert(api.filterCatalog(actualRows,{height:['24']}).includes(r));
 assert(!api.filterCatalog(actualRows,{height:['27']}).includes(r));
 assert.deepEqual(api.filterCatalog(actualRows,{},'','recent').slice(0,35).map(row=>row.id),['mitsubishi_got1000_unicode_mincho_16','mitsubishi_got1000_unicode_gothic_16','mitsubishi_got1000_unicode_gothic_12','idec_windoi_nv2_16','cipherlab_8600_24','rongta_rls1000_24','rongta_rls1000_16','cxdos_50_cclib_16','jqk_release_j_16x15','panasonic_gtwin_mdsch_16','h01_16','palm_cjkos_gbk_24','zhenhan_kaiti_24','zhenhan_16x15','wonder_ent702ve_16','motorola_advisor_16','emperor_dos_16x15','simsun_v503_14','simsun_v503_12','simsun_v303_14','simsun_v303_12','asiasurf_tm16','richwin_42_song_16','deadf_game_16','windows31_mingli20','hitech_adp3_24','siemens_xelibri_14','ms_song_14','sc_song_13','samsung_ypt6_14x16','olympus_mrobe_mr100_12','sony_psp_bwfont_16x18','ms_ming_14','alcatel_ot715_13x14','sony_ericsson_p802_12']);
 assert.deepEqual([r.width,r.height,r.cellWidth,r.cellHeight],[26,27,26,27]);
}
