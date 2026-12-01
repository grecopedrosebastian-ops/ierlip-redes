const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch();
for(const v of ['iva','mono']){const p=await b.newPage({viewport:{width:1240,height:1000},deviceScaleFactor:2});await p.goto('file://'+__dirname+'/report.html?v='+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
const r=await p.evaluate(()=>rects());fs.writeFileSync(`rep_${v}.json`,JSON.stringify(r));await p.screenshot({path:`rep_${v}.png`,fullPage:true});console.log(v,r.page.h);}
await b.close();})();
