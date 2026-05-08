let detectedSequenceType = null;
let currentSequence = null;

// Drag and drop
const dropZone = document.getElementById('dropZone');

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('drag-over');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        readFile(files[0]);
    }
});

// File upload
document.getElementById('fileUpload').addEventListener('change', function(e) {
    if (e.target.files.length > 0) {
        readFile(e.target.files[0]);
    }
});

function readFile(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
        document.getElementById('sequenceInput').value = e.target.result;
    };
    reader.readAsText(file);
}

function analyzeSequence() {
    const sequence = document.getElementById('sequenceInput').value.trim();
    const errorDiv = document.getElementById('analysisError');
    
    if (!sequence) {
        errorDiv.textContent = 'Please enter or upload a sequence';
        errorDiv.classList.remove('hidden');
        return;
    }
    
    errorDiv.classList.add('hidden');
    
    const formData = new FormData();
    formData.append('sequence', sequence);
    
    fetch('/api/analyze', {
        method: 'POST',
        body: formData
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            errorDiv.textContent = data.error;
            errorDiv.classList.remove('hidden');
            return;
        }
        
        currentSequence = data.original_sequence;
        detectedSequenceType = data.sequence_type;
        
        displayDetection(data);
        
        if (data.sequence_type === 'DNA') {
            showDNAStrandSelection();
        } else if (data.sequence_type === 'RNA') {
            // Directly show transcription (which is just the sequence itself)
            showResults(data);
        }
    })
    .catch(err => {
        errorDiv.textContent = 'Error: ' + err;
        errorDiv.classList.remove('hidden');
    });
}

function displayDetection(data) {
    document.getElementById('detectionResult').textContent = 
        `This is ${data.sequence_type}`;
    document.getElementById('detectionExplanation').textContent = 
        data.detection_explanation;
    
    document.getElementById('resultsSection').classList.remove('hidden');
}

function showDNAStrandSelection() {
    document.getElementById('strandSection').classList.remove('hidden');
}

function proceedTranscription() {
    const strandType = document.querySelector('input[name="strandType"]:checked').value;
    
    const payload = {
        sequence: currentSequence,
        strand_type: strandType
    };
    
    fetch('/api/transcribe', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            alert('Error: ' + data.error);
            return;
        }
        showResults(data);
    });
}

function showResults(data) {
    // Transcription
    if (data.mrna_sequence) {
        document.getElementById('dnaSeq').textContent = data.original_sequence || currentSequence;
        document.getElementById('mrnaSeq').textContent = data.mrna_sequence;
        document.getElementById('transcriptionExplanation').textContent = data.transcription_explanation;
        document.getElementById('transcriptionBlock').classList.remove('hidden');
    }
    
    // Translation
    if (data.codons && data.codons.length > 0) {
        let codonHtml = '<table><tr><th>Codon</th><th>Amino Acid</th></tr>';
        data.codons.forEach(c => {
            codonHtml += `<tr><td>${c.codon}</td><td>${c.amino_acid}</td></tr>`;
        });
        codonHtml += '</table>';
        
        document.querySelector('.codon-table').innerHTML = codonHtml;
        document.getElementById('translationExplanation').textContent = data.translation_explanation;
        document.getElementById('translationBlock').classList.remove('hidden');
    }
    
    // Amino acids
    if (data.amino_acid_details && data.amino_acid_details.length > 0) {
        const chain = data.amino_acids.map(aa => aa === '*' ? 'STOP' : aa).join('-');
        document.getElementById('aminoChain').textContent = chain;
        
        let tableHtml = '<tr><th>Code</th><th>Name</th><th>Abbreviation</th></tr>';
        data.amino_acid_details.forEach(aa => {
            tableHtml += `<tr><td>${aa.code}</td><td>${aa.name}</td><td>${aa.abbreviation}</td></tr>`;
        });
        document.getElementById('aminoTable').innerHTML = tableHtml;
        
        document.getElementById('aminoExplanation').textContent = data.amino_explanation;
        document.getElementById('aminoBlock').classList.remove('hidden');
    }
    
    // Protein & Database
    if (data.protein_sequence) {
        document.getElementById('proteinSeq').textContent = data.protein_sequence;
        document.getElementById('proteinExplanation').textContent = data.protein_explanation;
        
        const resultsDiv = document.getElementById('databaseResults');
        if (data.database_results && data.database_results.length > 0) {
            let html = '';
            data.database_results.forEach(r => {
                html += `
                    <div class="result-item">
                        <h5>${r.name}</h5>
                        <p><span class="label">Organism:</span> ${r.organism}</p>
                        <p><span class="label">Function:</span> ${r.function}</p>
                    </div>
                `;
            });
            resultsDiv.innerHTML = html;
        } else {
            resultsDiv.innerHTML = '<p>No database results found for this sequence.</p>';
        }
        
        document.getElementById('proteinBlock').classList.remove('hidden');
    }
}
