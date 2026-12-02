---

## status: accepted (amended 2026-12-02 by "Preference engine design", #6)

# An Inaudible answer is evidence about the JND, not a preference

`PairwiseGP` has no tie likelihood. An Inaudible answer means "the difference between these Candidates is below the listener's Just-Noticeable Difference". It is used in two ways:

1. It enters the model as two opposite comparisons (a≻b and b≻a). Their joint probit likelihood peaks at equal utility, so this stands in for a threshold tie model without leaving stock BoTorch.
2. It widens the minimum Candidate separation (`s ← 1.4·s`, decaying ×0.9 per audible answer, floor 1 JND), so the next pair is easier to tell apart.

The original idea of retiring a single Tuning Parameter was dropped. Free-pair EUBO varies every parameter at once, so an Inaudible answer can't be blamed on one of them. ARD lengthscales learn which parameters the listener doesn't care about. A proper Glenn–David tie likelihood waits until the synthetic-listener harness shows it helps.
