# v31 retrospective read-boundary audit

Section 7.4 replays the [v29 fixture](../artifact_v29/) and its archived [CSV](../artifact_v29/results/fault-cases.csv). Run in this directory with Python 3.10+ and the standard library. The checked output was reproduced with Python 3.12.16.

```sh
python3 -B -m unittest -v
python3 -B audit.py | cmp - results.json
```

## Scope and trust

The fixture authors define all 1,024 masks from 0 through 1,023 for the sales snapshot, at time 10. The archived generator and registry digests pin the baseline principal, contract, source bytes, policy, 64-byte budget and ten possible mutations. Each row must match both the replay and the expected labels. A missing or repeated mask, an extra mask, a changed implementation or a contradictory row aborts the census. Other fixtures and other mutation values are outside this finite domain. There are no unresolved mask IDs.

These checks can verify a historical list against a specified finite product. The pins provide no independent production inventory, timestamp, or evidence that a selection preceded an outcome. The fixture has no retrieval menu, report verifier, or repair intervention. Sections 7.5, 9 and 11 describe further studies.

## Interpreting the replay

Of 1,024 masks, one admits a read, 10 have a single fault and 1,013 have multiple faults. Each bit occurs in half of the masks. The caller receives one first reason per rejection. Of 5,120 injected fault occurrences, 4,097 are therefore unnamed. For a dimension in position i (starting at one), the number of first reasons is 2 to the power of (10 − i), because all earlier bits must be clear. This arithmetic measures the content of a first-reason response. It cannot estimate independent diagnostic sensitivity.

The lifecycle extension starts each scenario with a permitted read. It tries the old ticket and then requests a fresh read on the same post-change registry under the unchanged contract. Ticket and projection actions are retrospective annotations. The projection includes source, version, digest, bytes, unit, period and operation. A successful refresh after an expiry extension has identical projected data and a new ticket epoch. A denied refresh leaves the projection comparison null and requires withholding reuse. A null comparison says nothing about the truth of a report. The fixture neither publishes reports nor grants release authority.
