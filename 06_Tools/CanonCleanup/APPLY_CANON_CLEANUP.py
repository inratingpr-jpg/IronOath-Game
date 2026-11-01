from pathlib import Path
import sys, re, json

project = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
exact_delete = {
    "ore_mithril.png",
    "ore_titanium.png",
    "ore_star.png",
    "ore_star_ore.png",
    "ore_meteorite.png",
}
text_exts = {".json",".js",".csv",".txt",".html",".ini",".cpp",".h"}
audit_terms = ["mithril","titanium","star_ore","anaconda","bronze_ore","meteorite_iron"]

deleted=[]
for p in project.rglob("*"):
    if p.is_file() and p.name.lower() in exact_delete:
        try:
            p.unlink()
            deleted.append(str(p.relative_to(project)))
        except Exception as e:
            print("DELETE FAILED:", p, e)

hits=[]
for p in project.rglob("*"):
    if not p.is_file() or p.suffix.lower() not in text_exts:
        continue
    try:
        text=p.read_text(encoding="utf-8",errors="ignore").lower()
    except Exception:
        continue
    for term in audit_terms:
        if term in text:
            hits.append({"file":str(p.relative_to(project)),"term":term})

report={"project":str(project),"deleted_exact_assets":deleted,"text_audit_hits":hits,
        "note":"Text hits are reported, not auto-edited: historical/NO_* documentation may legitimately mention forbidden terms."}
out=project/"00_Project"/"CANON_CLEANUP_REPORT_V213.json"
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
