const themeToggle = document.getElementById('themeToggle');
const themeIcon = themeToggle.querySelector('i');

function setTheme(theme) {
    if (theme === 'light') {
        document.body.classList.add('light-theme');
        themeToggle.innerHTML = '<i data-lucide="moon"></i>';
    } else {
        document.body.classList.remove('light-theme');
        themeToggle.innerHTML = '<i data-lucide="sun"></i>';
    }
    lucide.createIcons();
    localStorage.setItem('trinity-theme', theme);
}

themeToggle.addEventListener('click', () => {
    const isLight = document.body.classList.contains('light-theme');
    setTheme(isLight ? 'dark' : 'light');
});

// Init theme
const savedTheme = localStorage.getItem('trinity-theme') || 'dark';
setTheme(savedTheme);

const elements = {
    runBtn: document.getElementById('runBtn'),
    taskInput: document.getElementById('taskInput'),
    planOnly: document.getElementById('planOnly'),
    terminalBody: document.getElementById('terminalOutput'),
    verifiedPane: document.getElementById('verifiedPane'),
    rawPane: document.getElementById('rawPane'),
    terminalTabs: document.getElementById('terminalTabs'),
    timer: document.getElementById('execution-timer'),
    logs: document.getElementById('systemLogs'),
    costDisplay: document.getElementById('costDisplay'),
    jsonInput: document.getElementById('jsonInput'),
    executeJsonBtn: document.getElementById('executeJsonBtn'),
};

// ── TAB LOGIC ──
function switchTerminalTab(tabId) {
    const tabs = document.querySelectorAll('.t-tab');
    const panes = document.querySelectorAll('.tab-pane');
    
    tabs.forEach(t => t.classList.remove('active'));
    panes.forEach(p => p.classList.remove('active'));
    
    const activeTab = document.querySelector(`[data-tab="${tabId}"]`);
    if (activeTab) activeTab.classList.add('active');
    
    if (tabId === 'terminal') elements.terminalBody.classList.add('active');
    if (tabId === 'steps') document.getElementById('stepsPane').classList.add('active');
    if (tabId === 'verified') elements.verifiedPane.classList.add('active');
    if (tabId === 'raw') elements.rawPane.classList.add('active');
}

elements.terminalTabs.addEventListener('click', (e) => {
    const tabBtn = e.target.closest('.t-tab');
    if (tabBtn) switchTerminalTab(tabBtn.dataset.tab);
});

function updateTerminal(data) {
    // ── STEP 1: POPULATE EXECUTION PLAN ──
    elements.terminalBody.innerHTML = '';
    const prePlan = document.createElement('pre');
    prePlan.className = 'json-content';
    prePlan.textContent = JSON.stringify(data.plan || data, null, 2);
    elements.terminalBody.appendChild(prePlan);

    // ── STEP 2: POPULATE EXECUTION STEPS TABLE ──
    const tableBody = document.getElementById('stepsTableBody');
    if (tableBody) {
        tableBody.innerHTML = '';
        const steps = data.plan?.steps || [];
        const results = data.results || [];
        
        steps.forEach((step) => {
            const result = results.find(r => r.step === step.step) || {};
            const hasOutput = result.output || result.result || result.data;
            const row = document.createElement('tr');
            row.innerHTML = `
                <td><div class="step-num">${step.step}</div></td>
                <td><span class="tool-name">${step.tool}.${step.action}()</span></td>
                <td><span class="status-tag ${hasOutput ? 'success' : 'pending'}">${hasOutput ? 'SUCCESS' : 'PENDING'}</span></td>
                <td>${JSON.stringify(hasOutput || step.params).substring(0, 100)}...</td>
            `;
            tableBody.appendChild(row);
        });
    }

    // ── STEP 3: POPULATE VERIFIED OUTPUT + IMAGE DETECTION ──
    elements.verifiedPane.innerHTML = '';
    
    // IMAGE DETECTION: Scan results for URLs
    const results = data.results || [];
    const imageObject = results.find(r => {
        const out = r.output || r.result || {};
        const url = out.url || out.hdurl || "";
        return typeof url === 'string' && (url.includes('nasa.gov') || url.match(/\.(jpg|png|gif|jpeg|webp)/i));
    });

    if (imageObject) {
        const out = imageObject.output || imageObject.result;
        const url = out.url || out.hdurl;
        const imgCard = document.createElement('div');
        imgCard.className = 'result-image-box glass';
        imgCard.innerHTML = `
            <p class="img-label"><i data-lucide="image"></i> VISUAL DATA UPLINK [${imageObject.tool}]</p>
            <img src="${url}" alt="Agent Visualization" class="futuristic-img" onerror="this.src='https://via.placeholder.com/800x450?text=IMAGE+UPLINK+FAILURE'">
            <p class="img-caption">${out.title || out.explanation || 'Visual asset captured from execution sequence.'}</p>
        `;
        elements.verifiedPane.appendChild(imgCard);
    }

    const preVerified = document.createElement('pre');
    preVerified.className = 'json-content';
    preVerified.textContent = JSON.stringify(data.verified_output || { note: "No verification data" }, null, 2);
    elements.verifiedPane.appendChild(preVerified);

    // ── STEP 4: POPULATE RAW JSON ──
    elements.rawPane.innerHTML = '';
    const preRaw = document.createElement('pre');
    preRaw.className = 'json-content';
    preRaw.textContent = JSON.stringify(data, null, 2);
    elements.rawPane.appendChild(preRaw);
    
    // ── STEP 5: STATUS & AUTO-SWITCH ──
    if (data.cost) elements.costDisplay.textContent = `$${parseFloat(data.cost).toFixed(6)}`;
    if (data.cached) addLog("⚡ Sequence retrieved from local CACHE. Latency bypassed.");

    if (imageObject) {
         lucide.createIcons();
         switchTerminalTab('verified');
    } else if (data.results) {
         switchTerminalTab('steps');
    } else if (data.verified_output) {
         switchTerminalTab('verified');
    }
}

const nodes = {
    user: document.getElementById('node-user'),
    planner: document.getElementById('node-planner'),
    executor: document.getElementById('node-executor'),
    verifier: document.getElementById('node-verifier'),
    output: document.getElementById('node-output'),
};

const stats = {
    planner: document.getElementById('planner-tasks'),
    executor: document.getElementById('executor-tasks'),
    verifier: document.getElementById('verifier-tasks'),
};

function addLog(message) {
    const log = document.createElement('div');
    log.className = 'log-entry';
    log.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    elements.logs.prepend(log);
}

function setNodeState(nodeKey, state) {
    const node = nodes[nodeKey];
    if (!node) return;
    
    // Clear states
    node.classList.remove('active', 'waiting');
    
    if (state === 'active') {
        node.classList.add('active');
        node.querySelector('.node-status').textContent = 'PROCESSING...';
    } else if (state === 'waiting') {
        node.classList.add('waiting');
    } else if (state === 'done') {
        node.querySelector('.node-status').textContent = 'COMPLETE';
    } else {
         node.querySelector('.node-status').textContent = 'IDLE';
    }
}

async function runFullPipeline() {
    const task = elements.taskInput.value.trim();
    if (!task) return alert("System requires instructions.");

    // Sequence Reset
    elements.runBtn.disabled = true;
    elements.terminalBody.innerHTML = '<span class="placeholder-text">// Initializing Trinity sequence...</span>';
    document.getElementById('stepsTableBody').innerHTML = '<tr><td colspan="4" style="text-align:center; padding: 20px;">INITIALIZING AGENT SEQUENCE...</td></tr>';
    addLog("Trinity sequence start.");
    
    const startTime = Date.now();
    const timerInterval = setInterval(() => { elements.timer.textContent = `${Date.now() - startTime}ms`; }, 50);

    try {
        // ── STEP 1: PLANNER ──
        setNodeState('user', 'done');
        setNodeState('planner', 'active');
        addLog("Planner activated.");
        
        const planResp = await fetch('/agent/planner', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task })
        });
        const planData = await planResp.json();
        const plan = planData.output;
        
        setNodeState('planner', 'done');
        updateTerminal({ plan: plan }); // Populate initial plan
        switchTerminalTab('steps');
        addLog("Plan structured.");

        // ── STEP 2: EXECUTOR ──
        setNodeState('executor', 'active');
        addLog("Executor activated.");
        
        const execResp = await fetch('/agent/executor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ steps: plan.steps })
        });
        const execData = await execResp.json();
        const results = execData.output;

        setNodeState('executor', 'done');
        updateTerminal({ plan: plan, results: results });
        addLog("Execution complete.");

        // Detect and display image result (e.g. NASA)
        const imageResult = results.find(r => r.result?.url && (r.result.url.includes('nasa.gov') || r.result.url.match(/\.(jpg|png|gif)/)));
        if (imageResult) {
             const imgHtml = `
                <div class="result-image-box glass">
                     <p class="img-label"><i data-lucide="image"></i> VISUAL DATA UPLINK</p>
                     <img src="${imageResult.result.url}" alt="NASA Visual" class="futuristic-img">
                </div>
             `;
             elements.verifiedPane.innerHTML = imgHtml;
             lucide.createIcons();
             switchTerminalTab('verified');
        }

        // ── STEP 3: VERIFIER ──
        setNodeState('verifier', 'active');
        addLog("Verifier activated.");
        
        const verifResp = await fetch('/agent/verifier', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task: task }) // Using dummy verifier for now
        });
        const verifData = await verifResp.json();
        
        setNodeState('verifier', 'done');
        updateTerminal({ plan: plan, results: results, verified_output: verifData.output, cost: verifData.cost });
        addLog("Verification complete.");
        
        setNodeState('output', 'active');

    } catch (err) {
        addLog(`ERROR: ${err.message}`);
        elements.terminalBody.innerHTML = `<span style="color:red">SEQUENCE HALTED: ${err.message}</span>`;
    } finally {
        clearInterval(timerInterval);
        elements.runBtn.disabled = false;
        setTimeout(() => setNodeState('output', 'idle'), 2000);
    }
}

async function debugExecute() {
    const rawPlan = elements.jsonInput.value.trim();
    if (!rawPlan) return alert("Provide JSON plan.");
    
    try {
        const plan = JSON.parse(rawPlan);
        elements.executeJsonBtn.disabled = true;
        addLog("Direct execution requested. Debug mode online.");
        
        const response = await fetch('/execute-from-plan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ plan: plan })
        });
        
        const data = await response.json();
        updateTerminal(data);
        addLog("Debug execution complete.");
    } catch (e) {
        alert("Invalid JSON data.");
    } finally {
        elements.executeJsonBtn.disabled = false;
    }
}

elements.runBtn.addEventListener('click', runFullPipeline);
elements.executeJsonBtn.addEventListener('click', debugExecute);
