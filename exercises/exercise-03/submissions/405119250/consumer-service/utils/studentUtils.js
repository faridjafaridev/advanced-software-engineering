// Reusable function for calling the Python web service.
async function getStudents() {
    const response = await fetch('http://127.0.0.1:8000/students', {
        signal: AbortSignal.timeout(5000)
    });
    if (!response.ok) {
        throw new Error(`Student service returned HTTP ${response.status}`);
    }
    return response.json();
}

// A separate utility demonstrating reusable data processing.
function countStudents(students) {
    return students.length;
}

module.exports = { getStudents, countStudents };
