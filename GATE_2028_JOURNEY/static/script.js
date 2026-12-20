document.addEventListener("DOMContentLoaded", () => {
  const canvas = document.getElementById("subjectChart");
  if (!canvas || typeof Chart === "undefined") return;
  const labels = JSON.parse(document.getElementById("subject-labels").textContent || "[]");
  const values = JSON.parse(document.getElementById("subject-data").textContent || "[]");
  new Chart(canvas, {
    type: "bar",
    data: {
      labels: labels.length ? labels : ["No study data yet"],
      datasets: [{
        label: "Study hours",
        data: values.length ? values : [0],
        backgroundColor: ["#269cf5","#18c99a","#ff9d32","#a34cf4","#12cbd1","#f04491"],
        borderRadius: 6,
        borderSkipped: false
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#cbd4f2" }, grid: { display: false } },
        y: { beginAtZero: true, ticks: { color: "#9da9cf" }, grid: { color: "#263052" } }
      }
    }
  });
});
