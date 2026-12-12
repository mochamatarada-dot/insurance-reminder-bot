<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Insurance Dashboard - MIXI & PAI</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <link href="https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Prompt', sans-serif; background-color: #f8fafc; }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
  </style>
</head>
<body class="text-slate-800 pb-20">

  <!-- Header -->
  <header class="bg-white border-b border-slate-200 sticky top-0 z-30 shadow-sm">
    <div class="max-w-5xl mx-auto px-4 py-3.5 flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2.5">
        <div class="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center font-bold text-lg shadow-sm">
          🛡️
        </div>
        <div>
          <h1 class="text-base sm:text-lg font-bold text-slate-900 leading-tight">เบี้ยประกันชีวิตประจำปี</h1>
          <p class="text-xs text-slate-500">MIXI & PAI (21 กรมธรรม์)</p>
        </div>
      </div>

      <div class="flex items-center gap-2">
        <button onclick="syncFromGitHub()" id="btnSync" class="px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs sm:text-sm font-medium transition flex items-center gap-1.5">
          <span>🔄</span> <span class="hidden sm:inline">ซิงก์ข้อมูล</span>
        </button>
        <button onclick="openSettingsModal()" id="btnConnect" class="px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs sm:text-sm font-medium transition shadow-sm flex items-center gap-1.5">
          <span>⚙️</span> <span id="connectLabel">เชื่อมต่อ GitHub</span>
        </button>
      </div>
    </div>
  </header>

  <main class="max-w-5xl mx-auto px-4 pt-5 space-y-6">

    <!-- Status Banner -->
    <div id="statusBanner" class="hidden rounded-xl p-3.5 text-sm flex items-center justify-between border"></div>

    <!-- Summary Cards -->
    <section class="grid grid-cols-1 sm:grid-cols-3 gap-3.5">
      <div class="bg-white p-4 rounded-2xl border border-slate-200 shadow-sm">
        <div class="text-xs font-medium text-slate-500 mb-1">ยอดเบี้ยประกันรวมทั้งปี</div>
        <div class="text-2xl font-bold text-slate-900" id="totalYearAmount">414,579.10 ฿</div>
        <div class="text-xs text-slate-400 mt-1" id="totalCountText">ทั้งหมด 21 รายการ</div>
      </div>

      <div class="bg-white p-4 rounded-2xl border border-emerald-200 shadow-sm">
        <div class="text-xs font-medium text-emerald-600 mb-1">ชำระแล้ว (Paid)</div>
        <div class="text-2xl font-bold text-emerald-700" id="paidAmount">0.00 ฿</div>
        <div class="text-xs text-emerald-600/80 mt-1" id="paidCountText">0 รายการ</div>
      </div>

      <div class="bg-white p-4 rounded-2xl border border-amber-200 shadow-sm">
        <div class="text-xs font-medium text-amber-600 mb-1">ค้างชำระ (Pending)</div>
        <div class="text-2xl font-bold text-amber-600" id="pendingAmount">0.00 ฿</div>
        <div class="text-xs text-amber-600/80 mt-1" id="pendingCountText">0 รายการ</div>
      </div>
    </section>

    <!-- Chart Section -->
    <section class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-sm font-semibold text-slate-800">📊 สรุปยอดชำระรายเดือน (ม.ค. - ธ.ค.)</h2>
        <span class="text-xs text-slate-400">หน่วย: บาท</span>
      </div>
      <div class="h-52 sm:h-60 w-full">
        <canvas id="monthlyChart"></canvas>
      </div>
    </section>

    <!-- Filter & Search Controls -->
    <section class="space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <!-- Owner Tabs -->
        <div class="flex bg-slate-200/70 p-1 rounded-xl">
          <button onclick="setOwnerFilter('ALL')" id="tab-ALL" class="owner-tab px-3.5 py-1.5 rounded-lg text-xs sm:text-sm font-medium bg-white text-indigo-600 shadow-sm transition">
            ทั้งหมด (21)
          </button>
          <button onclick="setOwnerFilter('MIXI')" id="tab-MIXI" class="owner-tab px-3.5 py-1.5 rounded-lg text-xs sm:text-sm font-medium text-slate-600 hover:text-slate-900 transition">
            MIXI (15)
          </button>
          <button onclick="setOwnerFilter('PAI')" id="tab-PAI" class="owner-tab px-3.5 py-1.5 rounded-lg text-xs sm:text-sm font-medium text-slate-600 hover:text-slate-900 transition">
            PAI (6)
          </button>
        </div>

        <!-- Status Filter -->
        <div class="flex items-center gap-2">
          <select id="statusFilter" onchange="renderDashboard()" class="bg-white border border-slate-200 rounded-xl px-3 py-1.5 text-xs sm:text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-500">
            <option value="ALL">สถานะ: ทั้งหมด</option>
            <option value="pending">⏳ ค้างชำระ (Pending)</option>
            <option value="paid">✅ จ่ายแล้ว (Paid)</option>
          </select>
        </div>
      </div>

      <!-- Policy List -->
      <div id="policyList" class="space-y-2.5"></div>
    </section>
  </main>

  <!-- GitHub Connection Modal -->
  <div id="settingsModal" class="fixed inset-0 bg-slate-900/60 backdrop-blur-xs z-50 hidden flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl max-w-md w-full p-5 sm:p-6 shadow-xl border border-slate-100 space-y-4">
      <div class="flex items-center justify-between">
        <h3 class="text-base sm:text-lg font-bold text-slate-900">🔗 เชื่อมต่อฐานข้อมูล GitHub</h3>
        <button onclick="closeSettingsModal()" class="text-slate-400 hover:text-slate-600 text-xl leading-none">&times;</button>
      </div>

      <p class="text-xs text-slate-500 leading-relaxed">
        กรอกชื่อ Repository และรหัส Personal Access Token (GH_PAT) เพื่อดึงข้อมูลล่าสุดและบันทึกสถานะการจ่ายเงินร่วมกับบอท Telegram แบบเรียลไทม์
      </p>

      <div class="space-y-3">
        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">GitHub Repository (owner/repo)</label>
          <input type="text" id="inputRepo" placeholder="mochamatarada-dot/insurance-reminder-bot"
            class="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
        </div>

        <div>
          <label class="block text-xs font-semibold text-slate-700 mb-1">GitHub Personal Access Token (GH_PAT)</label>
          <input type="password" id="inputToken" placeholder="ghp_xxxxxxxxxxxxxxxxxxxx"
            class="w-full px-3.5 py-2.5 rounded-xl border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
          <div class="flex justify-between items-center mt-1.5">
            <button type="button" onclick="toggleTokenVisibility()" class="text-xs text-indigo-600 hover:underline">
              👁️ แสดง/ซ่อนรหัส
            </button>
            <a href="https://github.com/settings/tokens/new" target="_blank" class="text-xs text-slate-500 hover:text-indigo-600 underline">
              สร้างรหัสใหม่ที่นี่ ↗
            </a>
          </div>
        </div>
      </div>

      <div class="pt-2 flex items-center justify-end gap-2">
        <button onclick="closeSettingsModal()" class="px-4 py-2 rounded-xl text-sm font-medium text-slate-600 hover:bg-slate-100">
          ยกเลิก
        </button>
        <button onclick="saveAndConnect()" id="btnSaveConnect" class="px-4 py-2 rounded-xl text-sm font-medium bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm">
          บันทึกและดึงข้อมูล
        </button>
      </div>
    </div>
  </div>

  <script>
    // ข้อมูลเริ่มต้น (Fallback กรณียังไม่ได้เชื่อมต่อ GitHub)
    const DEFAULT_POLICIES = [
      { id: "MIXI-02", owner: "MIXI", company: "TIP", amount: 4977.11, due_mm_dd: "01-15", status: "paid", paid_date: "2026-01-15", note: "รอบเดือน 1" },
      { id: "MIXI-03", owner: "MIXI", company: "FWD", amount: 3385.00, due_mm_dd: "03-21", status: "paid", paid_date: "2026-03-21", note: "รอบเดือน 3" },
      { id: "MIXI-04", owner: "MIXI", company: "FWD", amount: 3500.00, due_mm_dd: "03-25", status: "paid", paid_date: "2026-03-25", note: "รอบเดือน 3" },
      { id: "MIXI-05", owner: "MIXI", company: "Rabbit", amount: 101342.00, due_mm_dd: "03-29", status: "paid", paid_date: "2026-03-29", note: "รอบเดือน 3" },
      { id: "MIXI-06", owner: "MIXI", company: "AXA", amount: 4784.00, due_mm_dd: "04-07", status: "paid", paid_date: "2026-04-07", note: "รอบเดือน 4" },
      { id: "MIXI-07", owner: "MIXI", company: "FWD", amount: 6878.00, due_mm_dd: "07-14", status: "paid", paid_date: "2026-07-14", note: "รอบเดือน 7" },
      { id: "PAI-01", owner: "PAI", company: "FWD", amount: 8494.00, due_mm_dd: "07-14", status: "paid", paid_date: "2026-07-14", note: "รอบเดือน 7" },
      { id: "MIXI-08", owner: "MIXI", company: "AIA", amount: 23197.00, due_mm_dd: "08-04", status: "paid", paid_date: "2026-08-04", note: "รอบเดือน 8" },
      { id: "PAI-02", owner: "PAI", company: "มอคค่า", amount: 2500.00, due_mm_dd: "11-16", status: "pending", note: "รอบเดือน 11" },
      { id: "PAI-03", owner: "PAI", company: "วิริยะ", amount: 18827.99, due_mm_dd: "11-17", status: "pending", note: "รอบเดือน 11" },
      { id: "MIXI-09", owner: "MIXI", company: "MTL", amount: 4186.00, due_mm_dd: "11-29", status: "pending", note: "รอบเดือน 11" },
      { id: "MIXI-10", owner: "MIXI", company: "MTL", amount: 16308.00, due_mm_dd: "11-29", status: "pending", note: "รอบเดือน 11" },
      { id: "MIXI-01", owner: "MIXI", company: "FWD", amount: 17800.00, due_mm_dd: "12-14", status: "pending", note: "รอบเดือน 1 (ครบกำหนด 14 ธ.ค.)" },
      { id: "MIXI-11", owner: "MIXI", company: "MTL", amount: 52500.00, due_mm_dd: "12-20", status: "pending", note: "รอบเดือน 12" },
      { id: "PAI-04", owner: "PAI", company: "MTL", amount: 50900.00, due_mm_dd: "12-20", status: "pending", note: "รอบเดือน 12" },
      { id: "MIXI-12", owner: "MIXI", company: "AIA", amount: 34500.00, due_mm_dd: "12-21", status: "pending", note: "รอบเดือน 12" },
      { id: "PAI-05", owner: "PAI", company: "AIA", amount: 32000.00, due_mm_dd: "12-21", status: "pending", note: "รอบเดือน 12" },
      { id: "MIXI-13", owner: "MIXI", company: "FWD", amount: 3625.00, due_mm_dd: "12-23", status: "pending", note: "รอบเดือน 12" },
      { id: "MIXI-14", owner: "MIXI", company: "FWD", amount: 3500.00, due_mm_dd: "12-24", status: "pending", note: "รอบเดือน 12" },
      { id: "MIXI-15", owner: "MIXI", company: "FWD", amount: 3375.00, due_mm_dd: "12-25", status: "pending", note: "รอบเดือน 12" },
      { id: "PAI-06", owner: "PAI", company: "ไทยประกัน", amount: 18000.00, due_mm_dd: "12-31", status: "pending", note: "รอบเดือน 12" }
    ];

    let policies = JSON.parse(localStorage.getItem('cached_policies')) || DEFAULT_POLICIES;
    let fileSha = null;
    let currentOwnerFilter = 'ALL';
    let monthlyChartInstance = null;

    const THAI_MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."];

    function formatMoney(num) {
      return Number(num).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function formatThaiDate(mm_dd) {
      const [m, d] = mm_dd.split('-');
      return `${parseInt(d, 10)} ${THAI_MONTHS[parseInt(m, 10) - 1]}`;
    }

    function showBanner(msg, type = 'info') {
      const banner = document.getElementById('statusBanner');
      banner.classList.remove('hidden', 'bg-emerald-50', 'text-emerald-800', 'border-emerald-200', 'bg-rose-50', 'text-rose-800', 'border-rose-200', 'bg-indigo-50', 'text-indigo-800', 'border-indigo-200');
      if (type === 'success') {
        banner.classList.add('bg-emerald-50', 'text-emerald-800', 'border-emerald-200');
      } else if (type === 'error') {
        banner.classList.add('bg-rose-50', 'text-rose-800', 'border-rose-200');
      } else {
        banner.classList.add('bg-indigo-50', 'text-indigo-800', 'border-indigo-200');
      }
      banner.innerHTML = `<span>${msg}</span><button onclick="this.parentElement.classList.add('hidden')" class="font-bold ml-3">&times;</button>`;
    }

    function updateConnectionUI() {
      const repo = localStorage.getItem('gh_repo');
      const token = localStorage.getItem('gh_token');
      const btn = document.getElementById('btnConnect');
      const label = document.getElementById('connectLabel');

      if (repo && token) {
        btn.classList.remove('bg-indigo-600', 'hover:bg-indigo-700');
        btn.classList.add('bg-emerald-600', 'hover:bg-emerald-700');
        label.textContent = 'เชื่อมต่อแล้ว';
      } else {
        btn.classList.remove('bg-emerald-600', 'hover:bg-emerald-700');
        btn.classList.add('bg-indigo-600', 'hover:bg-indigo-700');
        label.textContent = 'เชื่อมต่อ GitHub';
      }
    }

    function openSettingsModal() {
      document.getElementById('inputRepo').value = localStorage.getItem('gh_repo') || 'mochamatarada-dot/insurance-reminder-bot';
      document.getElementById('inputToken').value = localStorage.getItem('gh_token') || '';
      document.getElementById('settingsModal').classList.remove('hidden');
    }

    function closeSettingsModal() {
      document.getElementById('settingsModal').classList.add('hidden');
    }

    function toggleTokenVisibility() {
      const input = document.getElementById('inputToken');
      input.type = input.type === 'password' ? 'text' : 'password';
    }

    async function saveAndConnect() {
      const repo = document.getElementById('inputRepo').value.trim();
      const token = document.getElementById('inputToken').value.trim();

      if (!repo || !token) {
        alert('กรุณากรอกทั้งชื่อ Repository และรหัส GH_PAT ให้ครบถ้วนครับ');
        return;
      }

      localStorage.setItem('gh_repo', repo);
      localStorage.setItem('gh_token', token);
      updateConnectionUI();
      closeSettingsModal();
      await syncFromGitHub();
    }

    // Decode UTF-8 Base64 safely
    function decodeBase64Unicode(str) {
      return decodeURIComponent(atob(str).split('').map(c => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2)).join(''));
    }

    // Encode UTF-8 Base64 safely
    function encodeBase64Unicode(str) {
      return btoa(encodeURIComponent(str).replace(/%([0-9A-F]{2})/g, (match, p1) => String.fromCharCode('0x' + p1)));
    }

    async function syncFromGitHub() {
      const repo = localStorage.getItem('gh_repo');
      const token = localStorage.getItem('gh_token');

      if (!repo || !token) {
        openSettingsModal();
        return;
      }

      const btnSync = document.getElementById('btnSync');
      btnSync.disabled = true;
      btnSync.classList.add('opacity-50');

      try {
        const url = `https://api.github.com/repos/${repo}/contents/policies.json?t=${Date.now()}`;
        const res = await fetch(url, {
          headers: {
            'Authorization': `token ${token}`,
            'Accept': 'application/vnd.github.v3+json'
          }
        });

        if (!res.ok) {
          throw new Error(`HTTP ${res.status}: ตรวจสอบชื่อ Repo หรือรหัส Token อีกครั้ง`);
        }

        const data = await res.json();
        fileSha = data.sha;
        const decodedText = decodeBase64Unicode(data.content.replace(/\n/g, ''));
        policies = JSON.parse(decodedText);
        localStorage.setItem('cached_policies', JSON.stringify(policies));

        renderDashboard();
        showBanner('✅ ซิงก์ข้อมูลล่าสุดจาก GitHub เรียบร้อยแล้ว!', 'success');
      } catch (err) {
        showBanner(`❌ ดึงข้อมูลไม่สำเร็จ: ${err.message}`, 'error');
      } finally {
        btnSync.disabled = false;
        btnSync.classList.remove('opacity-50');
      }
    }

    async function togglePolicyStatus(id) {
      const repo = localStorage.getItem('gh_repo');
      const token = localStorage.getItem('gh_token');

      if (!repo || !token) {
        alert('กรุณากดปุ่ม "เชื่อมต่อ GitHub" มุมขวาบนก่อนบันทึกสถานะครับ');
        openSettingsModal();
        return;
      }

      const idx = policies.findIndex(p => p.id === id);
      if (idx === -1) return;

      const target = policies[idx];
      const nextStatus = target.status === 'paid' ? 'pending' : 'paid';
      const todayStr = new Date().toISOString().split('T')[0];

      // Optimistic UI update
      const backupPolicies = JSON.parse(JSON.stringify(policies));
      policies[idx].status = nextStatus;
      if (nextStatus === 'paid') {
        policies[idx].paid_date = todayStr;
      } else {
        delete policies[idx].paid_date;
      }
      renderDashboard();
      showBanner('⏳ กำลังบันทึกข้อมูลลง GitHub...', 'info');

      try {
        // ดึง sha ล่าสุดก่อนเขียนทับเพื่อป้องกัน conflict
        const getUrl = `https://api.github.com/repos/${repo}/contents/policies.json?t=${Date.now()}`;
        const getRes = await fetch(getUrl, {
          headers: {
            'Authorization': `token ${token}`,
            'Accept': 'application/vnd.github.v3+json'
          }
        });
        if (!getRes.ok) throw new Error('ไม่สามารถตรวจสอบไฟล์ล่าสุดบน GitHub ได้');
        const latestData = await getRes.json();
        fileSha = latestData.sha;

        const updatedJson = JSON.stringify(policies, null, 2);
        const encodedContent = encodeBase64Unicode(updatedJson);

        const putUrl = `https://api.github.com/repos/${repo}/contents/policies.json`;
        const putRes = await fetch(putUrl, {
          method: 'PUT',
          headers: {
            'Authorization': `token ${token}`,
            'Accept': 'application/vnd.github.v3+json',
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            message: `Update ${id} to ${nextStatus} via Web Dashboard`,
            content: encodedContent,
            sha: fileSha
          })
        });

        if (!putRes.ok) throw new Error('บันทึกไฟล์ไม่สำเร็จ');
        const putResult = await putRes.json();
        fileSha = putResult.content.sha;
        localStorage.setItem('cached_policies', JSON.stringify(policies));

        showBanner(`✅ บันทึกสถานะรายการ ${target.owner} - ${target.company} เรียบร้อยแล้ว!`, 'success');
      } catch (err) {
        policies = backupPolicies;
        renderDashboard();
        showBanner(`❌ เกิดข้อผิดพลาด: ${err.message}`, 'error');
      }
    }

    function setOwnerFilter(owner) {
      currentOwnerFilter = owner;
      document.querySelectorAll('.owner-tab').forEach(btn => {
        btn.classList.remove('bg-white', 'text-indigo-600', 'shadow-sm');
        btn.classList.add('text-slate-600');
      });
      const activeBtn = document.getElementById(`tab-${owner}`);
      activeBtn.classList.add('bg-white', 'text-indigo-600', 'shadow-sm');
      activeBtn.classList.remove('text-slate-600');
      renderDashboard();
    }

    function renderDashboard() {
      const statusFilter = document.getElementById('statusFilter').value;

      // Update Tab counts
      const mixiCount = policies.filter(p => p.owner === 'MIXI').length;
      const paiCount = policies.filter(p => p.owner === 'PAI').length;
      document.getElementById('tab-ALL').textContent = `ทั้งหมด (${policies.length})`;
      document.getElementById('tab-MIXI').textContent = `MIXI (${mixiCount})`;
      document.getElementById('tab-PAI').textContent = `PAI (${paiCount})`;

      // Filter by owner for summary cards & chart
      const ownerFiltered = currentOwnerFilter === 'ALL'
        ? policies
        : policies.filter(p => p.owner === currentOwnerFilter);

      let totalSum = 0, paidSum = 0, paidCnt = 0, pendingSum = 0, pendingCnt = 0;
      const monthlyPaid = new Array(12).fill(0);
      const monthlyPending = new Array(12).fill(0);

      ownerFiltered.forEach(p => {
        const amt = Number(p.amount) || 0;
        totalSum += amt;
        const monthIdx = parseInt(p.due_mm_dd.split('-')[0], 10) - 1;

        if (p.status === 'paid') {
          paidSum += amt;
          paidCnt++;
          if (monthIdx >= 0 && monthIdx < 12) monthlyPaid[monthIdx] += amt;
        } else {
          pendingSum += amt;
          pendingCnt++;
          if (monthIdx >= 0 && monthIdx < 12) monthlyPending[monthIdx] += amt;
        }
      });

      document.getElementById('totalYearAmount').textContent = `${formatMoney(totalSum)} ฿`;
      document.getElementById('totalCountText').textContent = `ทั้งหมด ${ownerFiltered.length} รายการ`;
      document.getElementById('paidAmount').textContent = `${formatMoney(paidSum)} ฿`;
      document.getElementById('paidCountText').textContent = `${paidCnt} รายการ`;
      document.getElementById('pendingAmount').textContent = `${formatMoney(pendingSum)} ฿`;
      document.getElementById('pendingCountText').textContent = `${pendingCnt} รายการ`;

      // Render Chart
      renderChart(monthlyPaid, monthlyPending);

      // Filter list by status & sort by calendar date (MM-DD)
      const listFiltered = ownerFiltered
        .filter(p => statusFilter === 'ALL' || p.status === statusFilter)
        .sort((a, b) => a.due_mm_dd.localeCompare(b.due_mm_dd));

      const listContainer = document.getElementById('policyList');
      if (listFiltered.length === 0) {
        listContainer.innerHTML = `<div class="bg-white rounded-2xl p-8 text-center text-slate-400 border border-slate-200 text-sm">ไม่มีรายการในหมวดหมู่นี้</div>`;
        return;
      }

      listContainer.innerHTML = listFiltered.map(p => {
        const isPaid = p.status === 'paid';
        const ownerBadge = p.owner === 'MIXI'
          ? 'bg-indigo-50 text-indigo-700 border-indigo-200'
          : 'bg-purple-50 text-purple-700 border-purple-200';

        return `
          <div class="bg-white p-4 rounded-2xl border ${isPaid ? 'border-slate-200/80 bg-slate-50/50' : 'border-slate-200 shadow-xs'} flex flex-col sm:flex-row sm:items-center justify-between gap-3 transition">
            <div class="space-y-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-lg text-xs font-bold border ${ownerBadge}">${p.owner}</span>
                <span class="font-bold text-slate-900 text-sm sm:text-base">${p.company}</span>
                <span class="text-xs text-slate-400">(${p.id})</span>
                ${isPaid
                  ? `<span class="px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-100 text-emerald-700">✅ จ่ายแล้ว</span>`
                  : `<span class="px-2 py-0.5 rounded-full text-xs font-medium bg-amber-100 text-amber-700">⏳ ค้างชำระ</span>`
                }
              </div>
              <div class="text-xs text-slate-500 flex flex-wrap items-center gap-x-3 gap-y-1">
                <span>📅 ครบกำหนด: <strong class="text-slate-700">${formatThaiDate(p.due_mm_dd)}</strong></span>
                <span>📝 ${p.note || '-'}</span>
                ${isPaid && p.paid_date ? `<span class="text-emerald-600">• บันทึกเมื่อ ${p.paid_date}</span>` : ''}
              </div>
            </div>

            <div class="flex items-center justify-between sm:justify-end gap-3 pt-2 sm:pt-0 border-t sm:border-t-0 border-slate-100">
              <div class="text-left sm:text-right">
                <div class="text-base sm:text-lg font-bold ${isPaid ? 'text-slate-500 line-through' : 'text-slate-900'}">
                  ${formatMoney(p.amount)} ฿
                </div>
              </div>

              <button onclick="togglePolicyStatus('${p.id}')"
                class="px-3.5 py-2 rounded-xl text-xs font-semibold transition shrink-0 ${
                  isPaid
                    ? 'bg-slate-200 hover:bg-slate-300 text-slate-700'
                    : 'bg-emerald-600 hover:bg-emerald-700 text-white shadow-xs'
                }">
                ${isPaid ? '↩️ ยกเลิกจ่าย' : '✅ จ่ายแล้ว'}
              </button>
            </div>
          </div>
        `;
      }).join('');
    }

    function renderChart(paidData, pendingData) {
      const ctx = document.getElementById('monthlyChart').getContext('2d');
      if (monthlyChartInstance) {
        monthlyChartInstance.destroy();
      }
      monthlyChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: THAI_MONTHS,
          datasets: [
            {
              label: 'ชำระแล้ว',
              data: paidData,
              backgroundColor: '#10b981',
              borderRadius: 6
            },
            {
              label: 'ค้างชำระ',
              data: pendingData,
              backgroundColor: '#f59e0b',
              borderRadius: 6
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            x: { stacked: true, grid: { display: false } },
            y: {
              stacked: true,
              ticks: {
                callback: value => value >= 1000 ? (value / 1000) + 'k' : value
              }
            }
          },
          plugins: {
            legend: { position: 'bottom', labels: { boxWidth: 12, font: { family: 'Prompt', size: 12 } } },
            tooltip: {
              callbacks: {
                label: ctx => `${ctx.dataset.label}: ${formatMoney(ctx.raw)} บาท`
              }
            }
          }
        }
      });
    }

    // Initialize
    updateConnectionUI();
    renderDashboard();
    if (localStorage.getItem('gh_repo') && localStorage.getItem('gh_token')) {
      syncFromGitHub();
    }
  </script>
</body>
</html>
