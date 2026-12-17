const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
for(const v of process.argv.slice(2)){const p=await b.newPage({viewport:{width:1240,height:1000},deviceScaleFactor:2});await p.goto('file://'+__dirname.replace(/\\/g,'/')+'/form.html?v='+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
const r=await p.evaluate(()=>rects());fs.writeFileSync(`doc_${v}.js`,'window.REP='+JSON.stringify(r)+';');await p.screenshot({path:`doc_${v}.png`,fullPage:true});console.log(v,r.page.h);}
await b.close();})();
