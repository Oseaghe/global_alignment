let currentUser = null;

// Wait for DOM to load
document.addEventListener('DOMContentLoaded', function() {
    const imageUpload = document.getElementById('imageUpload');
    if (imageUpload) {
        imageUpload.addEventListener('change', function(e) {
            const file = e.target.files[0];
            const preview = document.getElementById('imagePreview');
            
            if (file) {
                const reader = new FileReader();
                reader.onload = function(event) {
                    preview.innerHTML = `<img src="${event.target.result}" alt="Preview">`;
                };
                reader.readAsDataURL(file);
            }
        });
    }
});

function setUser() {
    const username = document.getElementById('username').value.trim();
    if (!username) {
        alert('Enter username!');
        return;
    }
    currentUser = username;
    document.getElementById('userStatus').textContent = `Logged in as: ${username}`;
    document.getElementById('userStatus').classList.add('logged-in');
    alert(`Welcome, ${username}!`);
}

function switchTab(tabName, btn) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
    
    document.getElementById(tabName).classList.add('active');
    btn.classList.add('active');
}

function calculate() {
    if (!currentUser) {
        alert('Set username first!');
        return;
    }
    
    const measuredSize = document.getElementById('measuredSize').value.trim();
    const microscope = document.getElementById('microscope').value;
    const unit = document.getElementById('unit').value;
    const imageFile = document.getElementById('imageUpload').files[0];
    
    if (!measuredSize || isNaN(measuredSize) || measuredSize <= 0) {
        alert('Enter valid measured size!');
        return;
    }
    
    if (!microscope) {
        alert('Select microscope!');
        return;
    }
    
    if (!unit) {
        alert('Select unit!');
        return;
    }
    
    const formData = new FormData();
    formData.append('username', currentUser);
    formData.append('measured_size', measuredSize);
    formData.append('microscope_type', microscope);
    formData.append('output_unit', unit);
    if (imageFile) {
        formData.append('image', imageFile);
    }
    
    fetch('/api/calculate', {
        method: 'POST',
        body: formData
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }
        
        const html = `
            <div class="result-row">
                <span class="result-label">Measured Size:</span>
                <span class="result-value">${data.measured_size} mm</span>
            </div>
            <div class="result-row">
                <span class="result-label">Microscope:</span>
                <span class="result-value">${microscope}</span>
            </div>
            <div class="result-row">
                <span class="result-label">Magnification:</span>
                <span class="result-value">${data.magnification}x</span>
            </div>
            <div class="result-row">
                <span class="result-label">Real Size (mm):</span>
                <span class="result-value">${data.real_size_mm.toExponential(6)}</span>
            </div>
            <div class="final-result">
                🎯 Real Specimen Size: ${data.real_size.toExponential(6)} ${data.unit}
            </div>
        `;
        
        document.getElementById('resultsText').innerHTML = html;
        document.getElementById('results').classList.remove('hidden');
        alert('✓ Calculation saved!');
        document.getElementById('measuredSize').value = '';
    })
    .catch(e => alert('Error: ' + e));
}

function viewMyCalcs() {
    if (!currentUser) {
        alert('Set username first!');
        return;
    }
    
    fetch(`/api/history?username=${encodeURIComponent(currentUser)}&type=user`)
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }
        displayHistory(data.calculations, `Your Calculations (${currentUser})`);
    });
}

function viewAllCalcs() {
    fetch('/api/history?type=all')
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }
        displayHistory(data.calculations, 'All Calculations');
    });
}

function displayHistory(calcs, title) {
    let html = `<h4>${title}</h4>`;
    
    if (!calcs || calcs.length === 0) {
        html += '<p>No calculations found.</p>';
    } else {
        calcs.forEach(calc => {
            html += `
                <div class="history-item">
                    <h4>ID: ${calc.id}</h4>
                    <div class="history-detail">
                        <span class="history-label">User:</span>
                        <span>${calc.username}</span>
                    </div>
                    <div class="history-detail">
                        <span class="history-label">Timestamp:</span>
                        <span>${calc.timestamp}</span>
                    </div>
                    <div class="history-detail">
                        <span class="history-label">Measured:</span>
                        <span>${calc.measured_size} mm</span>
                    </div>
                    <div class="history-detail">
                        <span class="history-label">Microscope:</span>
                        <span>${calc.microscope_type}</span>
                    </div>
                    <div class="history-detail">
                        <span class="history-label">Magnification:</span>
                        <span>${calc.magnification}x</span>
                    </div>
                    <div class="history-detail">
                        <span class="history-label">Result:</span>
                        <span>${calc.real_size} ${calc.output_unit}</span>
                    </div>
                    <button class="delete-item-btn" onclick="deleteCalc(${calc.id})">Delete</button>
                </div>
            `;
        });
    }
    
    document.getElementById('historyList').innerHTML = html;
}

function deleteCalc(id) {
    if (!confirm('Delete this calculation?')) return;
    
    fetch('/api/delete', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id: id})
    })
    .then(r => r.json())
    .then(data => {
        alert('✓ Deleted!');
        viewAllCalcs();
    });
}

function clearAll() {
    if (!confirm('Delete ALL calculations? Cannot undo!')) return;
    
    fetch('/api/clear-all', {method: 'POST'})
    .then(r => r.json())
    .then(data => {
        alert('✓ All deleted!');
        document.getElementById('historyList').innerHTML = '<p>No calculations found.</p>';
    });
}
