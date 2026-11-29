function switchTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('nav button').forEach(el => {
        el.className = "px-4 py-2 text-sm font-medium rounded-lg text-zinc-400 hover:text-zinc-200 transition";
    });
    document.getElementById(`tab-${tabId}`).classList.add('active');
    document.getElementById(`btn-${tabId}`).className = "px-4 py-2 text-sm font-medium rounded-lg bg-zinc-800 text-zinc-100 transition";

    if (tabId === 'telemetry') loadTelemetry();
    if (tabId === 'kanban') loadKanban();
    if (tabId === 'study') loadStudy();
    if (tabId === 'schedule') loadSchedule();
}

async function loadTelemetry() {
    try {
        const res = await fetch('/api/ops/telemetry');
        const data = await res.json();
        document.getElementById('stat-ram').innerText = `${data.ram_percent}%`;
        document.getElementById('stat-disk').innerText = `${data.disk_percent}%`;
        const omn = document.getElementById('stat-omniroute');
        if (data.omniroute_status) {
            omn.innerText = 'ONLINE';
            omn.className = 'text-3xl font-bold mt-2 text-emerald-400';
        } else {
            omn.innerText = 'OFFLINE';
            omn.className = 'text-3xl font-bold mt-2 text-rose-500';
        }
        document.getElementById('stat-repos').innerText = data.projects.length;

        const logsEl = document.getElementById('telemetry-logs');
        if (data.subagent_events_tail && data.subagent_events_tail.length > 0) {
            logsEl.innerHTML = data.subagent_events_tail.map(ev => `<div>${JSON.stringify(ev)}</div>`).join('');
        } else {
            logsEl.innerHTML = '<div class="text-zinc-500">No subagent events recorded yet.</div>';
        }
    } catch (e) {
        console.error(e);
    }
}

async function loadKanban() {
    try {
        const res = await fetch('/api/content');
        const items = await res.json();
        const stages = ['idea', 'scripting', 'production', 'scheduled', 'published'];
        const board = document.getElementById('kanban-board');
        board.innerHTML = stages.map(stage => {
            const colItems = items.filter(i => i.stage === stage);
            return `
                <div class="glass p-4 rounded-2xl flex flex-col space-y-3 min-h-[400px]">
                    <div class="flex justify-between items-center pb-2 border-b border-zinc-800">
                        <span class="text-xs font-bold uppercase tracking-wider text-zinc-400">${stage}</span>
                        <span class="px-2 py-0.5 bg-zinc-800 rounded-full text-xs text-zinc-300">${colItems.length}</span>
                    </div>
                    <div class="flex-1 space-y-3">
                        ${colItems.map(item => `
                            <div class="bg-zinc-900/90 border border-zinc-800 p-3 rounded-xl space-y-2">
                                <div class="text-xs text-emerald-400 font-medium">${item.channel}</div>
                                <div class="text-sm font-semibold text-zinc-100">${item.title}</div>
                                ${item.notes ? `<div class="text-xs text-zinc-400">${item.notes}</div>` : ''}
                                <div class="flex justify-between items-center pt-2">
                                    <select onchange="updateStage(${item.id}, this.value)" class="bg-zinc-800 text-xs text-zinc-300 rounded px-2 py-1 border border-zinc-700">
                                        ${stages.map(s => `<option value="${s}" ${s === stage ? 'selected' : ''}>${s}</option>`).join('')}
                                    </select>
                                    <button onclick="deleteContent(${item.id})" class="text-zinc-500 hover:text-rose-400 text-xs"><i class="fa-solid fa-trash"></i></button>
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
            `;
        }).join('');
    } catch (e) {
        console.error(e);
    }
}

async function updateStage(id, newStage) {
    await fetch(`/api/content/${id}`, {
        method: 'PATCH',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({stage: newStage})
    });
    loadKanban();
}

async function deleteContent(id) {
    await fetch(`/api/content/${id}`, {method: 'DELETE'});
    loadKanban();
}

async function loadStudy() {
    try {
        const res = await fetch('/api/study');
        const items = await res.json();
        const studyList = document.getElementById('study-list');
        studyList.innerHTML = items.map(item => `
            <div class="glass p-5 rounded-2xl space-y-4">
                <div class="flex justify-between items-start">
                    <div>
                        <span class="text-xs px-2 py-1 bg-blue-500/10 text-blue-400 border border-blue-500/20 rounded-md font-medium">${item.subject}</span>
                        <h3 class="text-lg font-bold text-zinc-100 mt-2">${item.topic}</h3>
                    </div>
                    <span class="text-xs px-2 py-1 bg-zinc-800 text-zinc-300 rounded font-mono">${item.status}</span>
                </div>
                <div class="space-y-1">
                    <div class="flex justify-between text-xs text-zinc-400">
                        <span>Progress</span>
                        <span>${item.progress_pct}%</span>
                    </div>
                    <div class="w-full bg-zinc-900 rounded-full h-2 border border-zinc-800">
                        <div class="bg-blue-600 h-2 rounded-full" style="width: ${item.progress_pct}%"></div>
                    </div>
                </div>
                <div class="flex justify-between items-center pt-2">
                    <div class="space-x-2">
                        <button onclick="updateStudyProgress(${item.id}, ${Math.min(100, item.progress_pct + 10)})" class="px-3 py-1 bg-zinc-800 hover:bg-zinc-700 text-xs rounded">+10%</button>
                        <button onclick="updateStudyProgress(${item.id}, 100)" class="px-3 py-1 bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 text-xs rounded">Complete</button>
                    </div>
                    <button onclick="deleteStudy(${item.id})" class="text-zinc-500 hover:text-rose-400 text-xs"><i class="fa-solid fa-trash"></i></button>
                </div>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
    }
}

async function updateStudyProgress(id, pct) {
    const status = pct === 100 ? 'completed' : (pct > 0 ? 'in_progress' : 'todo');
    await fetch(`/api/study/${id}`, {
        method: 'PATCH',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({progress_pct: pct, status})
    });
    loadStudy();
}

async function deleteStudy(id) {
    await fetch(`/api/study/${id}`, {method: 'DELETE'});
    loadStudy();
}

async function loadSchedule() {
    try {
        const res = await fetch('/api/schedule');
        const blocks = await res.json();
        const container = document.getElementById('schedule-container');
        container.innerHTML = blocks.map(b => `
            <div class="flex items-center justify-between p-4 bg-zinc-900/90 border border-zinc-800 rounded-xl">
                <div class="flex items-center space-x-4">
                    <div class="font-mono text-xs text-zinc-400 bg-zinc-950 px-3 py-2 rounded border border-zinc-800">${b.start_time} - ${b.end_time}</div>
                    <div>
                        <div class="text-sm font-bold text-zinc-100 flex items-center space-x-2">
                            <span>${b.title}</span>
                            ${b.is_locked ? '<i class="fa-solid fa-lock text-xs text-amber-400" title="Locked"></i>' : ''}
                        </div>
                        <span class="text-xs px-2 py-0.5 bg-zinc-800 text-zinc-400 rounded">${b.category}</span>
                    </div>
                </div>
                <div class="flex items-center space-x-3">
                    <button onclick="toggleLock(${b.id}, ${!b.is_locked})" class="text-xs text-zinc-400 hover:text-zinc-200">
                        <i class="fa-solid ${b.is_locked ? 'fa-lock text-amber-400' : 'fa-lock-open'}"></i>
                    </button>
                    <button onclick="deleteSchedule(${b.id})" class="text-zinc-500 hover:text-rose-400 text-xs"><i class="fa-solid fa-trash"></i></button>
                </div>
            </div>
        `).join('');
    } catch (e) {
        console.error(e);
    }
}

async function toggleLock(id, locked) {
    await fetch(`/api/schedule/${id}`, {
        method: 'PATCH',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({is_locked: locked})
    });
    loadSchedule();
}

async function deleteSchedule(id) {
    await fetch(`/api/schedule/${id}`, {method: 'DELETE'});
    loadSchedule();
}

async function repackSchedule() {
    await fetch('/api/schedule/repack', {method: 'POST'});
    loadSchedule();
}

function openContentModal() { document.getElementById('content-modal').classList.remove('hidden'); document.getElementById('content-modal').classList.add('flex'); }
function openStudyModal() { document.getElementById('study-modal').classList.remove('hidden'); document.getElementById('study-modal').classList.add('flex'); }
function openScheduleModal() { document.getElementById('schedule-modal').classList.remove('hidden'); document.getElementById('schedule-modal').classList.add('flex'); }
function closeModals() { document.querySelectorAll('.fixed').forEach(el => { el.classList.add('hidden'); el.classList.remove('flex'); }); }

function saveContentItem() {
    const title = document.getElementById('c-title').value;
    const channel = document.getElementById('c-channel').value;
    const stage = document.getElementById('c-stage').value;
    const notes = document.getElementById('c-notes').value;
    if (!title) return alert('Title required');
    fetch('/api/content', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({title, channel, stage, notes})
    }).then(() => {
        document.getElementById('c-title').value = '';
        document.getElementById('c-notes').value = '';
        closeModals();
        loadKanban();
    });
}

function saveStudyItem() {
    const subject = document.getElementById('s-subject').value;
    const topic = document.getElementById('s-topic').value;
    const status = document.getElementById('s-status').value;
    const progress_pct = parseInt(document.getElementById('s-progress').value) || 0;
    if (!topic) return alert('Topic required');
    fetch('/api/study', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({subject, topic, status, progress_pct})
    }).then(() => {
        document.getElementById('s-topic').value = '';
        document.getElementById('s-progress').value = '0';
        closeModals();
        loadStudy();
    });
}

function saveScheduleBlock() {
    const title = document.getElementById('sch-title').value;
    const start_time = document.getElementById('sch-start').value;
    const end_time = document.getElementById('sch-end').value;
    const category = document.getElementById('sch-cat').value;
    const is_locked = document.getElementById('sch-locked').checked;
    if (!title || !start_time || !end_time) return alert('Fill all fields');
    fetch('/api/schedule', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({title, start_time, end_time, category, is_locked, day_date: new Date().toISOString().split('T')[0]})
    }).then(() => {
        document.getElementById('sch-title').value = '';
        document.getElementById('sch-start').value = '';
        document.getElementById('sch-end').value = '';
        closeModals();
        loadSchedule();
    });
}

// Initial load
loadTelemetry();
