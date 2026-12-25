"""Pinned test for gateway-live/verify_car.py (offline, reads the saved CARs).

Run: python3 -I test_gateway_car.py. Checks block integrity of the two
public-gateway bodies only; not Filecoin commitment or paid retrieval.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'gateway-live'))
from verify_car import verify  # noqa: E402

ROOT = 'QmW2WQi7j6c7UgJTarActp7tDNikE4B2qXtFCfLPdsgaTQ'
bodies = {n: Path('gateway-live', n).read_bytes()
          for n in ['gateway.pinata.cloud.car', 'ipfs.filebase.io.car']}
assert bodies['gateway.pinata.cloud.car'] == bodies['ipfs.filebase.io.car']
full = bodies['gateway.pinata.cloud.car']
assert verify(full, ROOT) == 4

def rejected(data):
    try:
        verify(data, ROOT)
    except ValueError:
        return True
    return False

for cut in [443618, 443519, 221809, 147873, 200, 60, 57, 147, 287, 262482]:
    assert rejected(full[:cut]), cut
for pos in range(0, len(full), len(full) // 21):
    flipped = bytearray(full); flipped[pos] ^= 1
    assert rejected(bytes(flipped)), pos
print('gateway CAR: 2 bodies verified (4 blocks), 10 cuts and 21 bit flips rejected')
