// Mock database (Replace this with API call)
const jobDatabase = {
    "JOB001": {
        quote: true,
        pi: true,
        payment: true,
        delivered: false
    },
    "JOB002": {
        quote: true,
        pi: true,
        payment: false,
        delivered: false
    },
    "JOB003": {
        quote: true,
        pi: false,
        payment: false,
        delivered: false
    }
};

// Search Function
function searchJob() {
    const jobNumber = document.getElementById("jobNumber").value.trim().toUpperCase();
    const data = jobDatabase[jobNumber];
    const message = document.getElementById("message");

    resetPipeline();

    if (!data) {
        document.getElementById("pipelineContainer").classList.add("hidden");
        message.innerText = "Job not found!";
        return;
    }

    message.innerText = "";
    document.getElementById("pipelineContainer").classList.remove("hidden");

    updatePipeline(data);
}

// Reset pipeline
function resetPipeline() {
    const steps = ["step1", "step2", "step3", "step4"];
    const lines = ["line1", "line2", "line3"];

    steps.forEach(id => document.getElementById(id).classList.remove("active"));
    lines.forEach(id => document.getElementById(id).classList.remove("active"));
}

// Update pipeline based on data
function updatePipeline(data) {

    if (data.quote) {
        activateStep("step1");
    }

    if (data.pi) {
        activateLine("line1");
        activateStep("step2");
    }

    if (data.payment) {
        activateLine("line2");
        activateStep("step3");
    }

    if (data.delivered) {
        activateLine("line3");
        activateStep("step4");
    }
}

// Activate Step
function activateStep(stepId) {
    document.getElementById(stepId).classList.add("active");
}

// Activate Line
function activateLine(lineId) {
    document.getElementById(lineId).classList.add("active");
}