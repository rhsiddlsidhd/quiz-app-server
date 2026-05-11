import os
import re
import pymupdf


def normalize_text(text: str) -> str:
    text = re.sub(r'보기\s*<\s*>\s*\.', '<보기>.', text)
    text = re.sub(r'(보기\S*)\s*<\s*>', r'<\1>', text)
    text = re.sub(r'\s*<\s*>\s*', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def merge_blocks(blocks: list, y_threshold: float = 5.0) -> list:
    """같은 y좌표 근처의 블록을 x순서로 병합해 한 줄로 만든다."""
    if not blocks:
        return []

    # y0 기준 그룹화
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
        text = ' '.join(b['text'].replace('\n', ' ').strip() for b in group if b['text'].strip())
        y0 = group[0]['y0']
        merged.append({'y0': y0, 'text': text})

    return merged


def pdf_to_txt(file_name: str):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_path = os.path.join(script_dir, '../../../pdf', f'{file_name}.pdf')
    doc = pymupdf.open(pdf_path)

    full_text = ''
    for page_num, page in enumerate(doc, start=1):
        mid = page.rect.width / 2
        raw_blocks = page.get_text('blocks')

        left, right = [], []
        for b in raw_blocks:
            x0, y0, x1, y1, text, *_ = b
            if not text.strip():
                continue
            entry = {'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1, 'text': text}
            if x0 < mid:
                left.append(entry)
            else:
                right.append(entry)

        left.sort(key=lambda b: b['y0'])
        right.sort(key=lambda b: b['y0'])

        left_merged = merge_blocks(left)
        right_merged = merge_blocks(right)

        full_text += f'\n--- page {page_num} ---\n'
        full_text += '[LEFT]\n'
        full_text += '\n'.join(normalize_text(b['text']) for b in left_merged)
        full_text += '\n[RIGHT]\n'
        full_text += '\n'.join(normalize_text(b['text']) for b in right_merged)
        full_text += '\n'

    txt_file_path = os.path.join(script_dir, 'txt/output', f'{file_name}.txt')
    os.makedirs(os.path.dirname(txt_file_path), exist_ok=True)
    with open(txt_file_path, 'w', encoding='utf-8') as f:
        f.write(full_text)

    print(f'저장 완료 → {txt_file_path}')


if __name__ == "__main__":
    files = ['2025_Level2_SportsInstructor_Exam','2021 2급 스포츠지도사 필기시험 A형','3. 2024년 2급류 스포츠지도사 필기시험 A형(KSPO)','2023년2급류스포츠지도사A형문제지KSPO','2022년 2급류 스포츠지도사 필기시험 A형(게시)','2022년 2급류 스포츠지도사 필기시험 A형(게시)','04 2019년 2급 생활스포츠지도사 필기시험 A형']
    
    for file in files:
        pdf_to_txt(file)
    
