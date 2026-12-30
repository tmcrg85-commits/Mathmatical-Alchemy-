# When Both Loops Are Wrong, What Should They Ask?

[Read the paper](../Xenonostra_What_Should_We_Ask.txt) · [Download the toy tests, weights and tables](../Xenonostra_Evidence_Toy_Tests.zip) · [View the checksums](SHA256SUMS.txt)

Both loops chose stop 0. They checked one entry on the backward map and learned that it belonged to endpoint 5. Both then switched to stop 6, the correct answer.

## Replay that puzzle

Extract the toy tests ZIP to a writable folder. The replay uses the included weights and needs no extra data. We used Python 3.12.16 on Linux with CPU PyTorch. From the extracted folder, run the following in a fresh Python environment.

```sh
cd active
python -m pip install -r requirements.txt
python replay_opening.py
```

The script checks that the model selects the third row of the first column on the second map, receives 5 and revises both votes to 6.

## Reproduce the experiments

The toy tests ZIP includes the source, training plans, model weights and summary tables for all three stages. To repeat the experiments from the weights, follow the full run instructions in each folder’s README. Use a working copy because the scripts overwrite results.

To recompute tables from saved predictions, download all four ZIPs in the row for that experiment. Extract them into the same folder where you extracted the toy tests ZIP. Preserve the paths so the files go into the matching results folder. Then run the table commands in that experiment’s README.

| Experiment and folder | Seeds 1–4 | Seeds 5–8 | Seeds 9–12 | Seeds 13–16 |
|---|---|---|---|---|
| Compare signals shared between loops · `Mirrored_J/` | [1–4](01_Mirrored_J_01-04.zip) | [5–8](01_Mirrored_J_05-08.zip) | [9–12](01_Mirrored_J_09-12.zip) | [13–16](01_Mirrored_J_13-16.zip) |
| Give each loop half the map · `Split_evidence/` | [1–4](02_Split_evidence_01-04.zip) | [5–8](02_Split_evidence_05-08.zip) | [9–12](02_Split_evidence_09-12.zip) | [13–16](02_Split_evidence_13-16.zip) |
| Learn when and what to check · `active/` | [1–4](03_Requests_01-04.zip) | [5–8](03_Requests_05-08.zip) | [9–12](03_Requests_09-12.zip) | [13–16](03_Requests_13-16.zip) |

On 131,072 held-out synthetic maps, the learned policy used 13,104 checks. It repaired 2,178 errors and changed 138 correct answers into errors. Accuracy rose from 97.76% to 99.32%. A simple rule estimating the value of each check performed about as well. See the paper for the comparisons, limitations and references.

The [earlier card and map experiments](../Xenonostra_Disagreement_Traces/) include the original mirrored-loop tests and their separate downloads.

## Verify the downloads

The manifest covers the paper, the toy tests ZIP and all twelve data ZIPs. With the files in their repository locations, run this command from the repository root.

```sh
sha256sum -c Xenonostra_Evidence_Traces/SHA256SUMS.txt
```
