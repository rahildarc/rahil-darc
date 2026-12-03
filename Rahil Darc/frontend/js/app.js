function toggleHUD() {
    document.getElementById("hudDrawer").classList.toggle("open");
}

function selectScope(btn, title, time, budget) {
    document.querySelectorAll(".option-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");

    document.getElementById("previewTitle").innerText = title;
    document.getElementById("previewTime").innerText = time;
    document.getElementById("previewBudget").innerText = budget;
    document.getElementById("clientFocus").value = title;
}

document.getElementById("inquiryForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const responseBox = document.getElementById("formResponse");
    responseBox.innerText = "Transmitting encrypted packet to Rahil Darc Server...";

    const payload = {
        name: document.getElementById("clientName").value,
        email: document.getElementById("clientEmail").value,
        phone: document.getElementById("clientPhone").value,
        primary_focus: document.getElementById("clientFocus").value,
        budget: document.getElementById("clientBudget").value,
        requirements: document.getElementById("clientReq").value
    };

    try {
        const res = await fetch("http://127.0.0.1:8000/api/inquiries", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        responseBox.innerText = `✔ Inquiry #${data.id} logged! Instant alert sent to Rahil Darc on Telegram.`;
        e.target.reset();
    } catch (error) {
        responseBox.style.color = "#f87171";
        responseBox.innerText = "✖ Could not reach Python backend. Make sure uvicorn main:app is running.";
    }
});