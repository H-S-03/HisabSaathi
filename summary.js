const money = value => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Number(value||0));
async function loadSummary(){
 const response=await fetch("/api/dashboard");const d=await response.json();
 document.getElementById("summaryDate").textContent=new Date().toLocaleDateString("en-IN",{day:"numeric",month:"short",year:"numeric"});
 document.getElementById("sSales").textContent=money(d.total_sales);
 document.getElementById("sCash").textContent=money(d.cash_sales);
 document.getElementById("sCredit").textContent=money(d.credit_sales);
 document.getElementById("sPayments").textContent=money(d.payments_received);
 document.getElementById("sExpenses").textContent=money(d.expenses);
 document.getElementById("sOutstanding").textContent=money(d.outstanding);
 document.getElementById("txCount").textContent=`${d.transaction_count} confirmed transaction(s) recorded today.`;
}
loadSummary();
