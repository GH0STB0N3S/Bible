"""Marks the words of Jesus in the BSB using the WEB's markup as a guide.

The BSB source has no words-of-Jesus markup. Where a WEB verse is entirely
Jesus speaking, the whole BSB verse is marked. Where only part is, each
quoted passage of the BSB verse is marked if its words match the WEB's
Jesus text better than the WEB's narration.
"""
import json, re, sys
J_OPEN, J_CLOSE = "\u0001", "\u0002"
WORD = re.compile(r"[a-z']+")

def split_web(verse):
    jesus, other = [], []
    for index, part in enumerate(re.split('[' + J_OPEN + J_CLOSE + ']', verse)):
        (jesus if index % 2 else other).append(part)
    return ' '.join(jesus), ' '.join(other)

def words(text): return set(WORD.findall(text.lower().replace('’', "'")))

def quoted_spans(text):
    """(start, end) of every “…” passage; an unmatched mark runs to the verse edge."""
    spans, start = [], None
    for match in re.finditer('[“”]', text):
        if match.group() == '“':
            if start is None: start = match.start()
        else:
            spans.append((0 if start is None else start, match.end())); start = None
    if start is not None: spans.append((start, len(text)))
    return spans

def mark_verse(bsb, web):
    if J_OPEN not in web or not bsb: return bsb
    jesus, other = split_web(web)
    if not other.strip(' “”‘’'): return J_OPEN + bsb + J_CLOSE
    jesus_words, other_words = words(jesus), words(other)
    out, cursor = '', 0
    for start, end in quoted_spans(bsb):
        segment = words(bsb[start:end])
        if not segment: continue
        if len(segment & jesus_words) > len(segment & other_words):
            out += bsb[cursor:start] + J_OPEN + bsb[start:end] + J_CLOSE; cursor = end
    return out + bsb[cursor:]

if __name__ == '__main__':
    bsb, web = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    marked = 0
    for book_b, book_w in zip(bsb, web):
        for chapter_b, chapter_w in zip(book_b['chapters'], book_w['chapters']):
            for index, verse in enumerate(chapter_b):
                if index < len(chapter_w):
                    chapter_b[index] = mark_verse(verse, chapter_w[index]); marked += J_OPEN in chapter_b[index]
    json.dump(bsb, open(sys.argv[3], 'w'), ensure_ascii=False, separators=(',', ':'))
    print('verses with words of Jesus:', marked, 'WEB has', sum(J_OPEN in v for b in web for c in b['chapters'] for v in c))
