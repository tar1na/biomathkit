# Compare bedtimes across midnight

> In Tallinn I slept from 23:50 on December 1 to 07:50 on December 2, then from 00:10 to 08:10 on December 3, 2026. Both nights were UTC+02:00. How variable were my bedtimes and durations?

Use the named zone and both calendar dates. These are main sleep intervals, so use circular clock statistics. Ask for the missing date or zone if the sequence is ambiguous. A Sleep Regularity Index would require a sleep/wake state series.

## Synthetic MCP request

This call uses grouped mode. For full mode use `sleep_variability` as the tool name and omit `method`.

```json
{
  "name": "calculate_sleep",
  "arguments": {
    "method": "sleep_variability",
    "inputs": {
      "timezone": "Europe/Tallinn",
      "episodes": [
        {
          "start": "2026-12-01T23:50:00+02:00",
          "end": "2026-12-02T07:50:00+02:00"
        },
        {
          "start": "2026-12-03T00:10:00+02:00",
          "end": "2026-12-03T08:10:00+02:00"
        }
      ]
    }
  }
}
```

For the CLI, send only the object at `arguments.inputs` to `biomathkit calculate sleep-variability --stdin`.

## BioMathKit 2.0.1 response

```json
{
  "calculator": "sleep-variability",
  "method": "circular-clock",
  "method_version": "1.0.0",
  "result": {
    "mean_hours": 8.0,
    "duration_sd_hours": 0.0,
    "onset_sd_hours": 0.16669312048410595,
    "wake_sd_hours": 0.16669312048410595,
    "midpoint_sd_hours": 0.1666931204841157
  },
  "warnings": [
    "One main sleep interval per night in chronological order. Duration spans onset to wake. Opposing clock times with no resultant direction return null."
  ],
  "evidence": {
    "type": "descriptive_statistic",
    "references": [
      "sleep-variability"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": true,
    "missing_inputs": [],
    "estimated_inputs": []
  }
}
```

## Explanation

Both intervals lasted **8.0 hours**, with duration SD **0.0 hours**. The onset SD is about **0.167 hours** (rounded). The clock wraps at midnight. These two nights describe the recorded intervals only and cannot establish a lasting sleep pattern.
