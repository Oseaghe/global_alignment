from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


def needleman_wunsch(seq1, seq2, match_score, mismatch_score, gap_penalty):
    n, m = len(seq1), len(seq2)

    # dp[i][j] = best alignment score for seq2[0..i-1] vs seq1[0..j-1]
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    # arrows[i][j] = list of directions the best score came from
    #   'diag' = from dp[i-1][j-1]   (match or mismatch)
    #   'up'   = from dp[i-1][j]     (gap in seq1 / delete)
    #   'left' = from dp[i][j-1]     (gap in seq2 / insert)
    arrows = [[[] for _ in range(n + 1)] for _ in range(m + 1)]

    # ── Initialise first row (gap in seq2 for every seq1 char) ──────────
    for j in range(1, n + 1):
        dp[0][j] = j * gap_penalty
        arrows[0][j] = ['left']

    # ── Initialise first column (gap in seq1 for every seq2 char) ───────
    for i in range(1, m + 1):
        dp[i][0] = i * gap_penalty
        arrows[i][0] = ['up']

    # ── Fill the matrix ──────────────────────────────────────────────────
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            s = match_score if seq2[i - 1] == seq1[j - 1] else mismatch_score

            diag_val = dp[i - 1][j - 1] + s
            up_val   = dp[i - 1][j]     + gap_penalty
            left_val = dp[i][j - 1]     + gap_penalty

            best = max(diag_val, up_val, left_val)
            dp[i][j] = best

            dirs = []
            if diag_val == best:
                dirs.append('diag')
            if up_val == best:
                dirs.append('up')
            if left_val == best:
                dirs.append('left')
            arrows[i][j] = dirs

    # ── Traceback (greedy: prefer diag > up > left on ties) ─────────────
    al1, al2, path = [], [], []
    i, j = m, n

    while i > 0 or j > 0:
        path.append([i, j])
        d = (arrows[i][j] or ['diag'])[0]   # first listed direction wins
        if d == 'diag':
            al1.append(seq1[j - 1])
            al2.append(seq2[i - 1])
            i -= 1
            j -= 1
        elif d == 'up':
            al1.append('-')
            al2.append(seq2[i - 1])
            i -= 1
        else:                               # left
            al1.append(seq1[j - 1])
            al2.append('-')
            j -= 1

    path.append([0, 0])

    al1 = list(reversed(al1))
    al2 = list(reversed(al2))
    match_chars = []
    for c1, c2 in zip(al1, al2):
        if c1 == c2 and c1 != '-':
            match_chars.append('|')
        elif c1 == '-' or c2 == '-':
            match_chars.append(' ')
        else:
            match_chars.append('.')

    # Count stats
    matches    = sum(1 for c in match_chars if c == '|')
    mismatches = sum(1 for c in match_chars if c == '.')
    gaps       = sum(1 for c in match_chars if c == ' ')

    # ── Build per-cell info for interactive tooltips ─────────────────────
    cell_info = []
    for ii in range(m + 1):
        row = []
        for jj in range(n + 1):
            if ii == 0 and jj == 0:
                info = {'type': 'origin'}

            elif ii == 0:
                info = {
                    'type': 'init',
                    'axis': 'row',
                    'from_val': dp[ii][jj - 1],
                    'gap': gap_penalty,
                    'result': dp[ii][jj],
                }

            elif jj == 0:
                info = {
                    'type': 'init',
                    'axis': 'col',
                    'from_val': dp[ii - 1][jj],
                    'gap': gap_penalty,
                    'result': dp[ii][jj],
                }

            else:
                s = match_score if seq2[ii - 1] == seq1[jj - 1] else mismatch_score
                is_match = seq2[ii - 1] == seq1[jj - 1]
                dv = dp[ii - 1][jj - 1] + s
                uv = dp[ii - 1][jj]     + gap_penalty
                lv = dp[ii][jj - 1]     + gap_penalty
                best = dp[ii][jj]

                info = {
                    'type':       'fill',
                    'seq1_char':  seq1[jj - 1],
                    'seq2_char':  seq2[ii - 1],
                    'is_match':   is_match,
                    'score_used': s,
                    'candidates': [
                        {
                            'direction': 'diag',
                            'symbol':    '↖',
                            'label':     f'Diagonal — {seq2[ii-1]} vs {seq1[jj-1]}',
                            'from_cell': [ii - 1, jj - 1],
                            'from_val':  dp[ii - 1][jj - 1],
                            'score':     s,
                            'score_tag': 'match' if is_match else 'mismatch',
                            'result':    dv,
                            'winner':    dv == best,
                        },
                        {
                            'direction': 'up',
                            'symbol':    '↑',
                            'label':     'Up — gap inserted in Seq 1',
                            'from_cell': [ii - 1, jj],
                            'from_val':  dp[ii - 1][jj],
                            'score':     gap_penalty,
                            'score_tag': 'gap',
                            'result':    uv,
                            'winner':    uv == best,
                        },
                        {
                            'direction': 'left',
                            'symbol':    '←',
                            'label':     'Left — gap inserted in Seq 2',
                            'from_cell': [ii, jj - 1],
                            'from_val':  dp[ii][jj - 1],
                            'score':     gap_penalty,
                            'score_tag': 'gap',
                            'result':    lv,
                            'winner':    lv == best,
                        },
                    ],
                }
            row.append(info)
        cell_info.append(row)

    return {
        'matrix':      dp,
        'arrows':      arrows,
        'path':        path,
        'aligned1':    al1,
        'aligned2':    al2,
        'match_chars': match_chars,
        'score':       dp[m][n],
        'seq1':        seq1,
        'seq2':        seq2,
        'cell_info':   cell_info,
        'stats': {
            'matches':    matches,
            'mismatches': mismatches,
            'gaps':       gaps,
            'length':     len(al1),
        },
        'params': {
            'match':    match_score,
            'mismatch': mismatch_score,
            'gap':      gap_penalty,
        },
    }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/align', methods=['POST'])
def align():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON data provided'}), 400

    seq1 = data.get('seq1', '').upper().strip()
    seq2 = data.get('seq2', '').upper().strip()

    if not seq1 or not seq2:
        return jsonify({'error': 'Please provide both sequences.'}), 400

    invalid = [c for c in seq1 + seq2 if not c.isalpha()]
    if invalid:
        return jsonify({'error': f'Sequences must contain only letters. Found: {set(invalid)}'}), 400

    if len(seq1) > 20 or len(seq2) > 20:
        return jsonify({'error': 'Keep sequences ≤ 20 characters for a clear visualisation.'}), 400

    try:
        match    = int(data.get('match',    1))
        mismatch = int(data.get('mismatch', -1))
        gap      = int(data.get('gap',      -2))
    except (ValueError, TypeError):
        return jsonify({'error': 'Match / Mismatch / Gap must be integers.'}), 400

    result = needleman_wunsch(seq1, seq2, match, mismatch, gap)
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
