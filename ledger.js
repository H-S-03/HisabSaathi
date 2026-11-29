const $ = id => document.getElementById(id);
const money = value => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Number(value||0));
function toast(message){const el=$("toast");el.textContent=message;el.classList.add("show");setTimeout(()=>el.classList.remove("show"),2500);}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function searchCustomer(){
 const name=$("customerSearch").value.trim(); if(!name)return toast("Enter a customer name.");
 const response=await fetch("/api/ledger/"+encodeURIComponent(name)); const data=await response.json();
 $("customerResult").innerHTML=`<div class="balance-banner"><div><small>Outstanding balance</small><strong>${money(data.balance)}</strong></div><b>${escapeHtml(data.customer)}</b></div>`+
 (data.transactions.length?`<div class="table-wrap"><table><thead><tr><th>Date</th><th>Description</th><th>Type</th><th>Amount</th><th>Status</th></tr></thead><tbody>${data.transactions.map(t=>`<tr><td>${new Date(t.created_at).toLocaleString("en-IN")}</td><td>${escapeHtml(t.item||"—")}</td><td>${t.type}</td><td>${money(t.amount)}</td><td>${t.reversed?"Reversed":"Active"}</td></tr>`).join("")}</tbody></table></div>`:"<p class='muted'>No transactions found for this customer.</p>");
}
async function loadAll(){
 const response=await fetch("/api/transactions");const data=await response.json();
 $("allRows").innerHTML=data.transactions.length?data.transactions.map(t=>`<tr><td>${escapeHtml(t.customer)}</td><td>${escapeHtml(t.item||"—")}</td><td><span class="type ${t.type}">${t.type}</span></td><td>${money(t.amount)}</td><td>${new Date(t.created_at).toLocaleDateString("en-IN")}</td><td>${t.reversed?"Reversed":`<button class="small-button" onclick="undoTransaction(${t.id})">Undo</button>`}</td></tr>`).join(""):"<tr><td colspan='6' class='empty'>No transactions recorded yet.</td></tr>";
}
async function undoTransaction(id){
 if(!confirm("Reverse this transaction? The original record will be retained."))return;
 const response=await fetch(`/api/transactions/${id}/undo`,{method:"POST"});const data=await response.json();
 toast(data.message||data.error);loadAll();
}
$("searchCustomer").addEventListener("click",searchCustomer);
$("customerSearch").addEventListener("keydown",e=>{if(e.key==="Enter")searchCustomer();});
loadAll();
