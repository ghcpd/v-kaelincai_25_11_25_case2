 (function(){
  console.log('wizard.js: init');
  window._demoTimings = {};
  const overlay = document.getElementById('overlay');
  const wizard = document.getElementById('wizard');
  const openBtn = document.getElementById('openWizard');
  const nextToAssign = document.getElementById('nextToAssign');
  const backToMeta = document.getElementById('backToMeta');
  const nextToAttach = document.getElementById('nextToAttach');
  const backToAssign = document.getElementById('backToAssign');
  const createBtn = document.getElementById('create');
  const assigneeSelect = document.getElementById('assignee');
  const attachmentsEl = document.getElementById('attachments');
  const tagsEl = document.getElementById('tags');
  const titleEl = document.getElementById('title');

  function fetchData(url){
    return fetch(url, { headers: {'X-Latency': window.demoLatency || 0 } }).then(r=>r.json());
  }

  // Wizard flow depends on lazy loading: Do not fetch tags/attachments until step 3 is opened

  openBtn.addEventListener('click', ()=>{
    window._demoTimings.openClicked = performance.now();
    overlay.classList.remove('hidden');
    wizard.focus();
    window._demoTimings.modalVisible = performance.now();
    // check title visibility quickly
    setTimeout(()=>{
      const r = titleEl.getBoundingClientRect();
      const visible = r.top >= 0 && r.bottom <= (window.innerHeight || document.documentElement.clientHeight);
      window._demoTimings.titleVisible = performance.now();
      window._demoTimings.titleVisibleBool = visible;
      console.log('TIMINGS', JSON.stringify(window._demoTimings));
    }, 50);

    // pre-load members for step 2 (non-heavy) to reduce latency
    console.log('FETCHING members...');
    fetchData('/api/members').then(d=>{
      assigneeSelect.innerHTML = d.members.map(m=>`<option value="${m.email}">${m.name}</option>`).join('');
      console.log('FETCHED members count', d.members.length);
    });
  });

  function switchStep(from, to){
    document.querySelector('[data-step="'+from+'"]').classList.add('hidden');
    const el = document.querySelector('[data-step="'+to+'"]');
    el.classList.remove('hidden');
    // If entering step 3, lazy load heavy modules
    if(to === 3 || to === '3'){
      // fetch tags and attachments lazily
      if(tagsEl.textContent.trim().length===0 || tagsEl.textContent.includes('(not loaded)')){
        fetchData('/api/tags').then(d=>{ tagsEl.textContent = JSON.stringify(d.tags); });
      }
      if(attachmentsEl.textContent.trim().length===0 || attachmentsEl.textContent.includes('(not loaded)')){
        fetchData('/api/attachments').then(d=>{ attachmentsEl.textContent = JSON.stringify(d.attachments); });
      }
    }
  }

  nextToAssign.addEventListener('click', ()=>{ switchStep(1,2); window._demoTimings.step2Entered = performance.now(); });
  backToMeta.addEventListener('click', ()=>{ switchStep(2,1); });
  nextToAttach.addEventListener('click', ()=>{ switchStep(2,3); window._demoTimings.step3Entered = performance.now(); });
  backToAssign.addEventListener('click', ()=>{ switchStep(3,2); });

  createBtn.addEventListener('click', ()=>{
    window._demoTimings.submitClicked = performance.now();
    // gather fields and create
    const payload = {
      title: document.getElementById('title').value,
      assignee: document.getElementById('assignee').value,
      due: document.getElementById('due').value,
      tags: (tagsEl.textContent.includes('(') ? [] : JSON.parse(tagsEl.textContent || '[]')),
      attachments: (attachmentsEl.textContent.includes('(') ? [] : JSON.parse(attachmentsEl.textContent || '[]'))
    };
    fetch('/api/create_task', { method: 'POST', headers: {'Content-Type': 'application/json', 'X-Latency': window.demoLatency || 0}, body: JSON.stringify(payload)})
    .then(r=>r.json().then(json=>({status: r.status, json}))).then(({status,json})=>{
      window._demoTimings.creationDone = performance.now();
      window._demoTimings.creationSuccess = json.success;
      console.log('TIMINGS', JSON.stringify(window._demoTimings));
      document.getElementById('status').textContent = json.success ? 'Task created: ' + json.task_id : 'Errors: ' + json.errors.join(', ');
      overlay.classList.add('hidden');
    }).catch(err=>{ window._demoTimings.creationDone=performance.now(); window._demoTimings.creationSuccess=false; console.log('TIMINGS', JSON.stringify(window._demoTimings)); document.getElementById('status').textContent = 'Error'; overlay.classList.add('hidden'); });
  });
})();
