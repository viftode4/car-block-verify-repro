"""Trustless check of a CARv1 body from a public IPFS gateway (offline verifier).

Each block must hash to the digest inside its own CID, and the root CID named
in the CAR header must be present. A truncated or altered body must fail.
This checks IPFS block integrity, not Filecoin piece commitment or payment.

Usage: python3 -I verify_car.py FILE ROOT_CID
Exit status 0 = verified, 1 = rejected.
"""
import hashlib
import sys

ALPHABET = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58decode(s):
    n = 0
    for c in s.encode():
        n = n * 58 + ALPHABET.index(c)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big")
    pad = len(s) - len(s.lstrip("1"))
    return b"\x00" * pad + raw


def read_varint(buf, pos):
    shift = val = 0
    while True:
        if pos >= len(buf):
            raise ValueError("truncated varint")
        b = buf[pos]
        pos += 1
        val |= (b & 0x7F) << shift
        if not b & 0x80:
            return val, pos
        shift += 7
        if shift > 63:
            raise ValueError("varint too long")


def cid_digest(cid_bytes):
    """Return (multihash_code, digest, cid_length) for a CID in binary form."""
    if cid_bytes[:2] == b"\x12\x20":  # CIDv0: bare sha2-256 multihash
        return 0x12, cid_bytes[2:34], 34
    ver, p = read_varint(cid_bytes, 0)
    if ver != 1:
        raise ValueError("unknown CID version")
    _, p = read_varint(cid_bytes, p)  # codec
    code, p = read_varint(cid_bytes, p)
    ln, p = read_varint(cid_bytes, p)
    return code, cid_bytes[p:p + ln], p + ln


def pb_links(block):
    """Return the CID bytes of each PBLink in a dag-pb PBNode (field 2 -> field 1)."""
    out = []
    p = 0
    while p < len(block):
        key, p = read_varint(block, p)
        field, wt = key >> 3, key & 7
        if wt == 2:
            ln, p = read_varint(block, p)
            body = block[p:p + ln]
            if p + ln > len(block):
                raise ValueError("protobuf truncated")
            p += ln
            if field == 2:  # Links
                q = 0
                while q < len(body):
                    k2, q = read_varint(body, q)
                    f2, w2 = k2 >> 3, k2 & 7
                    if w2 == 0:  # Tsize
                        _, q = read_varint(body, q)
                        continue
                    if w2 != 2:
                        raise ValueError("unexpected PBLink wire type")
                    l2, q = read_varint(body, q)
                    if q + l2 > len(body):
                        raise ValueError("PBLink truncated")
                    if f2 == 1:  # Hash
                        out.append(body[q:q + l2])
                    q += l2
        elif wt == 0:
            _, p = read_varint(block, p)
        else:
            raise ValueError("unsupported protobuf wire type")
    return out


def verify(data, root_cid):
    """Check every section's hash, then walk the DAG from the root.

    A cut at a block boundary keeps every present block valid, so the root
    alone is not enough: each dag-pb link must resolve to a present block.
    """
    root_bin = b58decode(root_cid) if root_cid.startswith("Qm") else None
    hlen, p = read_varint(data, 0)
    if hlen <= 0 or p + hlen > len(data):
        raise ValueError("header truncated")
    p += hlen
    store = {}
    count = 0
    while p < len(data):
        sec, p = read_varint(data, p)
        end = p + sec
        if end > len(data):
            raise ValueError("section truncated at byte %d" % p)
        raw_cid = data[p:end]
        code, digest, clen = cid_digest(raw_cid)
        if code != 0x12:
            raise ValueError("unsupported multihash %x" % code)
        block = data[p + clen:end]
        if hashlib.sha256(block).digest() != digest:
            raise ValueError("block hash mismatch at section %d" % count)
        store[raw_cid[:clen]] = block
        count += 1
        p = end
    if root_bin is None or root_bin not in store:
        raise ValueError("root block missing")
    seen = set()
    stack = [root_bin]
    while stack:
        cid = stack.pop()
        if cid in seen:
            continue
        seen.add(cid)
        if cid not in store:
            raise ValueError("linked block missing")
        stack.extend(pb_links(store[cid]) if cid[:2] == b"\x12\x20" or cid_codec(cid) == 0x70 else [])
    return count


def cid_codec(cid_bytes):
    if cid_bytes[:2] == b"\x12\x20":
        return 0x70
    _, p = read_varint(cid_bytes, 0)
    codec, _ = read_varint(cid_bytes, p)
    return codec


if __name__ == "__main__":
    path, root = sys.argv[1], sys.argv[2]
    with open(path, "rb") as f:
        body = f.read()
    try:
        n = verify(body, root)
    except ValueError as e:
        print(f"REJECT {len(body)} bytes: {e}")
        sys.exit(1)
    print(f"VERIFIED {len(body)} bytes, {n} blocks, root present")
