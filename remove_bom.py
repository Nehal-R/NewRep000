from pathlib import Path

fnames = [
    "docs/product_policy.md",
    "docs/kpi_definitions.md",
    "docs/catalog.md",
    "docs/marketing_calendar.md",
]

for f in fnames:
    p = Path(f)
    if p.exists():
        text = p.read_text(encoding="utf-8-sig")
        p.write_text(text, encoding="utf-8")
        print("Rewrote", f)
    else:
        print("Missing:", f)
