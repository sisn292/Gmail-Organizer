import {readFileSync} from "node:fs";
const {protectedMail,bulk,folder,suggestions}=await import("data:text/javascript;base64,"+Buffer.from(readFileSync(new URL("./cleanup.js",import.meta.url))).toString("base64"));
function checkCleanup(){
 const now=Date.UTC(2026,11,12),day=86400000;
 const m=(id,age,extra={})=>({id,from:"Offers <offers@example.com>",category:"Promotions",confidence:"Strong",priority:"Normal",labels:["INBOX"],date:now-age*day,size:100,...extra});
 const rows=[m("new",1),m("old",110),m("unread",120,{labels:["INBOX","UNREAD"]}),m("star",130,{labels:["INBOX","STARRED"]}),m("important",140,{labels:["INBOX","IMPORTANT"]}),m("priority",150,{priority:"High"}),m("news",15,{from:"news@example.com",category:"Newsletters"}),m("personal",150,{from:"friend@example.com",category:"Personal"}),m("large",1,{size:6000000,category:"Other",from:"x@example.com"})];
 const p=Object.fromEntries(suggestions(rows,now).map(x=>[x.id,x.ids]));let n=0;const ok=(v,msg)=>{if(!v)throw Error(msg);n++;};
 ok(p.promo.includes("old"),"promo");ok(!p.promo.includes("unread"),"unread");ok(p.old.includes("old"),"old");ok(!p.old.includes("personal"),"personal");ok(p.news.includes("news"),"newsletter");ok(JSON.stringify(p.newest)==='["old"]',"newest");for(const id of ["star","important","priority"])ok(!Object.values(p).flat().includes(id),"protect "+id);ok(folder(rows[8],"Large mail",now),"size");ok(folder(rows[1],"Old mail",now),"age");ok(!folder(m("zero",1,{date:0}),"Old mail",now),"unknown date");ok(folder(m("n",1,{from:"no-reply@example.com"}),"No-reply",now),"no reply");ok(!suggestions([m("a",1),m("b",2,{category:"Finance & bills"})],now)[3].ids.length,"mixed sender");ok(!suggestions([m("a",1),m("b",1)],now)[3].ids.length,"ties");return n;
}
console.log(checkCleanup()+" cleanup checks passed");
