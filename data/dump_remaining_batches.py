import json
from pathlib import Path

base = Path(r"C:\Users\yz\Desktop\FYP\data\brand_batches")
out = Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_remaining_batches.txt")
lines = []
for i in [1, 2, 5, 6, 7, 8]:
    d = json.loads((base / f"batch_{i:02d}.json").read_text(encoding="utf-8"))
    lines.append(f"==== batch_{i:02d} ({len(d)}) ====")
    for b in d:
        holders = ", ".join(f"{h[0]}({h[1]})" for h in b["holders"][:4])
        samples = ", ".join(s["name"] for s in b.get("samples", [])[:3])
        lines.append(f"{b['count']}\t{b['brand']}\t{holders}\t{samples}")
    lines.append("")
out.write_text("\n".join(lines), encoding="utf-8")
print(out)
print("lines", len(lines))
