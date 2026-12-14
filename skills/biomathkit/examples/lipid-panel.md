# Read the divisor from a lipid panel

> My fasting panel shows total cholesterol 241, HDL 67 and triglycerides 359, all in mg/dL. What divisor does the original Martin–Hopkins equation use?

The units, fasting status and requested method are explicit. If the units were absent, ask for them before proceeding. The requested field is `result.martin_factor`.

## Synthetic MCP request

This call uses grouped mode. For full mode use `lipid_panel` as the tool name and omit `method`.

```json
{
  "name": "calculate_lipids",
  "arguments": {
    "method": "lipid_panel",
    "inputs": {
      "total_cholesterol_mg_dl": 241,
      "hdl_mg_dl": 67,
      "triglycerides_mg_dl": 359,
      "fasting": true,
      "equation": "martin-hopkins"
    }
  }
}
```

For the CLI, send only the object at `arguments.inputs` to `biomathkit calculate lipid-panel --stdin`.

## BioMathKit 2.0.1 response

```json
{
  "calculator": "lipid-panel",
  "method": "lipid-panel",
  "method_version": "1.0.0",
  "result": {
    "non_hdl_mg_dl": 174.0,
    "ldl_mg_dl": 122.71428571428572,
    "vldl_mg_dl": 51.285714285714285,
    "equation": "martin-hopkins",
    "martin_factor": 7.0,
    "ratios": {
      "ldl_hdl": 1.8315565031982943,
      "tc_hdl": 3.5970149253731343,
      "tg_hdl": 5.358208955223881
    }
  },
  "warnings": [
    "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
  ],
  "evidence": {
    "type": "published_equation",
    "references": [
      "acc-lipids-2026",
      "sampson-2020",
      "martin-2013",
      "friedewald-1972",
      "lipid-ratios"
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

The original Martin–Hopkins method returned **7.0** for this sample. That is a divisor, with no concentration unit. The LDL estimate is a separate field. The warning describes the supported triglyceride range. Do not assign a diagnostic category.
