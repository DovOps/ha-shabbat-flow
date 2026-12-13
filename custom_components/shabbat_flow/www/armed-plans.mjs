import {initialLanguage} from './language.mjs';
import {setupExecution,executionWords} from './execution.mjs';
import {journeyWords} from './journey-words.mjs';
let language=initialLanguage();const $=id=>document.getElementById(id);
function render(){document.documentElement.lang=language;document.documentElement.dir=language==='he'?'rtl':'ltr';$('language').value=language;$('language').disabled=false;$('title').textContent=journeyWords[language].armed;$('notice').textContent=executionWords[language].frozen_notice;setupExecution({root:$('execution-panel'),integrated:true,lang:()=>language,getBundle:()=>null,isReady:()=>false});}
$('language').onchange=()=>{language=$('language').value;render();};render();
