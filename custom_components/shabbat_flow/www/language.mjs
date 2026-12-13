export function initialLanguage(){
 const requested=new URLSearchParams(location.search).get('lang');if(['en','he'].includes(requested))return requested;
 try{const saved=sessionStorage.getItem('sf-ui-language');if(['en','he'].includes(saved))return saved;}catch{}
 return navigator.language.startsWith('he')?'he':'en';
}
