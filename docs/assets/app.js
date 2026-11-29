const $ = (id) => document.getElementById(id);
let allFunds = [];
let statusData = {};
const numberFmt = new Intl.NumberFormat("fa-IR");
function first(row, keys) { for (const k of keys) if (row && row[k] !== undefined && row[k] !== null && row[k] !== "") return row[k]; return null; }
function pretty(value) { if (value === null || value === undefined || value === "") return "—"; if (typeof value === "number") return numberFmt.format(value); return String(value); }
function normalizeFunds(payload) { if (Array.isArray(payload)) return payload; if (payload && Array.isArray(payload.funds)) return payload.funds; return []; }
function setStatus(data) {
  statusData = data || {};
  const ok = data.status === "success";
  $("status-panel").classList.toggle("error", !ok);
  $("status-panel").querySelector(".status-symbol").textContent = ok ? "✓" : "!";
  $("status-title").textContent = ok ? "اتصال فیپیران موفق بود" : (data.status === "never_run" ? "هنوز تست اتصال اجرا نشده است" : "دریافت جدید از فیپیران ناموفق بود");
  $("status-message").textContent = ok ? "آخرین دریافت موفق ثبت شده و اطلاعات زیر از فیپیران آمده است." : (data.error || "هنوز اطلاعاتی از فیپیران دریافت نشده است. پس از اجرای GitHub Actions نتیجه اینجا نمایش داده می‌شود.");
  $("source-status").textContent = ok ? "آخرین دریافت فیپیران موفق" : "در انتظار اتصال فیپیران";
  $("updated-at").textContent = data.updated_at ? new Date(data.updated_at).toLocaleString("fa-IR") : "بدون سابقه";
  $("last-date").textContent = data.updated_at ? new Date(data.updated_at).toLocaleDateString("fa-IR") : "—";
}
function renderGroups() {
  const groups = [...new Set(allFunds.map(x => first(x, ["FundTypeName","fundTypeName","TypeName","type_name","FundType"])).filter(Boolean).map(String))].sort((a,b)=>a.localeCompare(b,"fa"));
  $("group-filter").innerHTML = '<option value="">همه گروه‌ها</option>' + groups.map(g=>'<option value="'+escapeHtml(g)+'">'+escapeHtml(g)+'</option>').join("");
  $("group-count").textContent = numberFmt.format(groups.length);
}
function escapeHtml(v) { return String(v).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function render() {
  const q = $("search-input").value.trim().toLocaleLowerCase("fa");
  const group = $("group-filter").value;
  const sort = $("sort-select").value;
  let rows = allFunds.filter(row => {
    const name = String(first(row,["FundName","fundName","Name","name","Symbol","symbol"]) || "");
    const symbol = String(first(row,["Symbol","symbol","Ticker","ticker"]) || "");
    const type = String(first(row,["FundTypeName","fundTypeName","TypeName","type_name","FundType"]) || "");
    return (!q || (name+" "+symbol).toLocaleLowerCase("fa").includes(q)) && (!group || type === group);
  });
  if (sort === "name") rows.sort((a,b)=>String(first(a,["FundName","fundName","Name","name"])||"").localeCompare(String(first(b,["FundName","fundName","Name","name"])||""),"fa"));
  $("fund-rows").innerHTML = rows.length ? rows.map((r,i) => {
    const name = first(r,["FundName","fundName","Name","name","Symbol","symbol"]) || "بدون نام";
    const type = first(r,["FundTypeName","fundTypeName","TypeName","type_name","FundType"]);
    const manager = first(r,["Manager","manager","FundManager","fundManager","ManagerName"]);
    const size = first(r,["NetAsset","netAsset","Size","size","TotalNetAsset","totalNetAsset","NetAssetValue"]);
    const ret = first(r,["AnnualEfficiency","annualEfficiency","OneYearReturn","oneYearReturn","YearlyReturn"]);
    return '<tr><td class="fund-name">'+escapeHtml(name)+'</td><td>'+escapeHtml(pretty(type))+'</td><td>'+escapeHtml(pretty(manager))+'</td><td>'+escapeHtml(pretty(size))+'</td><td>'+escapeHtml(ret === null ? "—" : pretty(ret)+"٪")+'</td><td><button class="detail-btn" data-index="'+i+'">مشاهده</button></td></tr>';
  }).join("") : '<tr><td colspan="6" class="empty">صندوقی مطابق جست‌وجوی شما پیدا نشد.</td></tr>';
  $("result-count").textContent = numberFmt.format(rows.length) + " صندوق";
  $("fund-rows").querySelectorAll("button[data-index]").forEach(btn => btn.addEventListener("click",()=>showDetails(rows[Number(btn.dataset.index)])));
}
function showDetails(row) {
  const name = first(row,["FundName","fundName","Name","name","Symbol","symbol"]) || "جزئیات صندوق";
  $("dialog-title").textContent = name;
  const entries = Object.entries(row).filter(([,v])=>v!==null && v!=="" && v!==undefined).slice(0,80);
  $("dialog-body").innerHTML = '<div class="detail-grid">'+entries.map(([k,v])=>'<div class="detail-item"><small>'+escapeHtml(k)+'</small><b>'+escapeHtml(pretty(v))+'</b></div>').join("")+'</div>';
  $("detail-dialog").showModal();
}
async function loadData() {
  $("status-title").textContent = "در حال بارگذاری داده‌ها";
  $("status-message").textContent = "در حال خواندن آخرین نتیجه ذخیره‌شده در GitHub Pages…";
  try {
    const response = await fetch("./data/funds.json?ts="+Date.now(), {cache:"no-store"});
    if (!response.ok) throw new Error("تعذر دریافت فایل داده: HTTP "+response.status);
    const data = await response.json();
    setStatus(data);
    allFunds = normalizeFunds(data);
    $("fund-count").textContent = numberFmt.format(allFunds.length);
    renderGroups();
    render();
  } catch (e) {
    setStatus({status:"error",error:e.message});
    $("fund-count").textContent = "—";
    $("group-count").textContent = "—";
    $("fund-rows").innerHTML = '<tr><td colspan="6" class="empty">فایل داده هنوز در دسترس نیست.</td></tr>';
  }
}
$("search-input").addEventListener("input",render);
$("group-filter").addEventListener("change",render);
$("sort-select").addEventListener("change",render);
$("refresh-btn").addEventListener("click",loadData);
$("close-dialog").addEventListener("click",()=>$("detail-dialog").close());
$("detail-dialog").addEventListener("click",e=>{if(e.target===$("detail-dialog")) $("detail-dialog").close();});
loadData();