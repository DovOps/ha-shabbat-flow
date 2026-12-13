import {setupExecution,executionWords} from './execution.mjs';
const query=new URLSearchParams(location.search),id=query.get('id'),$=key=>document.getElementById(key);
let language=query.get('lang')==='he'?'he':'en';
function render(){
 document.documentElement.lang=language;document.documentElement.dir=language==='he'?'rtl':'ltr';$('language').value=language;
 $('title').textContent=language==='he'?'ניהול התוכנית השמורה':'Manage saved schedule';$('notice').textContent=executionWords[language].frozen_notice;
 if(!/^[a-f0-9]{32}$/.test(id??'')){$('execution-panel').textContent=executionWords[language].execute_missing;return;}
 setupExecution({root:$('execution-panel'),runId:id,integrated:true,lang:()=>language,getBundle:()=>null,isReady:()=>false});
}
$('language').onchange=()=>{language=$('language').value;render();};render();
