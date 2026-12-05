"""Turns open-bibles USFX/OSIS files into compact JSON for the app.

Output per translation: {"id","name","license","books":[{"id","name","chapters":[[verse,...],...]}]}
A verse is a string; words of Jesus are wrapped in \u0001 ... \u0002. Missing verses are "".
"""
import json, re, sys, xml.etree.ElementTree as ET

BOOKS = [
 ("GEN","Gen","Genesis"),("EXO","Exod","Exodus"),("LEV","Lev","Leviticus"),("NUM","Num","Numbers"),("DEU","Deut","Deuteronomy"),
 ("JOS","Josh","Joshua"),("JDG","Judg","Judges"),("RUT","Ruth","Ruth"),("1SA","1Sam","1 Samuel"),("2SA","2Sam","2 Samuel"),
 ("1KI","1Kgs","1 Kings"),("2KI","2Kgs","2 Kings"),("1CH","1Chr","1 Chronicles"),("2CH","2Chr","2 Chronicles"),("EZR","Ezra","Ezra"),
 ("NEH","Neh","Nehemiah"),("EST","Esth","Esther"),("JOB","Job","Job"),("PSA","Ps","Psalms"),("PRO","Prov","Proverbs"),
 ("ECC","Eccl","Ecclesiastes"),("SNG","Song","Song of Songs"),("ISA","Isa","Isaiah"),("JER","Jer","Jeremiah"),("LAM","Lam","Lamentations"),
 ("EZK","Ezek","Ezekiel"),("DAN","Dan","Daniel"),("HOS","Hos","Hosea"),("JOL","Joel","Joel"),("AMO","Amos","Amos"),
 ("OBA","Obad","Obadiah"),("JON","Jonah","Jonah"),("MIC","Mic","Micah"),("NAM","Nah","Nahum"),("HAB","Hab","Habakkuk"),
 ("ZEP","Zeph","Zephaniah"),("HAG","Hag","Haggai"),("ZEC","Zech","Zechariah"),("MAL","Mal","Malachi"),
 ("MAT","Matt","Matthew"),("MRK","Mark","Mark"),("LUK","Luke","Luke"),("JHN","John","John"),("ACT","Acts","Acts"),
 ("ROM","Rom","Romans"),("1CO","1Cor","1 Corinthians"),("2CO","2Cor","2 Corinthians"),("GAL","Gal","Galatians"),("EPH","Eph","Ephesians"),
 ("PHP","Phil","Philippians"),("COL","Col","Colossians"),("1TH","1Thess","1 Thessalonians"),("2TH","2Thess","2 Thessalonians"),
 ("1TI","1Tim","1 Timothy"),("2TI","2Tim","2 Timothy"),("TIT","Titus","Titus"),("PHM","Phlm","Philemon"),("HEB","Heb","Hebrews"),
 ("JAS","Jas","James"),("1PE","1Pet","1 Peter"),("2PE","2Pet","2 Peter"),("1JN","1John","1 John"),("2JN","2John","2 John"),
 ("3JN","3John","3 John"),("JUD","Jude","Jude"),("REV","Rev","Revelation"),
]
J_OPEN, J_CLOSE = "\u0001", "\u0002"

def local(tag): return tag.rsplit('}', 1)[-1]

class Collector:
    def __init__(self): self.books = {}; self.book = None; self.chapter = 0; self.verse = None; self.in_jesus = 0
    def start_verse(self, number):
        chapters = self.books[self.book]
        while len(chapters) < self.chapter: chapters.append({})
        self.verse = number; chapters[self.chapter - 1].setdefault(number, [])
    def add(self, text):
        if self.verse is None or not text: return
        verses = self.books[self.book][self.chapter - 1][self.verse]
        verses.append((text, bool(self.in_jesus)))
    def finish(self):
        out = []
        for book_id, osis, name in BOOKS:
            key = book_id
            chapters = self.books.get(key) or []
            rendered = []
            for chapter in chapters:
                last = max(chapter) if chapter else 0
                rendered.append([render(chapter.get(n, [])) for n in range(1, last + 1)])
            out.append({"id": book_id, "name": name, "chapters": rendered})
        return out

def render(parts):
    text = ''; is_open = False
    for piece, is_jesus in parts:
        if is_jesus and not is_open: text += J_OPEN; is_open = True
        if not is_jesus and is_open: text += J_CLOSE; is_open = False
        text += piece
    if is_open: text += J_CLOSE
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(' ?' + J_CLOSE + ' ?', J_CLOSE + ' ', text)   # keep spaces outside the marks
    text = re.sub(' ?' + J_OPEN + ' ?', ' ' + J_OPEN, text)
    text = re.sub(J_OPEN + J_CLOSE, '', text)
    return re.sub(r'\s+', ' ', text).strip().replace(J_CLOSE + ' ' + J_OPEN, ' ')

USFX_SKIP = {'f', 'x', 'h', 'toc', 'id', 's', 'd', 'cl', 'cp', 'vp', 'ide', 'rem', 'fe', 'ref', 'b'}

def parse_usfx(path):
    c = Collector()
    def walk(node):
        tag = local(node.tag)
        if tag == 'book':
            book_id = node.get('id'); c.book = book_id if any(b[0] == book_id for b in BOOKS) else None
            if c.book: c.books[c.book] = []
            c.chapter = 0; c.verse = None
        elif tag == 'c' and c.book: c.chapter = int(node.get('id')); c.verse = None
        elif tag == 'v' and c.book: c.start_verse(int(re.match(r'\d+', node.get('id')).group()))
        elif tag == 've': c.verse = None
        if tag in USFX_SKIP or (tag == 'book' and not c.book):
            if c.book and tag != 'book': c.add_tail = None
            return
        if tag == 'wj': c.in_jesus += 1
        if c.book and tag not in ('book', 'c', 'v', 've'): c.add(node.text)
        for child in node:
            walk(child)
            if c.book: c.add(child.tail)
        if tag == 'wj': c.in_jesus -= 1
    walk(ET.parse(path).getroot())
    return c.finish()

OSIS_SKIP = {'note', 'title', 'header', 'rdg', 'reference'}

def parse_osis(path):
    c = Collector(); by_osis = {b[1]: b[0] for b in BOOKS}; jesus_ids = set()
    def walk(node):
        tag = local(node.tag)
        if tag == 'div' and node.get('type') == 'book':
            c.book = by_osis.get(node.get('osisID')); c.chapter = 0; c.verse = None
            if c.book: c.books[c.book] = []
        elif tag == 'chapter' and c.book and (node.get('sID') or node.get('osisID')) and not node.get('eID'):
            c.chapter = int((node.get('osisID') or node.get('sID')).split('.')[1]); c.verse = None
        elif tag == 'verse' and c.book:
            if node.get('eID'): c.verse = None
            elif node.get('osisID'): c.start_verse(int(node.get('osisID').split('.')[-1]))
        if tag in OSIS_SKIP: return
        is_q_jesus = tag == 'q' and node.get('who') == 'Jesus'
        if is_q_jesus and node.get('sID'): jesus_ids.add(node.get('sID')); c.in_jesus = 1
        if tag == 'q' and node.get('eID') in jesus_ids: jesus_ids.discard(node.get('eID')); c.in_jesus = 0
        container = is_q_jesus and not node.get('sID') and not node.get('eID')
        if container: c.in_jesus += 1
        if c.book: c.add(node.text)
        for child in node:
            walk(child)
            if c.book: c.add(child.tail)
        if container: c.in_jesus -= 1
    walk(ET.parse(path).getroot())
    return c.finish()

if __name__ == '__main__':
    kind, src, dst = sys.argv[1:4]
    books = parse_usfx(src) if kind == 'usfx' else parse_osis(src)
    json.dump(books, open(dst, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(dst, sum(len(b['chapters']) for b in books), 'chapters', sum(len(v) for b in books for v in b['chapters']), 'verses')
