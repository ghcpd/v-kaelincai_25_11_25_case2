const openButton = document.getElementById('openModal');
const modal = document.getElementById('modal');
const tagsEl = document.getElementById('tags');
const membersEl = document.getElementById('members');
const attachmentsEl = document.getElementById('attachments');

openButton.addEventListener('click', async () => {
  modal.classList.remove('hidden');
  // Simulate eager loading: heavy fetches happen immediately
  loadTags();
  loadMembers();
  loadAttachments();
});

function fakeFetch(name, ms, size=5){
  return new Promise((res) => setTimeout(()=>res(Array.from({length:size}, (_,i)=>name+"#"+(i+1))), ms));
}

async function loadTags(){
  const t = await fakeFetch('tag', 800, 50); // heavy
  tagsEl.textContent = t.slice(0,5).join(', ') + (t.length>5?` (+${t.length-5})`: '');
}
async function loadMembers(){
  const m = await fakeFetch('member', 600, 20);
  membersEl.textContent = m.slice(0,5).join(', ');
}
async function loadAttachments(){
  const a = await fakeFetch('attach', 1200, 10);
  attachmentsEl.textContent = a.length + ' attachments loaded';
}

document.getElementById('create').addEventListener('click', ()=>{
  const title = document.getElementById('title').value;
  console.log('Create', title);
  alert('Created');
  modal.classList.add('hidden');
});
