const money = value => new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",maximumFractionDigits:2}).format(Number(value||0));
const $ = id => document.getElementById(id);
let pendingEntry = null;
let recognition = null;

function speak(text) {
  if (!("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = "en-IN";
  window.speechSynthesis.speak(utterance);
}
function toast(message) {
  const node = $("toast"); node.textContent = message; node.classList.add("show");
  setTimeout(() => node.classList.remove("show"), 2800);
}
function setStatus(message) { $("voiceStatus").textContent = message; }
function initRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    $("micButton").disabled = true;
    $("micButton").classList.add("disabled");
    setStatus("Voice recognition is not supported in this browser. Please use manual entry.");
    return;
  }
  recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  recognition.onstart = () => setStatus("Listening... Please speak clearly.");
  recognition.onerror = event => setStatus("Microphone issue ("+event.error+"). Please type your entry instead.");
  recognition.onend = () => $("micButton").classList.remove("recording");
  recognition.onresult = event => {
    const transcript = event.results[0][0].transcript;
    $("utterance").value = transcript;
    setStatus("Heard: " + transcript);
    parseText(transcript);
  };
}
async function parseText(text) {
  if (!text.trim()) return toast("Please enter a transaction first.");
  const response = await fetch("/api/parse",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text})});
  const data = await response.json();
  if (!data.ok) {
    toast(data.error || "Could not understand the entry.");
    return;
  }
  pendingEntry = data;
  $("reviewCustomer").value = data.customer || "";
  $("reviewItem").value = data.item || "";
  $("reviewAmount").value = data.amount || "";
  $("reviewType").value = data.type || "credit";
  $("reviewText").textContent = data.spoken_summary;
  $("reviewBox").classList.remove("hidden");
  speak(data.spoken_summary + " Kya yeh sahi hai?");
}
async function saveEntry() {
  const payload = {
    customer: $("reviewCustomer").value.trim(),
    item: $("reviewItem").value.trim(),
    amount: $("reviewAmount").value,
    type: $("reviewType").value,
    quantity: pendingEntry ? pendingEntry.quantity : null
  };
  const response = await fetch("/api/transactions",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const data = await response.json();
  if (!response.ok) return toast(data.error || "Could not save transaction.");
  $("reviewBox").classList.add("hidden"); $("utterance").value = ""; pendingEntry = null;
  const message = data.type === "credit"
    ? `${data.customer} ka naya balance ${money(data.balance)} hai. Entry save ho gayi.`
    : "Transaction save ho gaya.";
  speak(message); toast("Transaction saved successfully.");
  loadDashboard();
}
async function loadDashboard() {
  const [dashResponse, txResponse] = await Promise.all([fetch("/api/dashboard"),fetch("/api/transactions")]);
  const d = await dashResponse.json(), tx = await txResponse.json();
  $("todayLabel").textContent = new Date().toLocaleDateString("en-IN",{day:"numeric",month:"short",year:"numeric"});
  $("totalSales").textContent = money(d.total_sales); $("creditSales").textContent = money(d.credit_sales);
  $("payments").textContent = money(d.payments_received); $("outstanding").textContent = money(d.outstanding);
  const rows = tx.transactions.filter(t=>!t.reversed).slice(0,8);
  $("recentRows").innerHTML = rows.length ? rows.map(t=>`<tr><td>${escapeHtml(t.customer)}</td><td>${escapeHtml(t.item||t.note||"—")}</td><td><span class="type ${t.type}">${t.type}</span></td><td>${money(t.amount)}</td><td>${new Date(t.created_at).toLocaleDateString("en-IN")}</td><td><span class="saved">Saved</span></td></tr>`).join("") : '<tr><td colspan="6" class="empty">No transactions yet. Add your first entry above.</td></tr>';
}
function escapeHtml(value) { return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
$("micButton").addEventListener("click",()=>{ if(recognition){ $("micButton").classList.add("recording"); recognition.start(); }});
$("parseButton").addEventListener("click",()=>parseText($("utterance").value));
$("confirmButton").addEventListener("click",saveEntry);
$("cancelButton").addEventListener("click",()=>{ $("reviewBox").classList.add("hidden"); pendingEntry=null; toast("Entry cancelled. Nothing was saved."); });
initRecognition(); loadDashboard();
