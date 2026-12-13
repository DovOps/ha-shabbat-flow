// The iframe receives a private MessagePort, never HA credentials.
let port,sequence=0,connecting=null;
const pending=new Map();let handshake=0;const client=Date.now().toString(36)+Math.random().toString(36).slice(2);
function disconnect(){
 port?.close();port=null;
 for(const job of pending.values()){clearTimeout(job.timer);job.reject(new Error('network'));}pending.clear();
}
function connection(){
 if(port)return Promise.resolve();if(connecting)return connecting;
 connecting=new Promise((resolve,reject)=>{
  const cleanup=()=>{clearTimeout(timeout);clearInterval(retry);window.removeEventListener('message',connect);};
  const connectionId=client+'-'+(++handshake);const hello=()=>window.parent.postMessage({type:'shabbat-flow-ready',connectionId},location.origin);
  function connect(event){
   if(event.source!==window.parent||event.origin!==location.origin||event.data?.type!=='shabbat-flow-connect'||event.data.connectionId!==connectionId||!event.ports?.[0])return;
   cleanup();port=event.ports[0];
   port.onmessage=event=>{const message=event.data,job=pending.get(message?.id);if(!job)return;pending.delete(message.id);clearTimeout(job.timer);job.resolve({ok:message.status>=200&&message.status<300,status:message.status,json:async()=>message.body});};
   port.onmessageerror=disconnect;port.start();resolve();
  }
  const timeout=setTimeout(()=>{cleanup();reject(new Error('network'));},15000),retry=setInterval(hello,500);
  window.addEventListener('message',connect);hello();
 }).finally(()=>{connecting=null;});return connecting;
}
export async function request(path,options={}){
 await connection();
 return new Promise((resolve,reject)=>{
  const id=++sequence,timer=setTimeout(disconnect,20000);
  pending.set(id,{resolve,reject,timer});
  try{port.postMessage({id,path,method:options.method??'GET',body:options.body});}catch{disconnect();}
 });
}
