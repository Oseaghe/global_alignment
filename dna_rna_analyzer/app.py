"""
DNA/RNA Sequence Analyzer
Analyzes DNA/RNA sequences through transcription, translation, and protein identification
"""

from flask import Flask, render_template, request, jsonify
from pathlib import Path
import re
import requests

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Genetic code (codon to amino acid mapping)
GENETIC_CODE = {
    'ATA':'I', 'ATC':'I', 'ATT':'I', 'ATG':'M',
    'ACA':'T', 'ACC':'T', 'ACG':'T', 'ACT':'T',
    'AAC':'N', 'AAT':'N', 'AAA':'K', 'AAG':'K',
    'AGC':'S', 'AGT':'S', 'AGA':'R', 'AGG':'R',
    'CTA':'L', 'CTC':'L', 'CTG':'L', 'CTT':'L',
    'CCA':'P', 'CCC':'P', 'CCG':'P', 'CCT':'P',
    'CAC':'H', 'CAT':'H', 'CAA':'Q', 'CAG':'Q',
    'CGA':'R', 'CGC':'R', 'CGG':'R', 'CGT':'R',
    'GTA':'V', 'GTC':'V', 'GTG':'V', 'GTT':'V',
    'GCA':'A', 'GCC':'A', 'GCG':'A', 'GCT':'A',
    'GAC':'D', 'GAT':'D', 'GAA':'E', 'GAG':'E',
    'GGA':'G', 'GGC':'G', 'GGG':'G', 'GGT':'G',
    'TCA':'S', 'TCC':'S', 'TCG':'S', 'TCT':'S',
    'TTC':'F', 'TTT':'F', 'TTA':'L', 'TTG':'L',
    'TAC':'Y', 'TAT':'Y', 'TAA':'*', 'TAG':'*',
    'TGC':'C', 'TGT':'C', 'TGA':'*', 'TGG':'W',
    'UUA':'L', 'UUG':'L', 'UUC':'F', 'UUU':'F',
    'UCA':'S', 'UCC':'S', 'UCG':'S', 'UCU':'S',
    'UAC':'Y', 'UAU':'Y', 'UAA':'*', 'UAG':'*',
    'UGA':'*', 'UGG':'W', 'UGC':'C', 'UGU':'C',
    'CUA':'L', 'CUC':'L', 'CUG':'L', 'CUU':'L',
    'CCA':'P', 'CCC':'P', 'CCG':'P', 'CCU':'P',
    'CAC':'H', 'CAU':'H', 'CAA':'Q', 'CAG':'Q',
    'CGA':'R', 'CGC':'R', 'CGG':'R', 'CGU':'R',
    'AUA':'I', 'AUC':'I', 'AUU':'I', 'AUG':'M',
    'ACA':'T', 'ACC':'T', 'ACG':'T', 'ACU':'T',
    'AAC':'N', 'AAU':'N', 'AAA':'K', 'AAG':'K',
    'AGA':'R', 'AGC':'S', 'AGG':'R', 'AGU':'S',
    'GUA':'V', 'GUC':'V', 'GUG':'V', 'GUU':'V',
    'GCA':'A', 'GCC':'A', 'GCG':'A', 'GCU':'A',
    'GAC':'D', 'GAU':'D', 'GAA':'E', 'GAG':'E',
    'GGA':'G', 'GGC':'G', 'GGG':'G', 'GGU':'G',
}

AMINO_ACID_NAMES = {
    'A': ('Alanine', 'Ala'),
    'C': ('Cysteine', 'Cys'),
    'D': ('Aspartic acid', 'Asp'),
    'E': ('Glutamic acid', 'Glu'),
    'F': ('Phenylalanine', 'Phe'),
    'G': ('Glycine', 'Gly'),
    'H': ('Histidine', 'His'),
    'I': ('Isoleucine', 'Ile'),
    'K': ('Lysine', 'Lys'),
    'L': ('Leucine', 'Leu'),
    'M': ('Methionine', 'Met'),
    'N': ('Asparagine', 'Asn'),
    'P': ('Proline', 'Pro'),
    'Q': ('Glutamine', 'Gln'),
    'R': ('Arginine', 'Arg'),
    'S': ('Serine', 'Ser'),
    'T': ('Threonine', 'Thr'),
    'V': ('Valine', 'Val'),
    'W': ('Tryptophan', 'Trp'),
    'Y': ('Tyrosine', 'Tyr'),
    '*': ('Stop', 'Stop'),
}

def clean_sequence(seq):
    """Remove whitespace and special characters from sequence"""
    return ''.join(seq.upper().split())

def detect_sequence_type(seq):
    """Detect if sequence is DNA or RNA"""
    seq = clean_sequence(seq)
    
    dna_chars = set('ATGC')
    rna_chars = set('AUGC')
    
    seq_set = set(seq)
    
    # Check for invalid characters
    if not seq_set.issubset(dna_chars | rna_chars):
        invalid_chars = seq_set - (dna_chars | rna_chars)
        return {
            'type': 'invalid',
            'explanation': f'Invalid characters found: {", ".join(sorted(invalid_chars))}. DNA/RNA only contain A, T/U, G, C.'
        }
    
    # Check if DNA or RNA
    has_t = 'T' in seq_set
    has_u = 'U' in seq_set
    
    if has_t and not has_u:
        return {
            'type': 'DNA',
            'explanation': 'This sequence contains Thymine (T) but not Uracil (U), so it is DNA. DNA is the molecule that stores genetic information in cells.'
        }
    elif has_u and not has_t:
        return {
            'type': 'RNA',
            'explanation': 'This sequence contains Uracil (U) but not Thymine (T), so it is RNA. RNA is a messenger molecule that carries instructions from DNA.'
        }
    else:
        return {
            'type': 'ambiguous',
            'explanation': 'Cannot determine if DNA or RNA. Please use either T (for DNA) or U (for RNA), not both.'
        }

def transcribe_dna(dna_seq, strand_type):
    """Transcribe DNA to mRNA"""
    dna_seq = clean_sequence(dna_seq)
    
    if strand_type == 'coding':
        # Coding strand → same as mRNA (except T→U)
        mrna = dna_seq.replace('T', 'U')
        explanation = f'Coding strand: {dna_seq} → mRNA: {mrna}. The mRNA sequence is identical to the coding strand, with Thymine (T) replaced by Uracil (U).'
    else:  # template
        # Template strand → complement and reverse, T→U
        complement = {'A': 'U', 'T': 'A', 'G': 'C', 'C': 'G'}
        mrna = ''.join(complement[base] for base in reversed(dna_seq))
        explanation = f'Template strand: {dna_seq} → mRNA: {mrna}. We read the template strand backwards and replace each base with its complement (A↔U, G↔C).'
    
    return {
        'mrna': mrna,
        'explanation': explanation
    }

def translate_mrna(mrna_seq):
    """Translate mRNA to amino acids"""
    mrna_seq = clean_sequence(mrna_seq)
    
    # Find start codon
    start_idx = mrna_seq.find('AUG')
    if start_idx == -1:
        return {'error': 'No start codon (AUG) found'}
    
    mrna_seq = mrna_seq[start_idx:]
    
    codons = []
    amino_acids = []
    
    for i in range(0, len(mrna_seq) - 2, 3):
        codon = mrna_seq[i:i+3]
        if len(codon) == 3:
            aa = GENETIC_CODE.get(codon, 'X')
            codons.append({'codon': codon, 'amino_acid': aa})
            amino_acids.append(aa)
            
            if aa == '*':  # Stop codon
                break
    
    explanation = 'Translation reads the mRNA in groups of three bases called codons. Each codon specifies which amino acid to add to the growing protein chain. Translation stops at a stop codon (*).'
    
    return {
        'codons': codons,
        'amino_acids': amino_acids,
        'explanation': explanation
    }

def search_uniprot(protein_seq):
    """Search UniProt for similar proteins"""
    try:
        # Remove stop codon
        protein_seq = protein_seq.replace('*', '')
        
        if len(protein_seq) < 10:
            return {'results': [], 'note': 'Sequence too short for database search'}
        
        # Query UniProt with BLAST-like search
        url = 'https://www.uniprot.org/uniprot/'
        params = {
            'query': f'sequence:{protein_seq}',
            'format': 'json',
            'limit': 5
        }
        
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            results = []
            
            for entry in data.get('results', [])[:3]:
                results.append({
                    'name': entry.get('id', 'Unknown'),
                    'organism': entry.get('organism', 'Unknown'),
                    'function': entry.get('comments', [{}])[0].get('texts', [{}])[0].get('text', 'No description')[:200]
                })
            
            return {'results': results}
        else:
            return {'results': [], 'note': 'Database search unavailable'}
    except:
        return {'results': [], 'note': 'Could not connect to database'}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze():
    try:
        sequence = request.form.get('sequence', '').strip()
        
        if not sequence:
            return jsonify({'error': 'Please enter or upload a sequence'}), 400
        
        # Detect sequence type
        detection = detect_sequence_type(sequence)
        
        if detection['type'] not in ['DNA', 'RNA']:
            return jsonify({'error': detection['explanation']}), 400
        
        result = {
            'sequence_type': detection['type'],
            'detection_explanation': detection['explanation'],
            'original_sequence': clean_sequence(sequence)
        }
        
        # If DNA, ask for strand type (handled in frontend)
        if detection['type'] == 'DNA':
            return jsonify(result)
        
        # If RNA, go straight to translation
        if detection['type'] == 'RNA':
            mrna_seq = clean_sequence(sequence)
            translation = translate_mrna(mrna_seq)
            
            if 'error' in translation:
                return jsonify({'error': translation['error']}), 400
            
            result['mrna_sequence'] = mrna_seq
            result['transcription_explanation'] = 'This is already mRNA, so no transcription step is needed.'
            result['codons'] = translation['codons']
            result['amino_acids'] = translation['amino_acids']
            result['translation_explanation'] = translation['explanation']
            
            # Protein sequence
            protein_seq = ''.join(translation['amino_acids'])
            result['protein_sequence'] = protein_seq
            
            # Amino acids info
            result['amino_acid_details'] = []
            for aa in translation['amino_acids']:
                if aa in AMINO_ACID_NAMES:
                    name, abbr = AMINO_ACID_NAMES[aa]
                    result['amino_acid_details'].append({
                        'code': aa,
                        'name': name,
                        'abbreviation': abbr
                    })
            
            result['amino_explanation'] = 'Amino acids are the building blocks of proteins. They link together to form a chain called a polypeptide. The sequence and order of amino acids determine the protein\'s structure and function.'
            
            # Search database
            protein_search = search_uniprot(protein_seq)
            result['database_results'] = protein_search.get('results', [])
            result['protein_explanation'] = 'A protein is formed when the polypeptide chain folds into a 3D structure. This structure allows it to perform specific functions in cells. The database search shows real proteins with similar sequences from living organisms.'
            
            return jsonify(result)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/transcribe', methods=['POST'])
def transcribe():
    try:
        data = request.get_json()
        sequence = data.get('sequence', '').strip()
        strand_type = data.get('strand_type', 'coding')
        
        if not sequence:
            return jsonify({'error': 'No sequence provided'}), 400
        
        transcription = transcribe_dna(sequence, strand_type)
        
        # Translate the mRNA
        translation = translate_mrna(transcription['mrna'])
        
        if 'error' in translation:
            return jsonify({'error': translation['error']}), 400
        
        result = {
            'mrna_sequence': transcription['mrna'],
            'transcription_explanation': transcription['explanation'],
            'codons': translation['codons'],
            'amino_acids': translation['amino_acids'],
            'translation_explanation': translation['explanation']
        }
        
        # Protein sequence
        protein_seq = ''.join(translation['amino_acids'])
        result['protein_sequence'] = protein_seq
        
        # Amino acids info
        result['amino_acid_details'] = []
        for aa in translation['amino_acids']:
            if aa in AMINO_ACID_NAMES:
                name, abbr = AMINO_ACID_NAMES[aa]
                result['amino_acid_details'].append({
                    'code': aa,
                    'name': name,
                    'abbreviation': abbr
                })
        
        result['amino_explanation'] = 'Amino acids are the building blocks of proteins. They link together to form a chain called a polypeptide. The sequence and order of amino acids determine the protein\'s structure and function.'
        
        # Search database
        protein_search = search_uniprot(protein_seq)
        result['database_results'] = protein_search.get('results', [])
        result['protein_explanation'] = 'A protein is formed when the polypeptide chain folds into a 3D structure. This structure allows it to perform specific functions in cells. The database search shows real proteins with similar sequences from living organisms.'
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
