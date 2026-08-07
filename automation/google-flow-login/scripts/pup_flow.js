const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
puppeteer.use(StealthPlugin());

(async () => {
  const b = await puppeteer.launch({headless:'new', args:['--no-sandbox']});
  const page = await b.newPage();
  await page.setViewport({width:1440,height:900});
  
  // Landing + CTA
  await page.goto('https://labs.google/fx/vi/tools/flow',{waitUntil:'domcontentloaded',timeout:30000});
  await new Promise(r=>setTimeout(r,8000));
  
  for(const btn of await page.$$('button')){
    const t=await btn.evaluate(e=>e.innerText.trim());
    if(t==='Create with Google Flow'){await btn.click();await new Promise(r=>setTimeout(r,5000));break;}
  }
  
  // Login
  await page.type('input[name="identifier"]','vananh.coin@gmail.com',{delay:40});
  await new Promise(r=>setTimeout(r,1000));
  await page.click('#identifierNext');
  await new Promise(r=>setTimeout(r,4000));
  
  const pw=await page.$('input[name="Passwd"]');
  if(pw){
    await pw.type('Vh@dodai6kytu',{delay:20});
    await new Promise(r=>setTimeout(r,1000));
    await page.click('#passwordNext');
    await new Promise(r=>setTimeout(r,6000));
  }
  
  await page.screenshot({path:'/root/stealth_challenge.png'});
  
  // 2FA - extract number
  if(page.url().includes('challenge')){
    const num = await page.evaluate(()=>{
      for(const e of document.querySelectorAll('*')){
        const t=(e.innerText||'').trim();
        if(/^\d{1,4}$/.test(t)&&e.offsetWidth>30&&e.offsetHeight>30){
          const fs=parseInt(window.getComputedStyle(e).fontSize);
          if(fs>30)return t;
        }
      }
      return null;
    });
    
    console.log('🔢 2FA NUMBER:', num||'CHECK SCREENSHOT');
    console.log('Tell user to tap this number on phone!');
    
    // Wait for approval
    try{await page.waitForNavigation({timeout:180000});}catch(e){}
  }
  
  // Navigate to project
  console.log('\nNavigating to project...');
  await page.goto('https://labs.google/fx/vi/tools/flow/project/caf2cdb6-316a-4be2-aa48-df0f47429e7b/edit/ab904e0f-05c1-4ca9-ab76-1e1d6a644d66',{waitUntil:'domcontentloaded',timeout:30000});
  await new Promise(r=>setTimeout(r,8000));
  
  console.log('URL:', page.url().substring(0,120));
  const body = await page.evaluate(()=>document.body.innerText.substring(0,500));
  console.log('Body:', body.substring(0,300));
  
  if(page.url().includes('edit')){
    console.log('✅ IN PROJECT!');
    await page.screenshot({path:'/root/stealth_project.png'});
    
    const tareas = await page.$$('textarea');
    if(tareas.length>0){
      await tareas[0].type('A majestic Bengal tiger in jungle, cinematic lighting',{delay:20});
      await new Promise(r=>setTimeout(r,2000));
      for(const b of await page.$$('button')){
        const t=await b.evaluate(e=>e.innerText.trim().substring(0,20));
        if(t.includes('Run')||t.includes('Generate')){
          await b.click();
          await new Promise(r=>setTimeout(r,15000));
          break;
        }
      }
      await page.screenshot({path:'/root/stealth_result.png'});
      console.log('Generation done!');
    }
  }
  
  await b.close();
})();
