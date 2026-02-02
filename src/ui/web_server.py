from flask import Flask, render_template_string, request, jsonify
import threading
import asyncio
import os
import sys
import json
from werkzeug.utils import secure_filename

# Add the project root to path so we can import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../python')))

# Import your Backend Engine
from src.python.main import jan_sutra_main
from src.python.config import REAL_SCHEMES
from src.python.data_manager import DataManager
from src.python.ocr_processor import OCRProcessor

app = Flask(__name__)
# Initialize DataManager
vault = DataManager()
# Initialize OCR
ocr = OCRProcessor()

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../../uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- HTML TEMPLATE (The Frontend) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>JanSutra Web Controller</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #fce4ec; padding: 20px; color: #333; }
        .container { max-width: 900px; margin: 0 auto; background: white; padding: 30px; border-radius: 15px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); }
        
        h1 { color: #d81b60; border-bottom: 3px solid #f06292; padding-bottom: 15px; text-align: center; }
        h2 { color: #880e4f; margin-top: 25px; border-left: 5px solid #ec407a; padding-left: 10px; }
        h3 { color: #ad1457; margin-top: 20px; }

        .section-box { background: #fff0f6; padding: 15px; border-radius: 8px; border: 1px solid #f8bbd0; margin-bottom: 15px; }
        
        /* Grid Layout for Inputs */
        .grid-row { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 10px; }
        
        label { display: block; margin-bottom: 5px; font-weight: 600; color: #555; font-size: 0.9em; }
        input { width: 100%; padding: 10px; border: 1px solid #ccc; border-radius: 6px; box-sizing: border-box; transition: border 0.3s; }
        input:focus { border-color: #ec407a; outline: none; }

        .btn { padding: 12px 25px; color: white; border: none; cursor: pointer; border-radius: 6px; font-size: 16px; margin: 10px 5px 10px 0; transition: transform 0.1s; display: inline-block;}
        .btn:active { transform: scale(0.98); }
        .btn-green { background-color: #43a047; }
        .btn-blue { background-color: #1e88e5; }
        .btn-pink { background-color: #d81b60; width: 100%; font-size: 1.1em; font-weight: bold; }
        .btn-orange { background-color: #ef6c00; }

        .log-box { background: #263238; color: #eceff1; padding: 15px; height: 250px; overflow-y: scroll; border-radius: 8px; font-family: 'Consolas', monospace; font-size: 0.9em; margin-top: 10px;}
        .log-entry { margin-bottom: 4px; border-bottom: 1px solid #37474f; padding-bottom: 2px; }

        .vault-preview { background: #eceff1; padding: 10px; border-radius: 5px; font-size: 0.8em; max-height: 200px; overflow: auto; }
        
        /* Loading Overlay */
        #loading { display: none; position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(255,255,255,0.8); z-index: 1000; text-align: center; padding-top: 20%; font-size: 2em; color: #d81b60; font-weight: bold; }
    </style>
    <script>
        function log(msg) {
            const box = document.getElementById('logs');
            box.innerHTML += "<div class='log-entry'>" + msg + "</div>";
            box.scrollTop = box.scrollHeight;
        }

        function showLoading() { document.getElementById('loading').style.display = 'block'; }
        function hideLoading() { document.getElementById('loading').style.display = 'none'; }

        async function startEngine(scheme) {
            log("🚀 Starting Engine for: " + scheme + "...");
            const response = await fetch('/run_engine', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({scheme: scheme})
            });
            const data = await response.json();
            log(data.message);
        }

        function getVal(id) { return document.getElementById(id).value; }
        function setVal(id, val) { if(document.getElementById(id)) document.getElementById(id).value = val; }

        async function saveData() {
            // Construct the Full Nested JSON Object
            const payload = {
                personal_details: {
                    full_name: getVal('full_name'),
                    father_name: getVal('father_name'),
                    dob: getVal('dob'),
                    gender: getVal('gender'),
                    aadhaar: getVal('aadhaar'),
                    mobile: getVal('mobile'),
                    email: getVal('email')
                },
                address_details: {
                    address_line1: getVal('address_line1'),
                    address_line2: getVal('address_line2'),
                    village: getVal('village'),
                    district: getVal('district'),
                    state: getVal('state'),
                    pincode: getVal('pincode')
                },
                banking_details: {
                    account_holder: getVal('account_holder'),
                    account_number: getVal('account_number'),
                    bank_name: getVal('bank_name'),
                    ifsc_code: getVal('ifsc_code'),
                    branch_name: getVal('branch_name')
                },
                scheme_details: {
                    consumer_id: getVal('consumer_id'),
                    farmer_id: getVal('farmer_id')
                }
            };
            
            await fetch('/save_data', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(payload)
            });
            log("💾 Vault Updated Successfully.");
            updateVaultView();
        }

        async function updateVaultView() {
            const response = await fetch('/get_vault');
            const data = await response.json();
            
            // Populate Inputs
            if(data.personal_details) {
                setVal('full_name', data.personal_details.full_name || '');
                setVal('father_name', data.personal_details.father_name || '');
                setVal('dob', data.personal_details.dob || '');
                setVal('gender', data.personal_details.gender || '');
                setVal('aadhaar', data.personal_details.aadhaar || '');
                setVal('mobile', data.personal_details.mobile || '');
                setVal('email', data.personal_details.email || '');
            }
            if(data.address_details) {
                setVal('address_line1', data.address_details.address_line1 || '');
                setVal('address_line2', data.address_details.address_line2 || '');
                setVal('village', data.address_details.village || '');
                setVal('district', data.address_details.district || '');
                setVal('state', data.address_details.state || '');
                setVal('pincode', data.address_details.pincode || '');
            }
            if(data.banking_details) {
                setVal('account_holder', data.banking_details.account_holder || '');
                setVal('account_number', data.banking_details.account_number || '');
                setVal('bank_name', data.banking_details.bank_name || '');
                setVal('ifsc_code', data.banking_details.ifsc_code || '');
                setVal('branch_name', data.banking_details.branch_name || '');
            }
            if(data.scheme_details) {
                setVal('consumer_id', data.scheme_details.consumer_id || '');
                setVal('farmer_id', data.scheme_details.farmer_id || '');
            }

            document.getElementById('vault-view').innerText = JSON.stringify(data, null, 2);
        }
        
        async function lookupPincode() {
            const pincode = getVal('pincode');
            if (pincode.length === 6) {
                log("📍 Looking up Pincode: " + pincode);
                try {
                    const res = await fetch('/lookup_pincode?pincode=' + pincode);
                    const data = await res.json();
                    if (data.status === 'success') {
                        setVal('district', data.district);
                        setVal('state', data.state);
                        log("✅ Found: " + data.district + ", " + data.state);
                    } else {
                        log("⚠️ Pincode not found in local DB.");
                    }
                } catch(e) {
                    log("❌ Pincode Lookup Failed.");
                }
            }
        }

        async function uploadDocument() {
            const fileInput = document.getElementById('doc_upload');
            const file = fileInput.files[0];
            if (!file) {
                alert("Please select a file first.");
                return;
            }

            const formData = new FormData();
            formData.append('file', file);

            showLoading();
            log("📄 Uploading Document for OCR...");
            
            try {
                const res = await fetch('/upload_doc', {
                    method: 'POST',
                    body: formData
                });
                const data = await res.json();
                hideLoading();
                
                if (data.status === 'success') {
                    log("✅ OCR Success! Extracted: " + data.data.name);
                    // Auto-fill extracted data
                    if(data.data.name) setVal('full_name', data.data.name);
                    if(data.data.dob) setVal('dob', data.data.dob);
                    if(data.data.gender) setVal('gender', data.data.gender);
                    if(data.data.uid) setVal('aadhaar', data.data.uid);
                    log("✨ Form Auto-filled from Document.");
                } else {
                    log("❌ OCR Failed: " + data.message);
                }
            } catch(e) {
                hideLoading();
                log("❌ Upload Error: " + e);
            }
        }
        
        // Poll for logs every second
        setInterval(async () => {
            const res = await fetch('/get_logs');
            const data = await res.json();
            if (data.logs.length > 0) {
                data.logs.forEach(l => log(l));
            }
        }, 1000);
    </script>
</head>
<body onload="updateVaultView()">
    <div id="loading">🔮 Scanning Document... <br><small>Please Wait</small></div>

    <div class="container">
        <h1>🐂 JanSutra Command Center</h1>
        
        <div class="section-box" style="border-color: #ff9800; background: #fff3e0;">
            <h2>📸 Smart Scan (OCR)</h2>
            <p>Upload a clear image of Aadhaar or ID Card to auto-fill details.</p>
            <input type="file" id="doc_upload" accept="image/*" style="width: auto;">
            <button class="btn btn-orange" onclick="uploadDocument()">🔍 Scan & Auto-Fill</button>
        </div>

        <div class="section-box">
            <h2>📝 Personal Details (Jan Parichay)</h2>
            <div class="grid-row">
                <div><label>Full Name</label><input type="text" id="full_name"></div>
                <div><label>Father's Name</label><input type="text" id="father_name"></div>
            </div>
            <div class="grid-row">
                <div><label>Date of Birth</label><input type="text" id="dob" placeholder="YYYY-MM-DD"></div>
                <div><label>Gender</label><input type="text" id="gender"></div>
            </div>
            <div class="grid-row">
                <div><label>Aadhaar Number</label><input type="text" id="aadhaar"></div>
                <div><label>Mobile Number</label><input type="text" id="mobile"></div>
            </div>
            <div><label>Email ID</label><input type="text" id="email"></div>
        </div>

        <div class="section-box">
            <h2>🏠 Address Details</h2>
            <div class="grid-row">
                <div><label>Address Line 1</label><input type="text" id="address_line1"></div>
                <div><label>Address Line 2</label><input type="text" id="address_line2"></div>
            </div>
            <div class="grid-row">
                <div><label>Village</label><input type="text" id="village"></div>
                <div><label>District</label><input type="text" id="district"></div>
            </div>
            <div class="grid-row">
                <div><label>State</label><input type="text" id="state"></div>
                <div><label>Pincode (Auto-Detect)</label><input type="text" id="pincode" onblur="lookupPincode()"></div>
            </div>
        </div>

        <div class="section-box">
            <h2>🏦 Banking Details</h2>
            <div class="grid-row">
                <div><label>Account Holder</label><input type="text" id="account_holder"></div>
                <div><label>Account Number</label><input type="text" id="account_number"></div>
            </div>
            <div class="grid-row">
                <div><label>Bank Name</label><input type="text" id="bank_name"></div>
                <div><label>IFSC Code</label><input type="text" id="ifsc_code"></div>
            </div>
            <div><label>Branch Name</label><input type="text" id="branch_name"></div>
        </div>

        <div class="section-box">
            <h2>📑 Scheme Specifics</h2>
            <div class="grid-row">
                <div><label>Consumer Number (Electricity)</label><input type="text" id="consumer_id"></div>
                <div><label>Farmer ID (PM Kisan)</label><input type="text" id="farmer_id"></div>
            </div>
        </div>

        <button class="btn btn-pink" onclick="saveData()">💾 SAVE ALL DATA TO VAULT</button>

        <hr>
        <h2>🚀 Launchpad</h2>
        <div style="display: flex; gap: 10px;">
            <button class="btn btn-green" style="flex:1" onclick="startEngine('pm_kisan')">Run PM Kisan</button>
            <button class="btn btn-green" style="flex:1" onclick="startEngine('surya_ghar')">Run Surya Ghar</button>
        </div>

        <h3>📜 Live Operations Log</h3>
        <div class="log-box" id="logs">System Ready... Waiting for Command.</div>
        
        <details style="margin-top: 20px; cursor: pointer;">
            <summary>Show Raw Vault Data</summary>
            <pre id="vault-view" class="vault-preview">Loading...</pre>
        </details>
    </div>
</body>
</html>
"""

# --- LOGGING SYSTEM ---
log_buffer = []
def web_logger(msg):
    print(f"[ENGINE] {msg}")
    log_buffer.append(msg)

# --- ROUTES ---
@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/save_data', methods=['POST'])
def save_data():
    """
    Receives nested JSON:
    {
        "personal_details": {"full_name": "...", ...},
        "address_details": { ... },
        ...
    }
    """
    data = request.json
    for section, fields in data.items():
        if isinstance(fields, dict):
            for key, value in fields.items():
                if value: # Only save non-empty
                    vault.save_field(section, key, value)
    return jsonify({"status": "success", "message": "Vault Updated"})

@app.route('/get_vault')
def get_vault():
    return jsonify(vault.data)

@app.route('/get_logs')
def get_logs():
    global log_buffer
    logs = list(log_buffer)
    log_buffer = [] # Clear buffer after sending
    return jsonify({"logs": logs})

@app.route('/lookup_pincode')
def lookup_pincode():
    pincode = request.args.get('pincode')
    # MOCK DB for MVP (Can be replaced with real API later)
    # Common IN Pincodes
    mock_db = {
        "110001": {"district": "New Delhi", "state": "Delhi"},
        "302001": {"district": "Jaipur", "state": "Rajasthan"},
        "250345": {"district": "Baghpat", "state": "Uttar Pradesh"},
        "400001": {"district": "Mumbai", "state": "Maharashtra"},
        "500001": {"district": "Hyderabad", "state": "Telangana"},
        "600001": {"district": "Chennai", "state": "Tamil Nadu"}
    }
    
    result = mock_db.get(pincode)
    if result:
         return jsonify({"status": "success", "district": result['district'], "state": result['state']})
    else:
         return jsonify({"status": "not_found"}), 404

@app.route('/upload_doc', methods=['POST'])
def upload_doc():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file part"})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"})
        
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # PROCESS OCR
        try:
            extracted_data = ocr.process_document(filepath)
            if extracted_data:
                return jsonify({"status": "success", "data": extracted_data})
            else:
                 return jsonify({"status": "error", "message": "OCR returned empty data"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})

@app.route('/run_engine', methods=['POST'])
def run_engine():
    scheme_key = request.json.get('scheme')
    scheme_config = REAL_SCHEMES.get(scheme_key)
    
    if not scheme_config:
        return jsonify({"message": "❌ Invalid Scheme"}), 400

    # Run in separate thread to not block the server
    def thread_wrapper():
        asyncio.run(jan_sutra_main(scheme_config, web_logger))
    
    thread = threading.Thread(target=thread_wrapper)
    thread.start()
    
    return jsonify({"message": f"🐂 Bull dispatched for {scheme_config['name']}"})

if __name__ == '__main__':
    print("🌍 JanSutra Web Server starting on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
