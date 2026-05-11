"""
Fix bidi text ordering issues in 2023 Korean exam PDF extraction.

Problem: When (English name/term) appears at END of a line, it was displaced
from its original position earlier in the line.

Pattern to fix:
  "코클리 의 상업주의에 관한 (J. Coakley)"
  → "코클리(J. Coakley)의 상업주의에 관한"

Signal: Korean word + SPACE + particle (의/가/이/는 etc.) is anomalous.
In Korean, particles attach directly to words with no space.
"""
import re
import sys

def is_latin_only(text):
    return not bool(re.search(r'[가-힣]', text))

def collect_trailing_parens(line):
    """
    Strip closed Latin-only (...) groups from end of line.
    Returns (rest_of_line, [paren_contents_in_order])
    """
    rest = line.rstrip()
    trailing = []

    while True:
        m = re.search(r'\s+\(([^)]+)\)$', rest)
        if m and is_latin_only(m.group(1)):
            trailing.insert(0, m.group(1))
            rest = rest[:m.start()]
        else:
            break

    return rest, trailing

PARTICLE = r'(의|가|이|는|은|와|과|를|을|에|로|도)'

def find_name_particle_matches(text):
    """
    Find [Korean/Latin word] + SPACE + [particle] — the anomalous gap.
    """
    pattern = r'([가-힣A-Za-z]+)\s+' + PARTICLE + r'(?=\s)'
    return list(re.finditer(pattern, text))

def fix_line(line):
    rest, trailing = collect_trailing_parens(line)

    if not trailing:
        return line

    matches = find_name_particle_matches(rest)
    if not matches:
        return line

    n = len(trailing)

    if n == 1:
        m = matches[-1]
        name, particle = m.group(1), m.group(2)
        eng = trailing[0]
        return rest[:m.start()] + name + '(' + eng + ')' + particle + rest[m.end():]

    elif n == 2:
        if len(matches) < 2:
            return line
        m1, m2 = matches[-2], matches[-1]
        eng1, eng2 = trailing[0], trailing[1]
        name1, particle1 = m1.group(1), m1.group(2)
        name2, particle2 = m2.group(1), m2.group(2)

        # Replace right-to-left to keep positions valid
        fixed = rest[:m2.start()] + name2 + '(' + eng2 + ')' + particle2 + rest[m2.end():]
        fixed = fixed[:m1.start()] + name1 + '(' + eng1 + ')' + particle1 + fixed[m1.end():]
        return fixed

    return line


def main():
    input_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    fixed_lines = []
    changed = 0

    for i, line in enumerate(lines):
        fixed = fix_line(line)
        if fixed != line:
            changed += 1
            print(f"L{i+1}: {line.strip()}")
            print(f"   → {fixed.strip()}")
            print()
        fixed_lines.append(fixed)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(fixed_lines))

    print(f"총 {changed}줄 수정 → {output_path}")


if __name__ == '__main__':
    main()
