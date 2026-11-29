# Scaffold binding and write-recovery controls

From this directory run `python3 -B check.py` (Python 3.8 or newer, standard library, assertions enabled). Its JSON must match `results.json`. The former data-use study is in the sibling directory `artifact_v29`.

The harness has already admitted the logical operation. The fixture compares concrete observations with a single resolved node profile. Each of eight mutations changes one field. The oracle uses the injected labels: any non-capacity fault rejects, a lone capacity fault defers, and the unmodified request binds. Single faults also check the reported reason. One additional positive control changes the worker identity and capacity while preserving the profile. Ten named cases exercise the recovery decision after a write timeout. A returned committed receipt reports a past effect, with status-reader authorization assumed. A retry decision authorizes a later dispatch only while binding and deadline remain current.

The fixture is pure, uses synthetic timestamps, and trusts supplied observations. It does not reserve resources, verify signatures, measure a sandbox, contact a provider, or implement distributed deduplication. The labels and implementation were designed together. The counts are finite control coverage, not estimates of rates or deployment evidence.
