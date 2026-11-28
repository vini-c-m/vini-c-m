"""Build the local native-first proposal from the real approved snapshot."""
import json
from pathlib import Path
from profile_data import validate
from render_native import static_assets,dynamic_assets,build_readme
from update_profile import publish

ROOT=Path(__file__).resolve().parents[1]
data=validate(json.loads((ROOT/'data/public-snapshot.json').read_text(encoding='utf-8')))
files={**static_assets(),**dynamic_assets(data),'README.md':build_readme(data)}
print(f'{publish(files)} native proposal files changed.')
