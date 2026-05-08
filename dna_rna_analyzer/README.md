# DNA/RNA Sequence Analyzer

## Features
- **Sequence Input**: Type, paste, upload, or drag-drop sequences
- **Type Detection**: Automatically detects DNA or RNA
- **DNA Transcription**: Converts DNA to mRNA (handles both strands)
- **Translation**: Converts mRNA codons to amino acids
- **Protein Analysis**: Shows polypeptide chain composition
- **Database Search**: Queries UniProt for similar proteins

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
python app.py
```

Then visit: **http://localhost:5001**

## How It Works

1. **Input Sequence** - DNA or RNA
2. **Detect Type** - Identifies DNA (has T) vs RNA (has U)
3. **Transcribe** - If DNA, converts to mRNA
4. **Translate** - Reads mRNA in triplet codons
5. **Show Amino Acids** - Lists polypeptide chain
6. **Find Proteins** - Searches database for matches

## Example Sequences

### DNA (Coding Strand)
```
ATGAAATTTGCATAGCTAG
```

### RNA
```
AUGAAAUUUGCAUAGCUAG
```
