from pathlib import Path
p = Path("agent/synthesizer.py")
if not p.exists():
    print("ERROR: agent/synthesizer.py not found"); raise SystemExit(1)
text = p.read_text(encoding="utf-8")

# Try a few likely fragile patterns and patch them to robust extraction
patterns = [
    ("val = rows[0][0]", "val = __robust_extract(rows, globals())"),
    ("val = rows[0][\"0\"]", "val = __robust_extract(rows, globals())")
]

if "__robust_extract" not in text:
    insert_helper = '''
def __robust_extract(rows, g):
    # return first value robustly from rows which may be list-of-dicts, list-of-tuples, or scalars
    if not rows:
        return None
    first = rows[0]
    from collections.abc import Mapping
    if isinstance(first, Mapping):
        # try named columns from nearby variables 'columns' or 'cols'
        cols = g.get("columns") or g.get("cols")
        if isinstance(cols, (list, tuple)) and len(cols) > 0:
            return first.get(cols[0], next(iter(first.values()), None))
        return next(iter(first.values()), None)
    if isinstance(first, (list, tuple)):
        return first[0] if len(first) > 0 else None
    return first
'''
    # place helper near top (after imports)
    import_re = "import"
    idx = text.find(import_re)
    # if found, insert after first newline following imports block
    pos = text.find("\n", idx+1)
    if pos == -1:
        new_text = insert_helper + "\n" + text
    else:
        new_text = text[:pos+1] + insert_helper + text[pos+1:]
else:
    new_text = text

patched = False
for old, new in patterns:
    if old in new_text:
        new_text = new_text.replace(old, new, 1)
        patched = True

if not patched:
    # try to fallback: insert call after any occurrence of 'rows ='
    loc = new_text.find("rows =")
    if loc != -1:
        # no safe automatic change found; still write helper so manual edit easier
        pass

p.write_text(new_text, encoding="utf-8")
print("Patched agent/synthesizer.py (helper inserted).")
