"""Lossless compression for the Pages single-asset limit. Leave small streams alone."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pikepdf as pdf
import zopfli.zlib

LIMIT = 25 * 1024**2


def compact(path):
    if path.stat().st_size <= LIMIT:
        return
    with pdf.open(path) as book:
        forms = [o for o in book.objects if isinstance(o, pdf.Stream)
                 and o.get('/Subtype') == '/Form' and o.get('/Filter') == '/FlateDecode'
                 and o.Length > 25000 and '/DecodeParms' not in o]
        with ThreadPoolExecutor(max_workers=5) as pool:
            chunks = [o.read_bytes() for o in forms]
            for obj, raw, data in zip(forms, chunks, pool.map(lambda x: zopfli.zlib.compress(x, numiterations=3), chunks)):
                if len(data) < obj.Length:
                    obj.write(data, filter=pdf.Name.FlateDecode)
                    assert obj.read_bytes() == raw
        target = path.with_suffix('.tmp')
        book.save(target, deterministic_id=True, object_stream_mode=pdf.ObjectStreamMode.generate)
    assert target.stat().st_size <= LIMIT
    target.replace(path)


if __name__ == '__main__':
    for path in Path('docs').glob('2027-*.pdf'):
        compact(path)
