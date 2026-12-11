const BASE="https://gmail.googleapis.com/gmail/v1/users/me";
export async function request(token,path,body){
 const r=await fetch(BASE+path,{method:body===undefined?"GET":"POST",headers:{Authorization:"Bearer "+token,...(body===undefined?{}:{"Content-Type":"application/json"})},body:body===undefined?undefined:JSON.stringify(body),cache:"no-store",redirect:"error",signal:AbortSignal.timeout(30000)});
 if(!r.ok)throw Error(r.status===401?"Authorization expired. Disconnect and reconnect.":"Gmail request failed (HTTP "+r.status+"). Check consent, API setup and quotas.");
 const raw=await r.text();return raw?JSON.parse(raw):{};
}
export async function connect(){
 if(!chrome.runtime.getManifest().oauth2?.client_id || chrome.runtime.getManifest().oauth2.client_id.startsWith("YOUR_"))throw Error("Developer setup required: configure the OAuth client in manifest.json. See README.");
 const r=await chrome.identity.getAuthToken({interactive:true});if(!r.token)throw Error("Sign-in was not completed.");
 if(r.grantedScopes&&!r.grantedScopes.includes("https://www.googleapis.com/auth/gmail.modify"))throw Error("Gmail permission was not granted.");
 const p=await request(r.token,"/profile");return {token:r.token,email:p.emailAddress};
}
export async function scan(token,limit,progress){
 let ids=[],next="";do{const q=new URLSearchParams({labelIds:"INBOX",maxResults:String(Math.min(100,limit-ids.length))});if(next)q.set("pageToken",next);const p=await request(token,"/messages?"+q);ids.push(...(p.messages||[]).map(x=>x.id));next=p.nextPageToken||"";}while(next&&ids.length<limit);
 ids=[...new Set(ids)].slice(0,limit);const rows=[];let failures=0;
 for(let i=0;i<ids.length;i+=5){const batch=await Promise.allSettled(ids.slice(i,i+5).map(async id=>{const q=new URLSearchParams({format:"metadata"});for(const h of ["From","Subject","List-ID","List-Unsubscribe"])q.append("metadataHeaders",h);const m=await request(token,"/messages/"+encodeURIComponent(id)+"?"+q);const h=Object.fromEntries((m.payload?.headers||[]).map(x=>[x.name.toLowerCase(),x.value]));return {id:m.id,subject:h.subject||"(No subject)",from:h.from||"",snippet:m.snippet||"",labels:m.labelIds||[],date:Number(m.internalDate)||0,size:Number(m.sizeEstimate)||0,threadId:m.threadId,listId:!!h["list-id"],unsubscribe:!!h["list-unsubscribe"]};}));for(const x of batch)if(x.status==="fulfilled")rows.push(x.value);else failures++;progress(Math.min(i+5,ids.length),ids.length);}
 return {rows,failures,more:!!next};
}
export async function ensureLabel(token,name,labels){
 let l=labels.find(x=>x.type==="user"&&x.name===name);
 if(!l){l=await request(token,"/labels",{name,labelListVisibility:"labelShow",messageListVisibility:"show"});labels.push(l);}return l.id;
}
export async function getLabels(token,id){const m=await request(token,"/messages/"+encodeURIComponent(id)+"?format=minimal");return m.labelIds||[];}
export async function modify(token,ids,add,remove){if(ids.length&&(add.length||remove.length))await request(token,"/messages/batchModify",{ids,addLabelIds:add,removeLabelIds:remove});}
