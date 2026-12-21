// Checks the nine-language text and word lists. Usage: node web/check.mjs [folder with the page files] [other index.html]
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
const dir=process.argv[2]||path.dirname(fileURLToPath(import.meta.url)),read=f=>fs.readFileSync(path.resolve(dir,f),'utf8');
const problems=[],fail=(...m)=>problems.push(m.join(' '));
const c=vm.createContext({});
const i18n=read('i18n.js');
vm.runInContext(i18n+read('words.js')+';Object.assign(this,{LANGUAGES,TEXT,WORDS,CONCEPTS,FILLER,understand,explain,label,pickLanguage})',c);
const {LANGUAGES,TEXT,WORDS,CONCEPTS,FILLER,understand,label,pickLanguage}=c;
const expected=['en','ko','ja','zh-Hant','zh-Hans','pt-BR','de','fr','es'],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
if(!same(Object.keys(LANGUAGES),expected))fail('languages',Object.keys(LANGUAGES));

// 1. Every key: all nine languages, no blanks, same placeholders.
const slots=s=>(s.match(/\{\w+\}/g)||[]).sort();
for(const [key,row] of Object.entries(TEXT)){
  for(const l of expected){
    if(typeof row[l]!=='string'||!row[l].trim())fail('missing or empty',key,l);
    else if(!same(slots(row[l]),slots(row.en)))fail('placeholder',key,l,row[l]);
    else if(/[<>&"]/.test(row[l])&&!/ & /.test(row[l]))fail('markup character',key,l);
  }
  for(const l of Object.keys(row))if(!expected.includes(l))fail('unknown language',key,l);
}
const names=[...i18n.matchAll(/^([A-Za-z]\w*):\{en:/gm)].map(m=>m[1]);
for(const n of names)if(names.indexOf(n)!==names.lastIndexOf(n))fail('duplicate key',n);
// Han characters of the wrong script are easy to miss by eye.
const simplified=/[们这说图书馆园间线网关开发设计项读写错误标签显达页转载远层储变单双无资讯隐举报乐铁药观岛]/,traditional=/[們這說圖書館園間線網關開發設計項讀寫錯誤標籤顯達頁轉載遠層儲變單雙無資訊隱舉報樂鐵藥觀島]/;
const onlyS=[...'们这说图书馆园间线网关开发设计项读写错误标签显达页转载远层储变单双无资讯隐举报乐铁药观岛'].filter((ch,i)=>ch!==[...'們這說圖書館園間線網關開發設計項讀寫錯誤標籤顯達頁轉載遠層儲變單雙無資訊隱舉報樂鐵藥觀島'][i]);
const onlyT=[...traditional.source.slice(1,-1)].filter((ch,i)=>ch!==[...simplified.source.slice(1,-1)][i]);
const lines=l=>[...Object.values(TEXT).map(r=>r[l]),...Object.values(WORDS[l])];
for(const s of lines('zh-Hant'))if([...s].some(ch=>onlyS.includes(ch)))fail('simplified character in zh-Hant',s);
for(const s of lines('zh-Hans'))if([...s].some(ch=>onlyT.includes(ch)))fail('traditional character in zh-Hans',s);
for(const l of expected.filter(l=>l!=='ko'))for(const s of lines(l))if(/[가-힣]/.test(s))fail('Hangul in',l,s);

// 2. Keys used by the page exist, defined keys are used, no text is left in the code.
const app=read('app.js'),pages=[read('index.html'),...process.argv.slice(3).map(f=>fs.readFileSync(f,'utf8'))];
const used=new Set([...app.matchAll(/'([A-Za-z]\w*)'/g)].map(m=>m[1]));
for(const m of pages.join('\n').matchAll(/data-t="(\w+)"/g)){used.add(m[1]);if(!TEXT[m[1]])fail('page uses unknown key',m[1])}
for(const m of app.matchAll(/\b(?:t|fault)\('(\w+)'/g))if(!TEXT[m[1]])fail('code uses unknown key',m[1]);
for(const m of read('words.js').matchAll(/'(note\w+|matched|ignored)'/g))used.add(m[1]);
const dynamic=/^(?:error\d{3}|s\d|\w+Example|display|bottles|glass|fire|rack|library|casement|staticPrivacy|staticPolicy|source|policy\w*)$/;
for(const k of Object.keys(TEXT))if(!used.has(k)&&!dynamic.test(k))fail('unused key',k);
if(/[가-힣ぁ-んァ-ヶ一-鿿]/.test(app))fail('CJK literal left in app.js');
for(const m of app.matchAll(/'([A-Z][a-z]+ [a-z][^'<>]*)'/g))fail('English sentence left in app.js:',m[1]);
for(const [i,page] of pages.entries())if(/[가-힣]/.test(page))fail('Hangul left in page',i);

// 3. Language choice: saved value, then browser list, then English.
for(const [saved,list,want] of [
  [null,['zh-TW'],'zh-Hant'],[null,['zh-HK'],'zh-Hant'],[null,['zh-MO'],'zh-Hant'],[null,['zh-Hant-CN'],'zh-Hant'],[null,['zh-Hant'],'zh-Hant'],
  [null,['zh-CN'],'zh-Hans'],[null,['zh-SG'],'zh-Hans'],[null,['zh-Hans-TW'],'zh-Hans'],[null,['zh'],'zh-Hans'],[null,['yue-HK'],'zh-Hant'],
  [null,['pt'],'pt-BR'],[null,['pt-PT'],'pt-BR'],[null,['pt-BR'],'pt-BR'],[null,['es-419'],'es'],[null,['fr-CA','en'],'fr'],[null,['de-AT'],'de'],
  [null,['ja-JP'],'ja'],[null,['ko-KR'],'ko'],[null,['en-GB'],'en'],[null,['sv','nl','de'],'de'],[null,['sv'],'en'],[null,[],'en'],[null,undefined,'en'],
  ['ko',['en-US'],'ko'],['en',['ko-KR'],'en'],['zh-Hant',['en'],'zh-Hant'],['pt-BR',['en'],'pt-BR'],['klingon',['ja'],'ja'],['constructor',['fr'],'fr'],['',['es-MX'],'es']
])if(pickLanguage(saved,list)!==want)fail('language choice',saved,list,'->',pickLanguage(saved,list),'expected',want);

// 4. Words: each label shown to people is understood on its own, in its own language.
const kept=['without.tiles'];
for(const l of expected){
  if(!FILLER[l])fail('no filler list',l);
  for(const k of Object.keys(WORDS[l]))if(!CONCEPTS[k])fail('unknown concept',l,k);
  for(const k of Object.keys(CONCEPTS)){
    if(kept.includes(k)&&(l==='en'||l==='ko'))continue; // read by the engine itself
    if(!WORDS[l][k]){fail('no words for',l,k);continue}
    if(WORDS[l][k].split('|').some(w=>w[0]==='-')&&l!=='en'&&l!=='ko')fail('only the engine languages may skip matching',l,k);
    const u=understand(kept.includes(k)?WORDS[l][k].split('|')[0]:label(k,l),l);
    if(WORDS[l][k][0]!=='-'&&!(u.used.length===1&&u.used[0]===k&&!/[^\s]/.test(u.prompt.replace(CONCEPTS[k],''))))fail('label not understood',l,k,JSON.stringify(u));
  }
  for(const w of FILLER[l].split('|'))if(/^(?:no|not|without|kein.*|ohne|sans|sin|sem|なし|不|無|无|没|沒|안|없.*)$/i.test(w)&&l!=='pt-BR')fail('negation hidden',l,w);
}
// A long description must stay within the engine's 600 characters and report what was dropped.
const long=understand('本'.repeat(300)+'書店'.repeat(2)+'妖精の森'+'x y '.repeat(60),'ja');
if(long.prompt.length>600)fail('engine prompt too long',long.prompt.length);

// 5. Default titles and examples pass the gallery's plain-text rule.
const banned=/[\p{C}<>@]|(?:https?:|www\.|[a-z0-9-]+\.[a-z]{2,}\b)|\d(?:[\s.-]*\d){8}/iu;
for(const k of ['newBuilding','variation','imported','customBuilding','custom','remix','promptExample','worldExample','useExample','s0','s1','s2','s3','s4','s5'])for(const l of expected){
  if(banned.test(TEXT[k][l]))fail('gallery would reject',k,l);
  if(/^s\d$/.test(k)&&TEXT[k][l].length>57)fail('title too long',k,l);
}
console.log(Object.keys(TEXT).length,'keys x',expected.length,'languages,',Object.keys(CONCEPTS).length,'word concepts,',Object.values(WORDS).reduce((n,w)=>n+Object.values(w).join('|').split('|').length,0),'words');
console.log(problems.length?'FAIL\n'+problems.join('\n'):'PASS');
process.exitCode=problems.length?1:0;
