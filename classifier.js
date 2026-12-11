export const groups=["Jobs & careers","Education","Finance & bills","Orders & delivery","Work & clients","Travel & events","Security & accounts","Personal","Newsletters","Promotions","Other"];
export function classify(m,rules=[]){
 const s=(m.subject||"").toLowerCase(),f=(m.from||"").toLowerCase(),b=(m.snippet||"").toLowerCase(),l=m.labels||[];
 const priority=l.includes("STARRED")||l.includes("IMPORTANT")||/\b(action required|urgent|overdue|payment due|security alert|interview invitation|final notice|deadline tomorrow|verify your account)\b/.test(s)?"High":"Normal";
 for(const r of rules){const v=r.field==="sender"?f:r.field==="subject"?s:s+" "+f+" "+b;if(r.term&&groups.includes(r.category)&&v.includes(r.term.toLowerCase()))return {category:r.category,priority,confidence:"Rule",reason:"Matched your "+r.field+" rule: "+r.term};}
 const patterns=[
 ["Jobs & careers",/\b(interview|job application|recruiter|recruitment|internship|vacancy|job offer|career opportunity|application status|application unsuccessful)\b/,/\b(careers|recruitment|talent)\b/],
 ["Education",/\b(assignment|lecture|tutorial|enrolment|enrollment|university|semester|exam results|course announcement|canvas announcement)\b/,/(\.edu\b|\.ac\.nz\b)/],
 ["Finance & bills",/\b(invoice|receipt|payment due|tax return|bill due|overdue payment|bank statement|payment confirmation|insurance premium)\b/,/\b(billing|accounts payable)\b/],
 ["Orders & delivery",/\b(order confirmation|tracking number|out for delivery|parcel|shipment|shipped|delivery update|order dispatched)\b/,/\b(courier|tracking)\b/],
 ["Work & clients",/\b(customer enquiry|customer inquiry|quotation|purchase order|support ticket|project update|meeting agenda|complaint|technical support)\b/,/\b(support|sales)\b/],
 ["Travel & events",/\b(boarding pass|flight booking|hotel reservation|event ticket|itinerary|booking confirmation|concert ticket)\b/,/\b(airline|booking)\b/],
 ["Security & accounts",/\b(security alert|verification code|password reset|new sign.in|verify your account|two.factor)\b/,null],
 ["Personal",/\b(happy birthday|family dinner|catch up|dinner plans|see you soon)\b/,null],
 ["Newsletters",/\b(newsletter|weekly digest|monthly roundup|daily briefing|weekly edition)\b/,/\b(newsletter)\b/],
 ["Promotions",/\b(special offer|sale ends|discount code|limited time offer|flash sale|percent off|shop now)\b/,/\b(marketing|offers)\b/]];
 let scores=patterns.map(([g,w,a])=>[g,5*Number(w.test(s))+2*Number(w.test(b))+2*Number(!!a&&a.test(f))]);
 if(l.includes("CATEGORY_PROMOTIONS"))scores.find(x=>x[0]==="Promotions")[1]+=2;
 if(m.listId||m.unsubscribe)scores.find(x=>x[0]==="Newsletters")[1]+=2;
 scores.sort((a,b)=>b[1]-a[1]);const [g,n]=scores[0], margin=n-scores[1][1];
 return {category:n>=2?g:"Other",priority,confidence:n>=5&&margin>=3?"Strong":n>=2?"Review":"Unclear",reason:n>=2?"Matched "+g.toLowerCase()+" signals":"No reliable match; review manually"};
}
export function plan(rows,labels,action){
 const out=new Map();
 for(const m of rows){if(!m.selected)continue;let add=[],remove=[],name="";
 if(action==="label"){if(m.category==="Other")continue;name="Organizer - "+m.category;const l=labels.find(x=>x.type==="user"&&x.name===name);if(l&&m.labels.includes(l.id))continue;if(l)add=[l.id];}
 else if(action==="archive"){if(m.priority==="High"||m.labels.includes("STARRED")||m.labels.includes("IMPORTANT")||!m.labels.includes("INBOX"))continue;remove=["INBOX"];}
 else if(action==="read"){if(!m.labels.includes("UNREAD"))continue;remove=["UNREAD"];}
 else continue;
 const k=JSON.stringify([name,add,remove]);if(!out.has(k))out.set(k,{name,add,remove,ids:[]});out.get(k).ids.push(m.id);
 }return [...out.values()];
}
