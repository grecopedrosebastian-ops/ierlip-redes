const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{
 const [,,page_,mode,out,...rest]=process.argv;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
 await p.goto('file://'+page_);await p.evaluate(()=>window.ready);await p.waitForTimeout(300);
 if(mode==='stills'){for(const t of rest){await p.evaluate(t=>seek(+t),t);await p.screenshot({path:`${out}_${t}.jpg`,type:'jpeg',quality:80});}}
 else{const fps=30,total=await p.evaluate(()=>TOTAL),n=Math.ceil(total*fps);const audio=rest[0];
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',''+fps,'-c:v','mjpeg','-i','-','-i',audio,'-af','apad','-t',''+total,'-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  for(let i=0;i<n;i++){await p.evaluate(t=>seek(t),i/fps);const buf=await p.screenshot({type:'jpeg',quality:92});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%300==0)console.log('frame',i,'/',n);}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));}
 await b.close();})();
