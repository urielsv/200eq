# 200eq

Learning a listener's EQ preference by ear, on top of a measurement-based correction, and exporting it.

## Sound

**Target Curve**:
The reference frequency response the Base EQ aims for: AutoEq's target for the measurement rig (Harman over-ear 2018 for over-ears, AutoEq in-ear for IEMs).
_Avoid_: Harman (as a generic noun), reference curve

**Base EQ**:
The measurement-derived correction (from AutoEQ) that moves a specific headphone model toward the Target Curve.
_Avoid_: Harman EQ, AutoEQ profile, correction layer

**Measurement Source**:
The lab or reviewer whose measurement of a headphone model produced its Base EQ (e.g. oratory1990, crinacle). A model can have several.
_Avoid_: Database, rig, measurer

**Personal Layer**:
The low-dimensional EQ adjustments learned from the listener, applied on top of the Base EQ.
_Avoid_: Personal EQ, adjustment layer, user curve

**Tuning Parameter**:
One dimension of the Personal Layer (e.g. bass shelf gain, presence gain, treble shelf gain, L/R balance).
_Avoid_: Knob, band, setting

**Profile**:
The final exportable result: Base EQ + Personal Layer + preamp, for one headphone model.
_Avoid_: Preset, curve, config

## Listening

**Session**:
One calibration run by a listener on one headphone model, from headphone selection to Profile export.
_Avoid_: Calibration, run, test

**Comparison**:
A single A/B question: two Candidates played over the same Clip, answered with A, B, or Inaudible.
_Avoid_: Trial, test, question, round

**Candidate**:
One point in Tuning Parameter space, as heard in a Comparison.
_Avoid_: Option, variant, config

**Incumbent**:
The engine's current best guess at the listener's ideal Candidate (the posterior-mean argmax). Convergence is judged against it.
_Avoid_: Winner, best so far, current profile

**Inaudible**:
The answer meaning "I can't hear a difference" — evidence that the change is below the listener's Just-Noticeable Difference, not that both Candidates are equally liked.
_Avoid_: Tie, equal, no preference

**Just-Noticeable Difference (JND)**:
The smallest change in a Tuning Parameter a listener can reliably hear on a given Clip.
_Avoid_: Threshold, sensitivity

**Convergence**:
The point at which another Comparison is not expected to change the Personal Layer meaningfully; one of the two ways a Session's calibration ends (the other is the Comparison cap).
_Avoid_: Done, finished, confidence reached

**Verification**:
The blind Comparisons run after Convergence that pit the Profile against the Base EQ alone, to measure whether the listener actually prefers it.
_Avoid_: Validation, final test, check

**Session Report**:
The post-Session explanation of the Profile: frequency response against Target Curve and Base EQ, each Tuning Parameter with its confidence and JND, the listener's consistency, and the Verification outcome.
_Avoid_: Results page, summary, analysis

**Clip**:
A short looped audio excerpt used in Comparisons, either a Demo Clip or a segment of the listener's own track.
_Avoid_: Sample, snippet, song

**Demo Clip**:
A redistributable, pre-analyzed Clip shipped with the app and tagged by genre and spectral content.
_Avoid_: Demo track, stock audio
