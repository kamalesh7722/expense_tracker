const list = document.getElementById('list');

let chart; // ✅ IMPORTANT (global variable)

async function load() {
    const res = await fetch('/get');
    const data = await res.json();

    list.innerHTML = '';

    let income = 0, expense = 0;

    data.forEach(t => {
        const li = document.createElement('li');

        li.innerHTML = `
            ${t.text} ₹${t.amount}
            <div>
                <button onclick="edit(${t.id}, '${t.text}', ${t.amount})">✏</button>
                <button onclick="del(${t.id})">❌</button>
            </div>
        `;

        list.appendChild(li);

        // ✅ CORRECT CALCULATION
        if (t.amount > 0) {
            income += Number(t.amount);
        } else {
            expense += Number(t.amount);
        }
    });

    drawChart(income, Math.abs(expense)); // ✅ FIX
}

async function del(id) {
    await fetch(`/delete/${id}`, { method: 'DELETE' });
    load();
}

function edit(id, text, amount) {
    document.getElementById('text').value = text;
    document.getElementById('amount').value = amount;

    document.getElementById('form').onsubmit = async (e) => {
        e.preventDefault();

        await fetch(`/update/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: document.getElementById('text').value,
                amount: document.getElementById('amount').value
            })
        });

        document.getElementById('form').reset();
        load();
    };
}

document.getElementById('form').addEventListener('submit', async (e) => {
    e.preventDefault();

    await fetch('/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            text: document.getElementById('text').value,
            amount: document.getElementById('amount').value
        })
    });

    document.getElementById('form').reset();
    load();
});

function drawChart(income, expense) {

    // ✅ DESTROY OLD CHART
    if (chart) {
        chart.destroy();
    }

    chart = new Chart(document.getElementById('chart'), {
        type: 'pie',
        data: {
            labels: ['Income', 'Expense'],
            datasets: [{
                data: [income, expense]
            }]
        }
    });
}

load();