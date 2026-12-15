# What changed in my measurements?

The local preview adds 19 standard methods and ten opt-in specialist methods. Every link below leads to inputs, a worked example, limitations and the sources used. Examples use synthetic measurements.

## Comparing two periods

```python
from biomathkit import calculate

change = calculate(
    "dietary-change",
    keys=["fiber_g"],
    before=[{"fiber_g": 18}, {"fiber_g": 22}],
    after=[{"fiber_g": 25}, {"fiber_g": None}],
)
print(change["result"]["differences"]["fiber_g"])
```

The recorded means are 20 and 25 g. Because the second period has an unknown day, both change fields stay null. Recording 25 g for that day would give a 25% increase. Compare equivalent periods, sampling conditions and measurement methods. Missing values and measured zero have different meanings.

## Choosing a question

- [`weight-at-bmi`](api/prevention.md#weight-at-bmi) · Adult arithmetic scenario only. The supplied BMI is not a recommended weight goal.
- [`body-composition-change`](api/prevention.md#body-composition-change) · Use comparable measurements. Shares are undefined at zero net change and can exceed 100% when components move in opposite directions. Fat-free mass includes water.
- [`weight-trend`](api/prevention.md#weight-trend) · Use dates in ascending order, comparable weigh-ins in kg and nulls for missing readings. Rolling windows count observations. Short-term changes include water.
- [`pressure-summary`](api/prevention.md#pressure-summary) · One resting adult cuff reading. This approximation is sensitive to heart rate and waveform and cannot replace a measured arterial pressure.
- [`home-blood-pressure`](api/prevention.md#home-blood-pressure) · Adult seated measurements at least one minute apart per pair. Seven days preferred. No diagnosis or treatment advice.
- [`pregnancy-dates`](api/prevention.md#pregnancy-dates) · Calendar estimates only. Use clinical dating for irregular cycles or assisted reproduction. The calculated conception date cannot establish fertilization or paternity.
- [`sleep-efficiency`](api/recovery.md#sleep-efficiency) · Use one interval with measured sleep minutes. Time between onset and waking can include wakefulness.
- [`sleep-midpoints`](api/recovery.md#sleep-midpoints) · Use a main sleep per night and label by wake day. Both groups need defined means for social jetlag. No sleep-debt adjustment.
- [`sleep-duration`](api/recovery.md#sleep-duration) · Include naps. Use one age band per series. The adult 18–60 recommendation specifies a minimum only. Observed shortfall does not measure physiological sleep debt.
- [`rockport-vo2max`](api/recovery.md#rockport-vo2max) · Age 30–69. Recorded one-mile track walk only. A regression estimate cannot replace direct gas exchange testing.
- [`one-rep-max`](api/recovery.md#one-rep-max) · Use a recorded adult bench press set to fatigue of 1–10 repetitions. Prediction uncertainty depends on training status. No loading advice.
- [`sweat-rate`](api/recovery.md#sweat-rate) · Assumes 1 kg/L and comparable dry measurements. Other mass changes affect estimates. No fluid prescription.
- [`met-expenditure`](api/recovery.md#met-expenditure) · Adults. The 1 kcal/kg/hour resting convention can differ from measured metabolism. Use an activity-specific MET.
- [`energy-availability`](api/recovery.md#energy-availability) · Use the same day and net exercise energy above rest. No diagnostic threshold, REDs assessment or dietary prescription.
- [`nutrient-gaps`](api/diaries.md#nutrient-gaps) · Describes recorded days only. A gap does not establish deficiency. Compare like forms and one life stage. US/Canada needs local DRI files.
- [`dietary-change`](api/diaries.md#dietary-change) · Keep diary methods and nutrient units comparable. Missing days suppress the change. A zero baseline has no relative change.
- [`protein-distribution`](api/diaries.md#protein-distribution) · Source categories are supplied by the caller. Unknown origin stays separate. Missing grams suppress percentages. No protein prescription.
- [`energy-balance`](api/diaries.md#energy-balance) · Use complete, same-day totals. No prediction of weight change. Estimated expenditure and food logs carry uncertainty.
- [`supplement-schedule`](api/diaries.md#supplement-schedule) · One daily amount per product. Use zero for a confirmed day off and null for unknown. A daily comparison cannot establish safety. No dose advice. US/Canada needs local DRI files.

## Keeping specialist access separate

Use `biomathkit list --include-specialist` to see the expanded catalog. Enable it explicitly on each call in Python.

```python
from biomathkit import calculate

result = calculate(
    "fena",
    include_specialist=True,
    paired_samples=True,
    serum_na_mmol_l=140,
    urine_na_mmol_l=70,
    serum_creatinine_mg_dl=1,
    urine_creatinine_mg_dl=50,
)
print(result["result"]["fena_percent"])
```

For these paired samples, the result is 1%. Its interpretation depends on clinical context. No diagnosis or treatment decision follows from this number alone.

| Interface | Enable the ten additional methods |
|---|---|
| CLI | `biomathkit calculate --include-specialist fena --stdin` |
| Local MCP | `biomathkit mcp --mode compact --include-specialist` |
| HTTP and remote MCP | Set `BIOMATHKIT_ENABLE_SPECIALIST=true` before starting the process |

See the [specialist reference](api/specialist.md) for scope. Use the same catalog for verification. The default profile excludes these methods from its routes, batch dispatch and verification. A successful replay confirms consistency with the supplied inputs and equation. It cannot validate the original measurements.
