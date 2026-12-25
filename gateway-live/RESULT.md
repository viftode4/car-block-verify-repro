# Live public-gateway CAR check (15 Dec 2026, ~21:38–21:41 UTC)

Root CID: QmW2WQi7j6c7UgJTarActp7tDNikE4B2qXtFCfLPdsgaTQ (CIDv0, dag-pb, 4 blocks).

## Fetches
- trustless-gateway.link: HTTP 526 (direct) and 525 (via poco-proxy residential SOCKS). Origin TLS failure, not a CAR. Bodies saved as HTML error pages and discarded.
- ipfs.io, dweb.link: 301 to trustless-gateway.link, then the same error.
- cf-ipfs.com: DNS failure.
- gateway.pinata.cloud and ipfs.filebase.io: HTTP 200, 443,619 bytes each, identical sha256 42cbc3427237bf59154e4c0a14e608d21a76898fbc2edaaedd760a14471b3d3e.

## Verifier (verify_car.py, offline, python3 -I)
Every section's bytes must hash to the digest in its CID; the root must be present; every dag-pb link must resolve to a present block (walk from root).

- Both gateway bodies: VERIFIED, 4 blocks.
- Cuts at 443618, 443519, 221809, 147873, 200, 60: all rejected.
- Cuts at the block boundaries 57, 147, 287, 262482: all rejected (57 root missing; 147, 287, 262482 linked block missing). Root-only checking (first version) accepted 147, 287 and 262482. That is why the link walk exists.
- Single-bit flips at 21 positions spread through the body: 21/21 rejected.

## What this is and is not
- Tests IPFS block integrity of a public gateway body, not Filecoin piece commitment (check.py computes a V1 CommP and cannot read a CAR of dag-pb blocks; the outside suggestion to feed live.car to check.py would not test this).
- Not a paid Filecoin retrieval: no payment, no SP, no receipt. The two gateways are operated by others and agree on bytes; no provider was asked for anything else.
- Only 4 blocks, 443 KB. One root, one file.
