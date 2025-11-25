const openButton = document.getElementById('openWizard');
const wizard = document.getElementById('wizard');
const stepNum = document.getElementById('stepNum');
const steps = Array.from(document.querySelectorAll('.step'));
let current = 0;

openButton.addEventListener('click', ()=>{
  wizard.classList.remove('hidden');
  showStep(0);
});

function showStep(i){
  current = i;
  stepNum.textContent = i+1;
  steps.forEach((s, idx)=> s.style.display = idx===i? 'block' : 'none');
  // lazy load heavy modules only when their step is shown
  if(i===1){
    loadMembersAndTags();
  }
  if(i===2){
    loadAttachments();
  }
}

function fakeFetch(name, ms, size=5){
  return new Promise((res) => setTimeout(()=>res(Array.from({length:size}, (_,i)=>name+"#"+(i+1))), ms));
}

async function loadMembersAndTags(){
  const [m,t] = await Promise.all([fakeFetch('member', 400, 20), fakeFetch('tag', 700, 50)]);
  document.getElementById('members').textContent = m.slice(0,5).join(', ');
  document.getElementById('tags').textContent = t.slice(0,5).join(', ') + (t.length>5?` (+${t.length-5})`: '');
}

async function loadAttachments(){
  const a = await fakeFetch('attach', 900, 10);
  document.getElementById('attachments').textContent = a.length + ' attachments available';
}

document.getElementById('next').addEventListener('click', ()=> showStep(1));
document.getElementById('back').addEventListener('click', ()=> showStep(0));
document.getElementById('next2').addEventListener('click', ()=> showStep(2));
document.getElementById('back2').addEventListener('click', ()=> showStep(1));
document.getElementById('create').addEventListener('click', ()=>{
  alert('Created via wizard');
  wizard.classList.add('hidden');
});
