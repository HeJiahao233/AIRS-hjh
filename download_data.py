"""Download unmodified official IDX files; cache locally."""
from pathlib import Path
import hashlib, json, urllib.request
ROOT = Path(__file__).resolve().parent
def main():
    manifest = []
    for dataset, base in [('mnist','https://storage.googleapis.com/cvdf-datasets/mnist/'),
                          ('fashion','https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/')]:
        folder = ROOT / 'data' / dataset
        folder.mkdir(parents=True, exist_ok=True)
        for name in ['train-images-idx3-ubyte.gz','train-labels-idx1-ubyte.gz','t10k-images-idx3-ubyte.gz','t10k-labels-idx1-ubyte.gz']:
            path = folder / name
            if not path.exists():
                print('Downloading',dataset,name,flush=True)
                path.write_bytes(urllib.request.urlopen(base+name,timeout=90).read())
            manifest.append(dict(dataset=dataset,file=name,url=base+name,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    (ROOT/'data'/'manifest.json').write_text(json.dumps(manifest,indent=2))
if __name__ == '__main__': main()
