"""Generate the standalone, offline dashboard and synthetic sample data."""
from pathlib import Path
import json
from modern.engine import demo

ROOT = Path(__file__).resolve().parents[1]

def main():
    claims, scores, info = demo()
    target = ROOT / "modern"
    claims.to_csv(target / "synthetic_claims.csv", index=False)
    scores.drop(columns="deviations").to_csv(target / "provider_scores.csv", index=False)
    payload = json.dumps({"metrics":info,"rows":json.loads(scores.round(4).to_json(orient="records"))},allow_nan=False)
    html = (target / "dashboard.template.html").read_text()
    (ROOT / "index.html").write_text(html.replace("__DEMO_DATA__",payload.replace("<","\\u003c")))
    print(json.dumps(info,indent=2))

if __name__ == "__main__":
    main()
