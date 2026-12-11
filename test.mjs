import {readFileSync} from "node:fs";
const {groups,classify,plan}=await import("data:text/javascript;base64,"+Buffer.from(readFileSync(new URL("./classifier.js",import.meta.url))).toString("base64"));
const checks=[["Interview invitation","Jobs & careers"],["Semester enrolment","Education"],["Payment due","Finance & bills"],["Parcel shipped","Orders & delivery"],["Project update","Work & clients"],["Boarding pass","Travel & events"],["Security alert","Security & accounts"],["Happy birthday","Personal"],["Weekly digest","Newsletters"],["Flash sale","Promotions"],["Hello","Other"]];
function test(){
 let n=0;const ok=(v,msg)=>{if(!v)throw Error(msg);n++;};
 for(const [subject,category] of checks)ok(classify({subject}).category===category,subject);
 ok(classify({subject:"Security alert"}).priority==="High","priority");
 ok(classify({from:"hello@uni.edu",subject:"hello"},[{field:"sender",term:"uni.edu",category:"Work & clients"}]).category==="Work & clients","rule");
 ok(classify({subject:"hello",labels:["CATEGORY_PROMOTIONS"]}).category==="Promotions","gmail signal");
 ok(classify({subject:"hello",unsubscribe:true}).category==="Newsletters","list signal");
 const rs=[{id:"1",selected:true,category:"Education",labels:["INBOX","UNREAD"],priority:"Normal"},{id:"2",selected:true,category:"Education",labels:["INBOX","STARRED","L"],priority:"High"},{id:"3",selected:false,category:"Education",labels:["INBOX"],priority:"Normal"}];
 const ls=[{type:"user",name:"Organizer - Education",id:"L"}];
 ok(JSON.stringify(plan(rs,ls,"label")[0].ids)==='["1"]',"label excludes already applied");
 ok(JSON.stringify(plan(rs,ls,"archive")[0].ids)==='["1"]',"protect priority");
 ok(JSON.stringify(plan(rs,ls,"read")[0].ids)==='["1"]',"read only unread");
 ok(plan([{id:"x",selected:true,category:"Other",labels:[]}],[],"label").length===0,"unknown category");
 ok(plan(rs,ls,"delete").length===0,"no delete");
 return n;
}
console.log(test()+" checks passed");
