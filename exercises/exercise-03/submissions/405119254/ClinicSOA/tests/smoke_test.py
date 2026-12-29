import json
import urllib.request
import urllib.error
import uuid

def call(port, path, data=None, method=None):
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=body, method=method, headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)

tag = uuid.uuid4().hex[:8]
status, patient = call(8001,"/patients",{"name":"Ali "+tag,"phone":"09123456789"})
assert status == 201
status, doctor = call(8002,"/doctors",{"name":"Dr "+tag,"specialty":"Dentist","available_slots":["10:00","11:00"]})
assert status == 201
data = {"patient_id":patient["id"],"doctor_id":doctor["id"],"date":"2030-01-05","time":"10:00"}
status, appointment = call(3000,"/appointments",data)
assert status == 201 and appointment["notification_sent"]
assert call(3000,"/appointments",data)[0] == 409
assert call(3000,"/appointments",{**data,"patient_id":999999})[0] == 404
assert call(3000,"/appointments",{**data,"time":"22:00"})[0] == 400
assert call(3000,f"/appointments/{appointment['id']}",method="DELETE")[0] == 200
assert call(3000,"/appointments",data)[0] == 201
print("All 7 checks passed.")
