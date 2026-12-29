const http = require("node:http");
const { DatabaseSync } = require("node:sqlite");
const path = require("node:path");

const db = new DatabaseSync(path.join(__dirname, "data.db"));
db.exec(`CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    date TEXT NOT NULL,
    time TEXT NOT NULL,
    status TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS active_slot ON appointments(doctor_id,date,time) WHERE status='confirmed';`);

const patientUrl = "http://127.0.0.1:8001";
const doctorUrl = "http://127.0.0.1:8002";
const notificationUrl = "http://127.0.0.1:8003";

async function request(url, options = {}) {
    try {
        return await fetch(url, { ...options, signal: AbortSignal.timeout(3000) });
    } catch {
        throw { status: 503, message: "Required service is unavailable" };
    }
}

async function notify(id, message) {
    try {
        const response = await request(notificationUrl + "/notifications", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ appointment_id: id, message })
        });
        return response.ok;
    } catch {
        return false;
    }
}

function validDate(value) {
    if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
    const date = new Date(value + "T00:00:00Z");
    return !Number.isNaN(date.getTime()) && date.toISOString().slice(0,10) === value;
}

function readBody(req) {
    return new Promise((resolve, reject) => {
        let data = "";
        req.on("data", chunk => {
            data += chunk;
            if (data.length > 10000) { reject({status:413,message:"Body too large"}); req.destroy(); }
        });
        req.on("end", () => {
            try { resolve(JSON.parse(data)); }
            catch { reject({status:400,message:"Invalid JSON"}); }
        });
        req.on("error", reject);
    });
}

const server = http.createServer(async (req, res) => {
    function send(status, data) {
        res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
        res.end(JSON.stringify(data));
    }
    try {
        const url = new URL(req.url, "http://localhost");
        if (req.method === "GET" && url.pathname === "/appointments") {
            return send(200, db.prepare("SELECT * FROM appointments").all());
        }
        const match = url.pathname.match(/^\/appointments\/(\d+)$/);
        if (match && req.method === "GET") {
            const row = db.prepare("SELECT * FROM appointments WHERE id=?").get(Number(match[1]));
            return row ? send(200,row) : send(404,{message:"Appointment not found"});
        }
        if (match && req.method === "DELETE") {
            const id = Number(match[1]);
            const result = db.prepare("UPDATE appointments SET status='cancelled' WHERE id=? AND status='confirmed'").run(id);
            if (!result.changes) return send(404,{message:"Active appointment not found"});
            const sent = await notify(id, `Appointment ${id} cancelled.`);
            return send(200,{message:"Appointment cancelled",notification_sent:sent});
        }
        if (req.method === "POST" && url.pathname === "/appointments") {
            const {patient_id, doctor_id, date, time} = await readBody(req);
            if (!Number.isInteger(patient_id) || patient_id<1 || !Number.isInteger(doctor_id) || doctor_id<1 || !validDate(date) || typeof time!=="string") {
                return send(400,{message:"Invalid appointment data"});
            }
            const patient = await request(`${patientUrl}/patients/${patient_id}`);
            if (patient.status === 404) return send(404,{message:"Patient not found"});
            if (!patient.ok) return send(503,{message:"Patient service unavailable"});
            const doctor = await request(`${doctorUrl}/doctors/${doctor_id}/slots`);
            if (doctor.status === 404) return send(404,{message:"Doctor not found"});
            if (!doctor.ok) return send(503,{message:"Doctor service unavailable"});
            const slots = await doctor.json();
            if (!slots.available_slots.includes(time)) return send(400,{message:"Time is outside working hours"});
            let result;
            try {
                result = db.prepare("INSERT INTO appointments(patient_id,doctor_id,date,time,status) VALUES (?,?,?,?,'confirmed')").run(patient_id,doctor_id,date,time);
            } catch (error) {
                if (error.code === "ERR_SQLITE_ERROR" && String(error.message).includes("UNIQUE constraint failed")) return send(409,{message:"Selected time is already booked"});
                throw error;
            }
            const id = Number(result.lastInsertRowid);
            const sent = await notify(id, `Appointment ${id} confirmed.`);
            return send(201,{id,patient_id,doctor_id,date,time,status:"confirmed",notification_sent:sent});
        }
        send(404,{message:"Route not found"});
    } catch (error) {
        send(error.status || 500,{message:error.status ? error.message : "Internal server error"});
    }
});
server.listen(3000, "127.0.0.1", () => console.log("Appointment Service running on port 3000"));
