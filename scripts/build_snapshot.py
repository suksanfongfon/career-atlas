import gzip, json
from pathlib import Path
from update import write
root=Path(__file__).resolve().parents[1]
p=root/'data/careers.json.gz'
data=json.loads(gzip.decompress(p.read_bytes()))
write(data)
