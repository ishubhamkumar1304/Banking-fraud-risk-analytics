"use strict";
const {metrics, channel_summary, monthly_summary} = window.BANKING_DATA;
const get = id => document.getElementById(id);
function el(tag,text,cls){const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x;}
const number = value => value.toLocaleString("en-IN");
const percent = value => (100*value).toFixed(1)+"%";
const tiles=[["Transactions",number(metrics.valid_rows),"Validated records"],["Total transaction value","₹"+number(Math.round(metrics.total_amount)),"Synthetic INR volume"],["Reference review labels",number(metrics.labeled_review),"Known fixture labels"],["Evaluation records",number(metrics.test_rows),"Held-out observations"]];
for(const [label,value,note] of tiles){const t=el("div",undefined,"tile");t.append(el("small",label),el("strong",value),el("small",note));get("kpis").append(t);}
function bar(target,label,value,scale,display){const r=el("div",undefined,"bar-row");const track=el("div",undefined,"track");const fill=el("div",undefined,"fill");fill.style.width=(100*value/scale)+"%";track.append(fill);r.append(el("span",label),track,el("strong",display));target.append(r);}
const max=Math.max(...monthly_summary.map(row=>row.transactions));
for(const row of monthly_summary){bar(get("months"),row.month,row.transactions,max,number(row.transactions));get("month-filter").append(el("option",row.month));}
for(const row of channel_summary){const r=el("div",undefined,"channel");const left=el("div");left.append(el("strong",row.channel),el("small",number(row.transactions)+" transactions"));r.append(left,el("strong","₹"+number(Math.round(row.total_amount))));get("channels").append(r);}
for(const [label,key] of [["Precision","precision"],["Recall","recall"],["F1 score","f1"],["ROC AUC","roc_auc"]])bar(get("model"),label,metrics[key],1,percent(metrics[key]));
for(const [label,key,warning] of [["True negatives","tn",false],["False positives","fp",true],["False negatives","fn",true],["True positives","tp",false]]){const item=el("div",undefined,warning?"warning":"");item.append(el("span",label),el("strong",number(metrics[key])));get("matrix").append(item);}
function render(){const month=get("month-filter").value;const table=get("monthly-table");table.replaceChildren();for(const row of monthly_summary.filter(r=>!month||r.month===month)){const tr=el("tr");for(const v of [row.month,number(row.transactions),number(row.total_amount),number(row.review_labels)])tr.append(el("td",v));table.append(tr);}}
get("month-filter").addEventListener("change",render);render();
