// Charts
const dataValues = [
    document.querySelectorAll('.card p')[0]?.innerText || 0,
    document.querySelectorAll('.card p')[1]?.innerText || 0,
    document.querySelectorAll('.card p')[2]?.innerText || 0,
    document.querySelectorAll('.card p')[3]?.innerText || 0
];

// Bar
new Chart(document.getElementById("chart"), {
    type: "bar",
    data: {
        labels: ["Electricians","Jobs","Tasks","Materials"],
        datasets: [{ data: dataValues }]
    }
});

// Pie
new Chart(document.getElementById("pieChart"), {
    type: "pie",
    data: {
        labels: ["Electricians","Jobs","Tasks","Materials"],
        datasets: [{ data: dataValues }]
    }
});

// Line
new Chart(document.getElementById("lineChart"), {
    type: "line",
    data: {
        labels: ["E","J","T","M"],
        datasets: [{ data: dataValues }]
    }
});