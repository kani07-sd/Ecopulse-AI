let historyChart, applianceChart, forecastChart;
const palette = ['#a78bfa','#70e1d1','#f6b76b','#7c3aed','#60a5fa'];
const commonOptions = {
  responsive: true, maintainAspectRatio: false,
  plugins: { legend: { display: false }, tooltip: { backgroundColor: '#17172a', titleColor: '#fff', bodyColor: '#d7d2ec', borderColor: 'rgba(167,139,250,.3)', borderWidth: 1 } },
  scales: {
    x: { grid: { color: 'rgba(255,255,255,.035)' }, ticks: { color: '#777c94', maxTicksLimit: 7, font: { size: 9 } } },
    y: { grid: { color: 'rgba(255,255,255,.055)' }, ticks: { color: '#777c94', font: { size: 9 } }, beginAtZero: true }
  }
};

function makeCharts(data) {
  const ctx1 = document.getElementById('historyChart');
  const ctx2 = document.getElementById('applianceChart');
  const ctx3 = document.getElementById('forecastChart');
  if (historyChart) historyChart.destroy();
  if (applianceChart) applianceChart.destroy();
  if (forecastChart) forecastChart.destroy();

  const gradient = ctx1.getContext('2d').createLinearGradient(0, 0, 0, 230);
  gradient.addColorStop(0, 'rgba(167,139,250,.28)');
  gradient.addColorStop(1, 'rgba(167,139,250,0)');
  historyChart = new Chart(ctx1, { type: 'line', data: { labels: data.history.map(x=>x.time), datasets: [{ data: data.history.map(x=>x.power), borderColor:'#a78bfa', backgroundColor:gradient, fill:true, tension:.38, pointRadius:0, pointHoverRadius:4, borderWidth:2 }] }, options: commonOptions });
  applianceChart = new Chart(ctx2, { type: 'doughnut', data: { labels:data.appliances.map(x=>x.name), datasets:[{data:data.appliances.map(x=>x.kwh),backgroundColor:palette,borderColor:'#171827',borderWidth:4,hoverOffset:5}] }, options:{responsive:true,maintainAspectRatio:false,cutout:'70%',plugins:{legend:{display:false}}}});
  forecastChart = new Chart(ctx3, { type:'line', data:{labels:data.forecast.map((_,i)=>`T+${i+1}`),datasets:[{data:data.forecast,borderColor:'#70e1d1',backgroundColor:'rgba(112,225,209,.1)',fill:true,tension:.35,pointRadius:3,pointBackgroundColor:'#70e1d1',borderDash:[5,4]}]},options:commonOptions});
  document.getElementById('applianceLegend').innerHTML = data.appliances.map((x,i)=>`<span><i style="background:${palette[i%palette.length]}"></i>${x.name}</span>`).join('');
}

function renderAlerts(data) {
  const el = document.getElementById('alertList');
  if (!data.alerts.length) { el.innerHTML = '<div class="alert-row"><span>No unusual intervals flagged</span><strong>OK</strong></div>'; return; }
  el.innerHTML = data.alerts.slice(-5).reverse().map(a=>`<div class="alert-row"><span>${a.time}</span><strong>${a.power} W</strong></div>`).join('');
}

async function refresh() {
  const tariff = document.getElementById('tariff').value || 8;
  const response = await fetch(`/api/dashboard?tariff=${encodeURIComponent(tariff)}`);
  const data = await response.json();
  document.getElementById('powerValue').textContent = `${data.latest.power_w} W`;
  document.getElementById('voltageValue').textContent = `${data.latest.voltage_v} V`;
  document.getElementById('currentValue').textContent = `${data.latest.current_a} A`;
  document.getElementById('energyValue').textContent = `${data.total_kwh} kWh`;
  document.getElementById('costValue').textContent = data.estimated_cost.toFixed(2);
  document.getElementById('anomalyCount').textContent = data.anomaly_count;
  document.getElementById('updatedAt').textContent = `Latest sample · ${new Date(data.latest.timestamp).toLocaleString()}`;
  document.getElementById('insightText').textContent = data.anomaly_count
    ? `${data.anomaly_count} unusual intervals were identified in the sample history. Review the flagged timestamps and compare them with appliance activity. This is a demo model output, not a safety alarm.`
    : 'The model did not flag unusual intervals in the current sample. Continue monitoring consumption patterns as new simulated readings are added.';
  renderAlerts(data);
  makeCharts(data);
}

document.getElementById('simulateBtn').addEventListener('click', async () => {
  const btn = document.getElementById('simulateBtn'); btn.disabled = true; btn.textContent = 'Generating…';
  await fetch('/api/simulate', {method:'POST'}); await refresh();
  btn.disabled = false; btn.textContent = '＋ Generate reading';
});
document.getElementById('resetBtn').addEventListener('click', async () => {
  await fetch('/api/reset', {method:'POST'}); await refresh();
});
document.getElementById('tariff').addEventListener('input', () => refresh());
refresh().catch(err => console.error('Dashboard could not load:', err));
