export function protectedMail(m){return m.priority==="High"||m.labels.includes("STARRED")||m.labels.includes("IMPORTANT");}
export function bulk(m){return ["Promotions","Newsletters"].includes(m.category)&&(m.confidence==="Strong"||m.listId||m.unsubscribe||m.labels.includes("CATEGORY_PROMOTIONS"));}
export function folder(m,v,now=Date.now()){
 const age=m.date>0&&m.date<=now?(now-m.date)/86400000:-1;
 const addr=((m.from||"").match(/<([^>]+)>/)?.[1]||m.from||"").trim().toLowerCase();
 return v==="Old mail"?age>=90:v==="Large mail"?m.size>=5242880:v==="Mailing lists"?!!(m.listId||m.unsubscribe||m.category==="Newsletters"):v==="No-reply"?/^(no[._-]?reply|do[._-]?not[._-]?reply)@/.test(addr):v==="Protected"?protectedMail(m):false;
}
export function suggestions(rows,now=Date.now()){
 const inbox=rows.filter(m=>m.labels.includes("INBOX"));
 const eligible=m=>!protectedMail(m)&&!m.labels.includes("UNREAD")&&bulk(m);
 const groups=new Map();
 for(const m of inbox){const k=((m.from||"").match(/<([^>]+)>/)?.[1]||m.from||"").trim().toLowerCase();if(k.includes("@")&&m.date>0&&m.date<=now){if(!groups.has(k))groups.set(k,[]);groups.get(k).push(m);}}
 const older=[];
 for(const ms of groups.values()){if(ms.length<2||!ms.every(bulk))continue;const newest=Math.max(...ms.map(m=>m.date));older.push(...ms.filter(m=>m.date<newest&&eligible(m)));}
 const make=(id,title,desc,ms)=>({id,title,desc,ids:ms.map(m=>m.id)});
 return [make("promo","Read promotions","Archive marketing emails you have already read.",inbox.filter(m=>eligible(m)&&m.category==="Promotions")),make("old","Old bulk mail","Read newsletters and offers older than 90 days.",inbox.filter(m=>eligible(m)&&folder(m,"Old mail",now))),make("news","Old newsletters","Read newsletters at least seven days old.",inbox.filter(m=>eligible(m)&&m.category==="Newsletters"&&m.date>0&&now-m.date>=604800000)),make("newest","Keep newest","Keep the newest mail from each bulk sender; review older read messages.",older)];
}