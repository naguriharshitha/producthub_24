function openEditModal(id, job, customer, amount, pi, status, receipt) {
    document.getElementById("editModal").style.display = "block";

    document.getElementById("recordId").value = id;
    document.getElementById("jobNumber").value = job;
    document.getElementById("customerName").value = customer;
    document.getElementById("amount").value = amount;
    document.getElementById("piNumber").value = pi;
    document.getElementById("paymentStatus").value = status;
    document.getElementById("receiptNumber").value = receipt;
}

function closeModal() {
    document.getElementById("editModal").style.display = "none";
}

function searchJob() {
    let input = document.getElementById("searchInput").value.toLowerCase();
    let rows = document.querySelectorAll("#financeTable tbody tr");
    let found = false;

    rows.forEach(row => {
        let jobNumber = row.cells[0].innerText.toLowerCase();
        if (jobNumber.includes(input)) {
            row.style.display = "";
            found = true;
        } else {
            row.style.display = "none";
        }
    });

    document.getElementById("notFound").style.display = found ? "none" : "block";
}