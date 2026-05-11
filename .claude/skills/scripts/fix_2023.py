import os
import re
import pymupdf


def normalize_text(text: str) -> str:
    text = re.sub(r'보기\s*<\s*>\s*\.', '<보기>.', text)
    text = re.sub(r'(보기\S*)\s*<\s*>', r'<\1>', text)
    text = re.sub(r'\s*<\s*>\s*', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    # 숫자/영문자와 한글 사이 불필요한 공백 제거
    text = re.sub(r'(\d)\s+(급|년도|년|월|일|개|면|형|류|도)', r'\1\2', text)
    text = re.sub(r'([A-Z])\s+(형)', r'\1\2', text)
    # 뒤로 밀린 숫자 앞으로 이동
    text = re.sub(r'(년도\s+)(급류\s+체육지도자)\s+(\d+)\s+(필기시험)', r'\1\3\2 \4', text)
    text = re.sub(r'(개)\s+(과목)\s+(\d+)', r'\3\1 \2', text)
    return text.strip()


def merge_blocks(blocks: list, y_threshold: float = 5.0) -> list:
    if not blocks:
        return []

    groups = []
    current_group = [blocks[0]]
    for b in blocks[1:]:
        if abs(b['y0'] - current_group[0]['y0']) <= y_threshold:
            current_group.append(b)
        else:
            groups.append(current_group)
            current_group = [b]
    groups.append(current_group)

    merged = []
    for group in groups:
        group.sort(key=lambda b: b['x0'])
        text = ' '.join(b['text'].strip() for b in group if b['text'].strip())
        y0 = group[0]['y0']
        merged.append({'y0': y0, 'text': text})

    return merged


def extract_blocks_sorted(page) -> list:
    """span을 x0 기준으로 정렬해 블록 텍스트를 재구성한다."""
    mid = page.rect.width / 2
    data = page.get_text('dict')
    entries = []

    for block in data['blocks']:
        if 'lines' not in block:
            continue
        bx0, by0 = block['bbox'][0], block['bbox'][1]

        # 블록 내 모든 span을 (y0, x0) 기준 정렬 후 텍스트 재조합
        spans = []
        for line in block['lines']:
            for span in line['spans']:
                sx0, sy0 = span['bbox'][0], span['bbox'][1]
                spans.append({'x0': sx0, 'y0': sy0, 'text': span['text']})

        spans.sort(key=lambda s: (round(s['y0']), s['x0']))
        text = ' '.join(s['text'] for s in spans if s['text'].strip())

        if not text.strip():
            continue

        entries.append({'x0': bx0, 'y0': by0, 'text': text})

    return entries, mid


def fix_2023():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(script_dir, '../../../pdf', '2023년2급류스포츠지도사A형문제지KSPO.pdf')
    doc = pymupdf.open(pdf_path)

    full_text = ''
    for page_num, page in enumerate(doc, start=1):
        entries, mid = extract_blocks_sorted(page)

        left = sorted([e for e in entries if e['x0'] < mid], key=lambda b: b['y0'])
        right = sorted([e for e in entries if e['x0'] >= mid], key=lambda b: b['y0'])

        left_merged = merge_blocks(left)
        right_merged = merge_blocks(right)

        full_text += f'\n--- page {page_num} ---\n'
        full_text += '[LEFT]\n'
        full_text += '\n'.join(normalize_text(b['text']) for b in left_merged)
        full_text += '\n[RIGHT]\n'
        full_text += '\n'.join(normalize_text(b['text']) for b in right_merged)
        full_text += '\n'

    out_path = os.path.join(script_dir, 'txt/output', '2023년2급류스포츠지도사A형문제지KSPO.txt')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(full_text)

    print(f'저장 완료 → {out_path}')


if __name__ == '__main__':
    fix_2023()
