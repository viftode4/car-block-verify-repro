"""Small offline reference for canonical, minimally padded Filecoin V1 pieces."""
import base64
import csv
from hashlib import sha256
from pathlib import Path


def varint(n):
    return bytes([n]) if n<128 else bytes([128+n%128])+varint(n//128)


def piece(data, version=1):
    if len(data) < 96:
        raise ValueError("outside vector domain")
    blocks = 1 << (((len(data)+126)//127)-1).bit_length()
    nodes = []
    for pos in range(0, blocks*127, 127):
        n = int.from_bytes(data[pos:pos+127], 'little')
        for _ in range(4):
            nodes.append((n & ((1 << 254)-1)).to_bytes(32, 'little'))
            n >>= 254
    while len(nodes) > 1:
        parents = []
        for i in range(0, len(nodes), 2):
            h = sha256(nodes[i] + nodes[i+1]).digest()
            parents.append(h[:-1] + bytes([h[-1] & 63]))
        nodes = parents
    raw = bytes.fromhex('0181e203922020') + nodes[0]
    if version == 2:
        meta = varint(blocks*127-len(data)) + bytes([blocks.bit_length()+1])
        raw = bytes.fromhex("01559120") + varint(32+len(meta)) + meta + nodes[0]
    return 'b' + base64.b32encode(raw).decode().lower().rstrip('=')


def check(data, agreed_cid, agreed_length):
    if agreed_length is None:
        return 'unknown'
    return 'match' if len(data)==agreed_length and piece(data)==agreed_cid else 'mismatch'


if __name__ == '__main__':
    import runpy
    runpy.run_path(str(Path(__file__).with_name('test_gateway_car.py')))
    total = ambiguous = 0
    for name, value in [('zero',0),('0xCC',204)]:
        cuts = retained = 0
        with Path('commp/testdata',name+'.txt').open() as f:
            for size, padded, cid in csv.reader(f):
                n = int(size)
                if n>65536:
                    continue
                data = bytes([value])*n
                assert check(data,cid,n)=='match', (name,n)
                assert check(data,cid,None)=='unknown'
                total+=1
                if n>96:
                    cuts += 1
                    retained += piece(data[:-1])==cid
                    assert check(data[:-1],cid,n)=='mismatch'
                assert check(data[:-1]+bytes([value^1]),cid,n)=='mismatch'
        print(f'{name}: {retained}/{cuts} cuts still match V1')
        ambiguous += retained
    print(f'{total} complete vectors, {total-2} one-byte cuts ({ambiguous} still match CID), {total} same-length changes. CID + length mistakes 0.')
    import re
    source = Path('cidlib/commcid_test.go').read_text()
    prefix = b''.join(bytes([v])*127 for v in range(4))
    bodies = [bytes(127),bytes(128),prefix,prefix+bytes(508),prefix+bytes(4),prefix+bytes(5)]
    refs = re.findall(r'"(bafkz[a-z2-7]+)"',source[source.index('"127Of0"'):])[:6]
    assert len(refs)==6
    for data,cid in zip(bodies,refs):
        assert piece(data,2)==cid
        assert piece(data[:-1],2)!=cid
    assert piece(bodies[-1])==piece(bodies[-2])
    print("6 official V2 vectors matched, 6 cuts rejected including 513 -> 512 with identical V1.")
