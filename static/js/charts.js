const d=window.chartData||{}, colors=['#3867e8','#7357d8','#12a878','#e85263','#f3a43b','#31a8a1','#9d65c9','#60728c'];
const base={responsive:true,maintainAspectRatio:false,plugins:{legend:{position:'bottom'}}};
const bar=document.querySelector('#barChart');if(bar)new Chart(bar,{type:'bar',data:{labels:d.months,datasets:[{label:'Income',data:d.income,backgroundColor:'#12a878'},{label:'Expenses',data:d.expenses,backgroundColor:'#e85263'}]},options:base});
const doughnut=document.querySelector('#doughnutChart');if(doughnut)new Chart(doughnut,{type:'doughnut',data:{labels:d.categories,datasets:[{data:d.categoryTotals,backgroundColor:colors}]},options:base});
const line=document.querySelector('#lineChart');if(line)new Chart(line,{type:'line',data:{labels:d.months,datasets:[{label:'Expenses',data:d.expenses,borderColor:'#7357d8',backgroundColor:'#7357d822',fill:true,tension:.35}]},options:base});
