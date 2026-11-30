const expenseCategories=['Food','Transportation','Shopping','Education','Entertainment','Healthcare','Bills','Others'];
const incomeCategories=['Salary','Freelancing','Business','Investments','Other income'];
const typeSelect=document.querySelector('#typeSelect'), categorySelect=document.querySelector('#categorySelect');
if(typeSelect){typeSelect.addEventListener('change',()=>{const list=typeSelect.value==='income'?incomeCategories:expenseCategories;categorySelect.innerHTML=list.map(x=>`<option value="${x}">${x}</option>`).join('')})}
document.querySelectorAll('.edit-trigger').forEach(button=>button.addEventListener('click',()=>{const f=document.querySelector('#editForm');f.action=`/transactions/${button.dataset.id}/edit`;f.transaction_type.value=button.dataset.type;f.amount.value=button.dataset.amount;f.category.value=button.dataset.category;f.description.value=button.dataset.description;f.date.value=button.dataset.date;document.querySelector('#editDialog').showModal()}));
