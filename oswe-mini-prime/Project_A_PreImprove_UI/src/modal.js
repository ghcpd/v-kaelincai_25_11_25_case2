(function () {
  window._demoTimings = {};
  const overlay = document.getElementById('overlay');
  const modal = document.getElementById('modal');
  const openBtn = document.getElementById('openCreate');
  const createBtn = document.getElementById('create');
  const cancelBtn = document.getElementById('cancel');
  const status = document.getElementById('status');

  const tagsEl = document.getElementById('tags');
  const membersEl = document.getElementById('assignee');
  const attachmentsEl = document.getElementById('attachments');
  const titleEl = document.getElementById('title');

  // EAGER: fetch tags, members and attachments at page load which slows initial modal
  function eagerLoad() {
    fetchData('/api/tags').then(d => { tagsEl.textContent = JSON.stringify(d.tags); });
    fetchData('/api/members').then(d => { // populate select
      membersEl.innerHTML = d.members.map(m=>`<option value="${m.email}">${m.name}</option>`).join('');
    });
    fetchData('/api/attachments').then(d => { attachmentsEl.textContent = JSON.stringify(d.attachments); });
  }

  function fetchData(url) {
    return fetch(url, { headers: {'X-Latency': window.demoLatency || 0 } })
      .then(r => r.json());
  }
  eagerLoad();

  openBtn.addEventListener('click', () => {
    window._demoTimings.openClicked = performance.now();
    overlay.classList.remove('hidden');
    modal.focus();
    // measure when modal visible
    window._demoTimings.modalVisible = performance.now();
    // when title in viewport
    setTimeout(()=>{
      const r = titleEl.getBoundingClientRect();
      const visible = r.top >=0 && r.bottom <= (window.innerHeight || document.documentElement.clientHeight);
      window._demoTimings.titleVisible = performance.now();
      window._demoTimings.titleVisibleBool = visible;
      console.log('TIMINGS', JSON.stringify(window._demoTimings));
    }, 50);
  });

  cancelBtn.addEventListener('click', () => { overlay.classList.add('hidden'); status.textContent = 'Cancelled'; });

  createBtn.addEventListener('click', () => {
    // gather fields
    const payload = {
      title: document.getElementById('title').value,
      assignee: document.getElementById('assignee').value,
      due: document.getElementById('due').value,
      tags: JSON.parse('[' + tagsEl.textContent.split('[').pop().split(']').shift() + ']'),
      attachments: JSON.parse('[' + attachmentsEl.textContent.split('[').pop().split(']').shift() + ']'),
    };
    window._demoTimings.submitClicked = performance.now();
    fetch('/api/create_task', { method: 'POST', headers: {'Content-Type': 'application/json', 'X-Latency': window.demoLatency || 0}, body: JSON.stringify(payload)})
    .then(r => r.json().then(json => ({status: r.status, json})))
    .then(({status, json}) => {
      window._demoTimings.creationDone = performance.now();
      window._demoTimings.creationSuccess = json.success;
      console.log('TIMINGS', JSON.stringify(window._demoTimings));
      status.textContent = json.success ? ('Task created: ' + json.task_id) : ('Errors: ' + json.errors.join(', '));
      overlay.classList.add('hidden');
    }).catch(err => {
      window._demoTimings.creationDone = performance.now();
      window._demoTimings.creationSuccess = false;
      console.log('TIMINGS', JSON.stringify(window._demoTimings));
      status.textContent = 'Error creating task: ' + err.message;
      overlay.classList.add('hidden');
    });
  });
})();
