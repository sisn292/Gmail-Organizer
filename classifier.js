export const groups=["Jobs & careers","University","Bills & receipts","Shopping & delivery","Work & customers","Personal","Newsletters & promotions","Other"];
export function classify(m,rules=[]){
 const s=String(m.subject||"").toLowerCase(), f=String(m.from||"").toLowerCase(), b=String(m.snippet||"").toLowerCase();
 const priority=/\b(urgent|action required|deadline|overdue|interview invitation|payment due|security alert|final notice)\b/.test(s+" "+b)||(m.labels||[]).includes("STARRED")?"High":"Normal";
 for(const r of rules)if(r.term&&(s+" "+f+" "+b).includes(r.term.toLowerCase()))return {category:r.category,priority,reason:"Custom rule"};
 const tests=[
 ["Jobs & careers",/\b(interview|job application|recruiter|recruitment|internship|vacancy|job offer|career opportunity|application status)\b/,/\b(careers|recruitment)\b/],
 ["University",/\b(assignment|lecture|tutorial|enrolment|enrollment|university|semester|exam results|course announcement)\b/,/(\.edu\b|\.ac\.nz\b)/],
 ["Bills & receipts",/\b(invoice|receipt|payment due|tax return|bill due|overdue payment|payment confirmation)\b/,/\b(billing|accounts payable)\b/],
 ["Shopping & delivery",/\b(order confirmation|tracking number|out for delivery|parcel|shipment|shipped|delivery update|order dispatched)\b/,/\b(courier|tracking)\b/],
 ["Work & customers",/\b(customer enquiry|customer inquiry|quotation|purchase order|support ticket|project update|meeting agenda|complaint|technical support)\b/,/\b(support|sales)\b/],
 ["Newsletters & promotions",/\b(newsletter|unsubscribe|special offer|sale ends|discount code|limited time offer|weekly digest)\b/,/\b(newsletter|marketing)\b/],
 ["Personal",/\b(happy birthday|family dinner|catch up|dinner plans|see you soon)\b/,null]];
 let best=0,category="Other";for(const [g,w,a] of tests){const score=4*Number(w.test(s))+2*Number(w.test(b))+2*Number(!!a&&a.test(f));if(score>best){best=score;category=g;}}
 if(!best&&(m.labels||[]).includes("CATEGORY_PROMOTIONS")){category="Newsletters & promotions";best=1;}
 return {category,priority,reason:best?"Keyword / sender match":"No strong match"};
}
export function plan(rows,labels){const out=new Map();for(const m of rows){if(!m.selected||m.category==="Other")continue;const name="Organizer - "+m.category;const l=labels.find(x=>x.type==="user"&&x.name===name);if(l&&m.labels.includes(l.id))continue;if(!out.has(name))out.set(name,[]);out.get(name).push(m.id);}return [...out].map(([name,ids])=>({name,ids}));}
