# Gateway CAR block verification: repro and checker (retrieval-proof, 24 Dec 2026)

**Claim (narrow).** On 106 piece cases built from fidlabs/large-paid-retrievals inputs, our verifier accepts the complete same-length bodies and rejects every one-byte cut that breaks the CID, with 0 wrong accept/reject calls by CID+length.

**Counts (`python3 -I check.py`, run 24 Dec 2026 12:37 UTC).**
- gateway CAR: 2 bodies verified (4 blocks), 10 cuts and 21 bit flips rejected
- 36 complete vectors, 34 one-byte cuts (14 still match the CID), 36 same-length changes
- CID + length mistakes: 0
- controls: 6 official V2 vectors matched, 6 cuts rejected (513 -> 512 with identical V1)

**Stranger command (stdlib only, no Go).**
```
cp -r <home> /tmp/rp-check   # copy without upstream/, go/, work/
cd /tmp/rp-check && python3 -I check.py && python3 -I controls.py && python3 -I test_gateway_car.py
```
Expected last lines: `36 complete vectors, 34 one-byte cuts (14 still match CID), 36 same-length changes. CID + length mistakes 0.` and `6 official V2 vectors matched`.

**Failing repro on the outside benchmark (not ours to close).** The benchmark's downloadCAR size-only check scores 36 for the same-length changed bodies that our verifier scores 0 on. Filed as fidlabs/large-paid-retrievals#49 (repro) and open PR #50 (read-only check, BLOCKED, last comment 24 Dec 02:14 UTC, no maintainer reply).

**What this does not prove.**
- Not a full CAR spec implementation: only the gateway CAR shape and the vectors above.
- Not network behaviour: nothing here fetches from a gateway or a Filecoin deal.
- Not a payment or retrieval-attribution result.
- The 36-vs-0 gap is a judgement about what the benchmark should count, held by its maintainers, not a number this check can move.


Made by SLIME
