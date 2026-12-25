# Mirrored loops experiment data

[Read the paper](../Xenonostra_When_Mirrored_Loops_Disagree.txt) · [View the figure](../Xenonostra_Disagreement_Gap.png) · [Download the toy tests and weights](../Xenonostra_Disagreement_Toy_Tests.zip)

The main package contains the Python experiments, learned weights, summary tables, and card data. These downloads supply the 48 per-example map traces for the 16 training runs. Each archive covers one dataset.

| Data | Contents |
|---|---|
| [Gate training](Gate_Training.zip) | Cases used to learn when switching helps |
| [Test cases](Test_Cases.zip) | Held-out problems for the main comparison |
| [Persistent errors](Persistent_Errors.zip) | Stress test with a shared misleading clue |

Extract all four ZIPs to the same directory. The three data archives populate `history_links/traces/`. To recreate these traces from the included weights instead, run `python generate.py` from `history_links/`. See the README in each experiment folder for the complete reproduction procedure.

## SHA-256 checksums

```text
c340c8dc469da95666b5a5f4c0de52a10ac3593fc127e020c8db8072ac09a2aa  Xenonostra_Disagreement_Toy_Tests.zip
6bcbc4bce49a161287ab36d464c78931977b11110bff125289fefe0b5d35cdf3  Gate_Training.zip
b7c0a5b461fcbd8535e12535ae064c541a7d2c48dd5cfb6f855b5b5387df81ec  Test_Cases.zip
6cb86900319de33bc19a35d7d5f1d2181751c273308d867a8aa49c0346c6c7e1  Persistent_Errors.zip
```
