const catalog = {
  "activity": {
    "dri": {
      "age_groups": [
        {
          "bands": [
            {
              "category": "inactive",
              "lower_inclusive": 1.0,
              "upper": 1.31,
              "upper_inclusive": false
            },
            {
              "category": "low_active",
              "lower_inclusive": 1.31,
              "upper": 1.44,
              "upper_inclusive": false
            },
            {
              "category": "active",
              "lower_inclusive": 1.44,
              "upper": 1.59,
              "upper_inclusive": false
            },
            {
              "category": "very_active",
              "lower_inclusive": 1.59,
              "upper": 2.5,
              "upper_inclusive": false
            }
          ],
          "max_age_years_exclusive": 9,
          "min_age_years": 3
        },
        {
          "bands": [
            {
              "category": "inactive",
              "lower_inclusive": 1.0,
              "upper": 1.44,
              "upper_inclusive": false
            },
            {
              "category": "low_active",
              "lower_inclusive": 1.44,
              "upper": 1.59,
              "upper_inclusive": false
            },
            {
              "category": "active",
              "lower_inclusive": 1.59,
              "upper": 1.77,
              "upper_inclusive": false
            },
            {
              "category": "very_active",
              "lower_inclusive": 1.77,
              "upper": 2.5,
              "upper_inclusive": false
            }
          ],
          "max_age_years_exclusive": 14,
          "min_age_years": 9
        },
        {
          "bands": [
            {
              "category": "inactive",
              "lower_inclusive": 1.0,
              "upper": 1.56,
              "upper_inclusive": false
            },
            {
              "category": "low_active",
              "lower_inclusive": 1.56,
              "upper": 1.73,
              "upper_inclusive": false
            },
            {
              "category": "active",
              "lower_inclusive": 1.73,
              "upper": 1.92,
              "upper_inclusive": false
            },
            {
              "category": "very_active",
              "lower_inclusive": 1.92,
              "upper": 2.5,
              "upper_inclusive": false
            }
          ],
          "max_age_years_exclusive": 19,
          "min_age_years": 14
        },
        {
          "bands": [
            {
              "category": "inactive",
              "lower_inclusive": 1.0,
              "upper": 1.53,
              "upper_inclusive": false
            },
            {
              "category": "low_active",
              "lower_inclusive": 1.53,
              "upper": 1.68,
              "upper_inclusive": false
            },
            {
              "category": "active",
              "lower_inclusive": 1.68,
              "upper": 1.85,
              "upper_inclusive": false
            },
            {
              "category": "very_active",
              "lower_inclusive": 1.85,
              "upper": 2.5,
              "upper_inclusive": false
            }
          ],
          "max_age_years_exclusive": 125,
          "min_age_years": 19
        }
      ],
      "calculator": "energy-requirement",
      "reference": "dri-energy-2023"
    },
    "fao": {
      "bands": [
        {
          "category": "sedentary_or_light",
          "lower_inclusive": 1.4,
          "upper": 1.7,
          "upper_inclusive": false
        },
        {
          "category": "active_or_moderate",
          "lower_inclusive": 1.7,
          "upper": 2.0,
          "upper_inclusive": false
        },
        {
          "category": "vigorous",
          "lower_inclusive": 2.0,
          "upper": 2.4,
          "upper_inclusive": true
        }
      ],
      "calculator": "tdee",
      "min_age_years": 18,
      "reference": "fao-pal"
    }
  },
  "methods": [
    {
      "category": "metabolism",
      "conditions": "Use the official weight-chart points. Gestational diabetes must be false for the male questionnaire.",
      "evidence_type": "published_score",
      "formula": "Add age, sex, history, activity and weight points. Flag scores of five or more.",
      "id": "ada-risk",
      "limitations": "Adults without diagnosed diabetes. Supply weight points from the ADA chart. Screening only. The original Bang model excluded gestational diabetes.",
      "max_years_exclusive": 125,
      "method": "ada-seven-item",
      "method_version": "1.1.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "ada-risk"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "gestational_diabetes": {
            "description": "Prior gestational diabetes.",
            "title": "Gestational Diabetes",
            "type": "boolean"
          },
          "hypertension": {
            "description": "History of high blood pressure.",
            "title": "Hypertension",
            "type": "boolean"
          },
          "parent_or_sibling_history": {
            "description": "Diabetes in a parent or sibling.",
            "title": "Parent Or Sibling History",
            "type": "boolean"
          },
          "physically_active": {
            "description": "Physical activity response on the ADA form.",
            "title": "Physically Active",
            "type": "boolean"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_chart_points": {
            "description": "Points from item seven of the official ADA form.",
            "enum": [
              0,
              1,
              2,
              3
            ],
            "title": "Weight Chart Points",
            "type": "integer"
          }
        },
        "required": [
          "age_years",
          "sex",
          "gestational_diabetes",
          "parent_or_sibling_history",
          "hypertension",
          "physically_active",
          "weight_chart_points"
        ],
        "title": "Ada",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "AdaRiskResult": {
            "additionalProperties": false,
            "properties": {
              "increased_risk": {
                "description": "Whether the screening score reaches the instrument threshold.",
                "title": "Increased Risk",
                "type": "boolean"
              },
              "points": {
                "description": "Total screening score.",
                "title": "Points",
                "type": "integer"
              }
            },
            "required": [
              "points",
              "increased_risk"
            ],
            "title": "AdaRiskResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/AdaRiskResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "AdaRiskResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/ada-risk \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"gestational_diabetes\": false,\n  \"parent_or_sibling_history\": true,\n  \"hypertension\": false,\n  \"physically_active\": true,\n  \"weight_chart_points\": 1\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"gestational_diabetes\": false,\n  \"parent_or_sibling_history\": true,\n  \"hypertension\": false,\n  \"physically_active\": true,\n  \"weight_chart_points\": 1\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'gestational_diabetes': False,\n 'hypertension': False,\n 'parent_or_sibling_history': True,\n 'physically_active': True,\n 'sex': 'male',\n 'weight_chart_points': 1}\nprint(calculate(\"ada-risk\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "ada-risk",
            "evidence": {
              "datasets": {},
              "references": [
                "ada-risk"
              ],
              "type": "published_score"
            },
            "method": "ada-seven-item",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "increased_risk": true,
              "points": 5
            },
            "warnings": [
              "Adults without diagnosed diabetes. Supply weight points from the ADA chart. Screening only. The original Bang model excluded gestational diabetes."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Higher ankle systolic pressure / higher brachial systolic pressure.",
      "id": "ankle-brachial-index",
      "limitations": "Calculate each leg separately. Requires compressible arteries.",
      "max_years_exclusive": 125,
      "method": "aha-abi",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "abi-2012"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "dorsalis_pedis_mmhg": {
            "description": "Dorsalis pedis systolic pressure for this leg in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Dorsalis Pedis Mmhg",
            "type": "number"
          },
          "left_arm_mmhg": {
            "description": "Left arm brachial systolic pressure in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Left Arm Mmhg",
            "type": "number"
          },
          "posterior_tibial_mmhg": {
            "description": "Posterior tibial systolic pressure for the same leg in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Posterior Tibial Mmhg",
            "type": "number"
          },
          "right_arm_mmhg": {
            "description": "Right arm brachial systolic pressure in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Right Arm Mmhg",
            "type": "number"
          }
        },
        "required": [
          "left_arm_mmhg",
          "right_arm_mmhg",
          "dorsalis_pedis_mmhg",
          "posterior_tibial_mmhg"
        ],
        "title": "ABI",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "AnkleBrachialIndexResult": {
            "additionalProperties": false,
            "properties": {
              "ratio": {
                "description": "Ankle-to-brachial pressure ratio.",
                "title": "Ratio",
                "type": "number"
              }
            },
            "required": [
              "ratio"
            ],
            "title": "AnkleBrachialIndexResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/AnkleBrachialIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "AnkleBrachialIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/ankle-brachial-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"left_arm_mmhg\": 110,\n  \"right_arm_mmhg\": 120,\n  \"dorsalis_pedis_mmhg\": 108,\n  \"posterior_tibial_mmhg\": 100\n}'",
            "json": "{\n  \"left_arm_mmhg\": 110,\n  \"right_arm_mmhg\": 120,\n  \"dorsalis_pedis_mmhg\": 108,\n  \"posterior_tibial_mmhg\": 100\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'dorsalis_pedis_mmhg': 108,\n 'left_arm_mmhg': 110,\n 'posterior_tibial_mmhg': 100,\n 'right_arm_mmhg': 120}\nprint(calculate(\"ankle-brachial-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "ankle-brachial-index",
            "evidence": {
              "datasets": {},
              "references": [
                "abi-2012"
              ],
              "type": "arithmetic"
            },
            "method": "aha-abi",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "ratio": 0.9
            },
            "warnings": [
              "Calculate each leg separately. Requires compressible arteries."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "π × (LVOT diameter / 2)² × LVOT VTI / aortic VTI",
      "id": "aortic-valve-area",
      "limitations": "Assumes a circular LVOT and valid Doppler measurements.",
      "max_years_exclusive": 125,
      "method": "continuity",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "ase-2017"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "aortic_vti_cm": {
            "description": "Aortic valve velocity-time integral in cm.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Aortic Vti Cm",
            "type": "number"
          },
          "lvot_diameter_cm": {
            "description": "Left ventricular outflow tract diameter in cm.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Lvot Diameter Cm",
            "type": "number"
          },
          "lvot_vti_cm": {
            "description": "Outflow tract velocity-time integral in cm.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Lvot Vti Cm",
            "type": "number"
          }
        },
        "required": [
          "lvot_diameter_cm",
          "lvot_vti_cm",
          "aortic_vti_cm"
        ],
        "title": "Valve",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "AorticValveAreaResult": {
            "additionalProperties": false,
            "properties": {
              "area_cm2": {
                "description": "Estimated valve area in square centimetres.",
                "title": "Area Cm2",
                "type": "number"
              }
            },
            "required": [
              "area_cm2"
            ],
            "title": "AorticValveAreaResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/AorticValveAreaResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "AorticValveAreaResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/aortic-valve-area \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"lvot_diameter_cm\": 2,\n  \"lvot_vti_cm\": 20,\n  \"aortic_vti_cm\": 40\n}'",
            "json": "{\n  \"lvot_diameter_cm\": 2,\n  \"lvot_vti_cm\": 20,\n  \"aortic_vti_cm\": 40\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'aortic_vti_cm': 40, 'lvot_diameter_cm': 2, 'lvot_vti_cm': 20}\nprint(calculate(\"aortic-valve-area\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "aortic-valve-area",
            "evidence": {
              "datasets": {},
              "references": [
                "ase-2017"
              ],
              "type": "published_equation"
            },
            "method": "continuity",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "area_cm2": 1.5707963267948966
            },
            "warnings": [
              "Assumes a circular LVOT and valid Doppler measurements."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "Systolic pressure must exceed diastolic. Supply sex and a height percentile column only for ages 1 through 12.",
      "evidence_type": "guideline_comparison",
      "formula": "Classify by the higher systolic or diastolic band. Before 13 use AAP Tables 3–5.",
      "id": "blood-pressure",
      "limitations": "Single reading only. Ages 1–12 require a local aap.json, sex and a published height percentile column.",
      "max_years_exclusive": 125,
      "method": "bp-category",
      "method_version": "1.0.0",
      "min_years": 1,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "aap-2017",
        "aha-2025"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 1,
            "title": "Age Years",
            "type": "integer"
          },
          "diastolic_mmhg": {
            "description": "Diastolic pressure in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 250,
            "title": "Diastolic Mmhg",
            "type": "integer"
          },
          "height_percentile": {
            "anyOf": [
              {
                "enum": [
                  5,
                  10,
                  25,
                  50,
                  75,
                  90,
                  95
                ],
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Published height percentile column for age and sex. Required only before age 13.",
            "title": "Height Percentile"
          },
          "sex": {
            "anyOf": [
              {
                "enum": [
                  "female",
                  "male"
                ],
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Published table sex for ages 1 through 12. Omit from age 13.",
            "title": "Sex"
          },
          "systolic_mmhg": {
            "description": "Systolic pressure in mmHg, above the diastolic value.",
            "exclusiveMinimum": 0,
            "maximum": 350,
            "title": "Systolic Mmhg",
            "type": "integer"
          }
        },
        "required": [
          "age_years",
          "systolic_mmhg",
          "diastolic_mmhg"
        ],
        "title": "Pressure",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BloodPressureResult": {
            "additionalProperties": false,
            "properties": {
              "category": {
                "description": "Classification in the cited method’s population.",
                "title": "Category",
                "type": "string"
              },
              "guideline": {
                "description": "Identifier of the classification guideline used.",
                "title": "Guideline",
                "type": "string"
              }
            },
            "required": [
              "category",
              "guideline"
            ],
            "title": "BloodPressureResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BloodPressureResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BloodPressureResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/blood-pressure \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 1,\n  \"sex\": \"female\",\n  \"height_percentile\": 50,\n  \"systolic_mmhg\": 103,\n  \"diastolic_mmhg\": 58\n}'",
            "json": "{\n  \"age_years\": 1,\n  \"sex\": \"female\",\n  \"height_percentile\": 50,\n  \"systolic_mmhg\": 103,\n  \"diastolic_mmhg\": 58\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 1,\n 'diastolic_mmhg': 58,\n 'height_percentile': 50,\n 'sex': 'female',\n 'systolic_mmhg': 103}\nprint(calculate(\"blood-pressure\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "blood-pressure",
            "evidence": {
              "datasets": {
                "aap.json": "8b094b825b61d8792afd3f5c46a33168147ec5c54fe52e090ab137932de7befc"
              },
              "references": [
                "aap-2017",
                "aha-2025"
              ],
              "type": "guideline_comparison"
            },
            "method": "bp-category",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "category": "stage_1",
              "guideline": "aap-2017"
            },
            "warnings": [
              "Single reading only. Ages 1–12 require a local aap.json, sex and a published height percentile column."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "BMI = kg / m². Class boundaries 18.5, 25, 30, 35, 40.",
      "id": "bmi",
      "limitations": "CDC adult categories from age 20. Use bmi-for-age for younger people.",
      "max_years_exclusive": 125,
      "method": "quetelet",
      "method_version": "1.0.0",
      "min_years": 20,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "cdc-adult"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 20,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years"
        ],
        "title": "Bmi",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BmiResult": {
            "additionalProperties": false,
            "properties": {
              "bmi_kg_m2": {
                "description": "Body mass index in kg/m².",
                "title": "Bmi Kg M2",
                "type": "number"
              },
              "category": {
                "description": "Classification in the cited method’s population.",
                "title": "Category",
                "type": "string"
              }
            },
            "required": [
              "bmi_kg_m2",
              "category"
            ],
            "title": "BmiResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BmiResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BmiResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/bmi \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50, 'height_cm': 180, 'weight_kg': 81}\nprint(calculate(\"bmi\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "bmi",
            "evidence": {
              "datasets": {},
              "references": [
                "cdc-adult"
              ],
              "type": "published_equation"
            },
            "method": "quetelet",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "bmi_kg_m2": 25.0,
              "category": "overweight"
            },
            "warnings": [
              "CDC adult categories from age 20. Use bmi-for-age for younger people."
            ]
          }
        }
      ]
    },
    {
      "category": "growth",
      "conditions": "Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone. Choose who-2006 through day 1826, who-2007 after day 1826 through completed month 228, or cdc-2022 at 24 to under 240 months.",
      "evidence_type": "reference_lookup",
      "formula": "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3. CDC uses the extended half-normal distribution above P95.",
      "id": "bmi-for-age",
      "limitations": "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.",
      "max_years_exclusive": 20,
      "method": "bmi-lms",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "pediatric",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult"
      ],
      "references": [
        "who-2006",
        "who-2007",
        "cdc-2022"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "height_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Standing height in centimetres.",
            "title": "Height Cm"
          },
          "length_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Recumbent length in centimetres before 24 months.",
            "title": "Length Cm"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "reference": {
            "description": "Growth standard or reference series used.",
            "enum": [
              "who-2006",
              "who-2007",
              "cdc-2022"
            ],
            "title": "Reference",
            "type": "string"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "sex",
          "weight_kg",
          "reference"
        ],
        "title": "BMI",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BmiForAgeResult": {
            "additionalProperties": false,
            "properties": {
              "bmi_kg_m2": {
                "description": "Body mass index in kg/m².",
                "title": "Bmi Kg M2",
                "type": "number"
              },
              "category": {
                "description": "Classification in the cited method’s population.",
                "title": "Category",
                "type": "string"
              },
              "percentile": {
                "description": "Percentile in the reference distribution on a 0 to 100 scale.",
                "title": "Percentile",
                "type": "number"
              },
              "reference": {
                "description": "Growth standard or reference series used.",
                "title": "Reference",
                "type": "string"
              },
              "z_score": {
                "description": "Standard deviation score relative to the selected growth reference.",
                "title": "Z Score",
                "type": "number"
              }
            },
            "required": [
              "bmi_kg_m2",
              "category",
              "reference",
              "z_score",
              "percentile"
            ],
            "title": "BmiForAgeResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BmiForAgeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BmiForAgeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/bmi-for-age \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_months\": 166.59,\n  \"height_cm\": 153.7,\n  \"weight_kg\": 50.7,\n  \"reference\": \"who-2007\"\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_months\": 166.59,\n  \"height_cm\": 153.7,\n  \"weight_kg\": 50.7,\n  \"reference\": \"who-2007\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_months': 166.59,\n 'height_cm': 153.7,\n 'reference': 'who-2007',\n 'sex': 'male',\n 'weight_kg': 50.7}\nprint(calculate(\"bmi-for-age\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "bmi-for-age",
            "evidence": {
              "datasets": {
                "bfa.json": "da712bd9fbe4c0f71ce2f01b7ce3019b185785c59ca39631bc9e1ac299376722"
              },
              "references": [
                "who-2006",
                "who-2007",
                "cdc-2022"
              ],
              "type": "reference_lookup"
            },
            "method": "bmi-lms",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "bmi_kg_m2": 21.46150749523043,
              "category": "within_reference",
              "percentile": 82.6166509022002,
              "reference": "who-2007",
              "z_score": 0.9391241975664769
            },
            "warnings": [
              "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "hip_cm / height_m^1.5 − 18",
      "id": "body-adiposity-index",
      "limitations": "Population dependent estimate from adult cohorts.",
      "max_years_exclusive": 125,
      "method": "bergman",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "bergman-2011"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "hip_cm": {
            "description": "Hip circumference in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Hip Cm",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "hip_cm",
          "height_cm"
        ],
        "title": "Hip",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BodyAdiposityIndexResult": {
            "additionalProperties": false,
            "properties": {
              "bai": {
                "description": "Body adiposity index from hip circumference and height.",
                "title": "Bai",
                "type": "number"
              }
            },
            "required": [
              "bai"
            ],
            "title": "BodyAdiposityIndexResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BodyAdiposityIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BodyAdiposityIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/body-adiposity-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 35,\n  \"hip_cm\": 100,\n  \"height_cm\": 180\n}'",
            "json": "{\n  \"age_years\": 35,\n  \"hip_cm\": 100,\n  \"height_cm\": 180\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 35, 'height_cm': 180, 'hip_cm': 100}\nprint(calculate(\"body-adiposity-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "body-adiposity-index",
            "evidence": {
              "datasets": {},
              "references": [
                "bergman-2011"
              ],
              "type": "published_equation"
            },
            "method": "bergman",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "bai": 23.408666249996102
            },
            "warnings": [
              "Population dependent estimate from adult cohorts."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "For men provide abdomen_cm only, for women waist_cm and hip_cm only. The circumference sum must exceed neck_cm.",
      "evidence_type": "published_equation",
      "formula": "Fat % = 495/density − 450. Density uses sex-specific log10 circumference and height in cm.",
      "id": "body-fat",
      "limitations": "Adult US Navy cohorts. Men measure abdomen at navel. Women measure natural waist and hips.",
      "max_years_exclusive": 125,
      "method": "hodgdon-beckett-siri",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "navy-1984"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "abdomen_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Abdominal circumference at the navel in centimetres.",
            "title": "Abdomen Cm"
          },
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "hip_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Hip circumference in centimetres.",
            "title": "Hip Cm"
          },
          "neck_cm": {
            "description": "Neck circumference in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Neck Cm",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "waist_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Waist circumference in centimetres, using the specified protocol.",
            "title": "Waist Cm"
          }
        },
        "required": [
          "age_years",
          "sex",
          "height_cm",
          "neck_cm"
        ],
        "title": "Navy",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BodyFatResult": {
            "additionalProperties": false,
            "properties": {
              "body_fat_percent": {
                "description": "Body fat as a percentage of weight, on a 0 to 100 scale.",
                "title": "Body Fat Percent",
                "type": "number"
              }
            },
            "required": [
              "body_fat_percent"
            ],
            "title": "BodyFatResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BodyFatResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BodyFatResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/body-fat \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_years\": 40,\n  \"neck_cm\": 40,\n  \"abdomen_cm\": 90,\n  \"height_cm\": 180\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_years\": 40,\n  \"neck_cm\": 40,\n  \"abdomen_cm\": 90,\n  \"height_cm\": 180\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'abdomen_cm': 90,\n 'age_years': 40,\n 'height_cm': 180,\n 'neck_cm': 40,\n 'sex': 'male'}\nprint(calculate(\"body-fat\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "body-fat",
            "evidence": {
              "datasets": {},
              "references": [
                "navy-1984"
              ],
              "type": "published_equation"
            },
            "method": "hodgdon-beckett-siri",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "body_fat_percent": 18.367495150229843
            },
            "warnings": [
              "Adult US Navy cohorts. Men measure abdomen at navel. Women measure natural waist and hips."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "ABSI = waist_m / (BMI^(2/3) √height_m). BRI = 364.2 − 365.5 √(1 − (waist/(π height))²). Conicity = waist_m / (0.109 √(kg/m)).",
      "id": "body-shape",
      "limitations": "Raw indices only. Follow each study's waist measurement protocol.",
      "max_years_exclusive": 125,
      "method": "absi-bri-conicity",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "krakauer-2012",
        "thomas-2013",
        "valdez-1993"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "waist_cm": {
            "description": "Waist circumference in centimetres, using the specified protocol.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Waist Cm",
            "type": "number"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years",
          "waist_cm"
        ],
        "title": "Waist",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BodyShapeResult": {
            "additionalProperties": false,
            "properties": {
              "absi": {
                "description": "A Body Shape Index using metres and kilograms.",
                "title": "Absi",
                "type": "number"
              },
              "bri": {
                "description": "Dimensionless body roundness index.",
                "title": "Bri",
                "type": "number"
              },
              "conicity": {
                "description": "Dimensionless conicity index.",
                "title": "Conicity",
                "type": "number"
              }
            },
            "required": [
              "absi",
              "bri",
              "conicity"
            ],
            "title": "BodyShapeResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BodyShapeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BodyShapeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/body-shape \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"waist_cm\": 90\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"waist_cm\": 90\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'height_cm': 180,\n 'waist_cm': 90,\n 'weight_kg': 81}\nprint(calculate(\"body-shape\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "body-shape",
            "evidence": {
              "datasets": {},
              "references": [
                "krakauer-2012",
                "thomas-2013",
                "valdez-1993"
              ],
              "type": "published_equation"
            },
            "method": "absi-bri-conicity",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "absi": 0.07845962916070984,
              "bri": 3.3588030217017035,
              "conicity": 1.2308631068806182
            },
            "warnings": [
              "Raw indices only. Follow each study's waist measurement protocol."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "√(height_cm × weight_kg / 3600)",
      "id": "body-surface-area",
      "limitations": "Geometric estimate only.",
      "max_years_exclusive": 125,
      "method": "mosteller",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "mosteller-1987"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm"
        ],
        "title": "Body",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "BodySurfaceAreaResult": {
            "additionalProperties": false,
            "properties": {
              "area_m2": {
                "description": "Estimated body surface area in square metres.",
                "title": "Area M2",
                "type": "number"
              }
            },
            "required": [
              "area_m2"
            ],
            "title": "BodySurfaceAreaResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/BodySurfaceAreaResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "BodySurfaceAreaResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/body-surface-area \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"height_cm\": 180,\n  \"weight_kg\": 80\n}'",
            "json": "{\n  \"height_cm\": 180,\n  \"weight_kg\": 80\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'height_cm': 180, 'weight_kg': 80}\nprint(calculate(\"body-surface-area\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "body-surface-area",
            "evidence": {
              "datasets": {},
              "references": [
                "mosteller-1987"
              ],
              "type": "published_equation"
            },
            "method": "mosteller",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "area_m2": 2.0
            },
            "warnings": [
              "Geometric estimate only."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Sum doses over one day. Compare total and largest single occasion to EFSA reference levels.",
      "id": "caffeine-exposure",
      "limitations": "Healthy populations. Pediatric reference from age three is weight based. Combine simultaneous sources. No intake recommendation.",
      "max_years_exclusive": 125,
      "method": "efsa-2015",
      "method_version": "1.0.0",
      "min_years": 3,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "efsa-caffeine"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "doses_mg": {
            "description": "Caffeine in mg per occasion, including all sources over one day.",
            "items": {
              "maximum": 10000000.0,
              "minimum": 0,
              "type": "number"
            },
            "maxItems": 100,
            "minItems": 1,
            "title": "Doses Mg",
            "type": "array"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "stage": {
            "default": "standard",
            "description": "Adult pregnancy or lactation, or standard reference.",
            "enum": [
              "standard",
              "pregnant",
              "lactating"
            ],
            "title": "Stage",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "doses_mg"
        ],
        "title": "Caffeine",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "CaffeineExposureResult": {
            "additionalProperties": false,
            "properties": {
              "above_daily": {
                "description": "Daily total exceeds the comparison level.",
                "title": "Above Daily",
                "type": "boolean"
              },
              "above_single": {
                "description": "An occasion exceeds the comparison level.",
                "title": "Above Single",
                "type": "boolean"
              },
              "daily_reference_mg": {
                "description": "Daily comparison level in mg.",
                "title": "Daily Reference Mg",
                "type": "number"
              },
              "largest_dose_mg": {
                "description": "Largest reported occasion in mg.",
                "title": "Largest Dose Mg",
                "type": "number"
              },
              "mg_per_kg": {
                "description": "Daily caffeine in mg per kg of body weight.",
                "title": "Mg Per Kg",
                "type": "number"
              },
              "single_reference_mg": {
                "description": "Single-occasion comparison level in mg.",
                "title": "Single Reference Mg",
                "type": "number"
              },
              "total_mg": {
                "description": "Total daily caffeine in mg.",
                "title": "Total Mg",
                "type": "number"
              }
            },
            "required": [
              "total_mg",
              "mg_per_kg",
              "daily_reference_mg",
              "largest_dose_mg",
              "single_reference_mg",
              "above_daily",
              "above_single"
            ],
            "title": "CaffeineExposureResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/CaffeineExposureResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "CaffeineExposureResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/caffeine-exposure \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 39,\n  \"weight_kg\": 70,\n  \"doses_mg\": [\n    100,\n    80,\n    40\n  ]\n}'",
            "json": "{\n  \"age_years\": 39,\n  \"weight_kg\": 70,\n  \"doses_mg\": [\n    100,\n    80,\n    40\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 39, 'doses_mg': [100, 80, 40], 'weight_kg': 70}\nprint(calculate(\"caffeine-exposure\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "caffeine-exposure",
            "evidence": {
              "datasets": {},
              "references": [
                "efsa-caffeine"
              ],
              "type": "guideline_comparison"
            },
            "method": "efsa-2015",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "above_daily": false,
              "above_single": false,
              "daily_reference_mg": 400.0,
              "largest_dose_mg": 100.0,
              "mg_per_kg": 3.142857142857143,
              "single_reference_mg": 200.0,
              "total_mg": 220.0
            },
            "warnings": [
              "Healthy populations. Pediatric reference from age three is weight based. Combine simultaneous sources. No intake recommendation."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Sum recorded caffeine from bedtime minus window_hours through bedtime, including both endpoints.",
      "id": "caffeine-timing",
      "limitations": "Logged doses during the preceding 24 hours only. No metabolic clearance or sleep effect is estimated.",
      "max_years_exclusive": 125,
      "method": "pre-bed-window",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "efsa-caffeine"
      ],
      "requestSchema": {
        "$defs": {
          "Dose": {
            "additionalProperties": false,
            "properties": {
              "at": {
                "description": "At as an ISO timestamp with explicit UTC offset or Z.",
                "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
                "title": "At",
                "type": "string"
              },
              "mg": {
                "description": "Caffeine in milligrams.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Mg",
                "type": "number"
              }
            },
            "required": [
              "at",
              "mg"
            ],
            "title": "Dose",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "bedtime": {
            "description": "Bedtime as an ISO timestamp with explicit UTC offset or Z.",
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
            "title": "Bedtime",
            "type": "string"
          },
          "doses": {
            "description": "Timestamped doses in the 24 hours ending at bedtime.",
            "items": {
              "$ref": "#/$defs/Dose"
            },
            "maxItems": 100,
            "minItems": 1,
            "title": "Doses",
            "type": "array"
          },
          "window_hours": {
            "description": "Duration before bedtime in elapsed hours.",
            "exclusiveMinimum": 0,
            "maximum": 24,
            "title": "Window Hours",
            "type": "number"
          }
        },
        "required": [
          "bedtime",
          "window_hours",
          "doses"
        ],
        "title": "Timing",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "CaffeineTimingResult": {
            "additionalProperties": false,
            "properties": {
              "last_dose_hours_before": {
                "description": "Elapsed hours from the latest dose to bedtime.",
                "title": "Last Dose Hours Before",
                "type": "number"
              },
              "within_window_mg": {
                "description": "Caffeine in the requested interval, in mg.",
                "title": "Within Window Mg",
                "type": "number"
              }
            },
            "required": [
              "within_window_mg",
              "last_dose_hours_before"
            ],
            "title": "CaffeineTimingResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/CaffeineTimingResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "CaffeineTimingResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/caffeine-timing \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"doses\": [\n    {\n      \"at\": \"2026-03-20T09:00:00Z\",\n      \"mg\": 90\n    },\n    {\n      \"at\": \"2026-03-20T17:00:00Z\",\n      \"mg\": 65\n    }\n  ],\n  \"bedtime\": \"2026-03-20T23:00:00Z\",\n  \"window_hours\": 6\n}'",
            "json": "{\n  \"doses\": [\n    {\n      \"at\": \"2026-03-20T09:00:00Z\",\n      \"mg\": 90\n    },\n    {\n      \"at\": \"2026-03-20T17:00:00Z\",\n      \"mg\": 65\n    }\n  ],\n  \"bedtime\": \"2026-03-20T23:00:00Z\",\n  \"window_hours\": 6\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'bedtime': '2026-03-20T23:00:00Z',\n 'doses': [{'at': '2026-03-20T09:00:00Z', 'mg': 90},\n           {'at': '2026-03-20T17:00:00Z', 'mg': 65}],\n 'window_hours': 6}\nprint(calculate(\"caffeine-timing\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "caffeine-timing",
            "evidence": {
              "datasets": {},
              "references": [
                "efsa-caffeine"
              ],
              "type": "descriptive_statistic"
            },
            "method": "pre-bed-window",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "last_dose_hours_before": 6.0,
              "within_window_mg": 65.0
            },
            "warnings": [
              "Logged doses during the preceding 24 hours only. No metabolic clearance or sleep effect is estimated."
            ]
          }
        }
      ]
    },
    {
      "category": "conversion",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "mg/dL × analyte factor → mmol/L. Inverse divides by the same factor.",
      "id": "concentration",
      "limitations": "Factors are specific to the named analyte.",
      "max_years_exclusive": 125,
      "method": "si-conversion",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "si"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "analyte": {
            "description": "Substance whose conversion factor to use.",
            "enum": [
              "glucose",
              "cholesterol",
              "triglycerides"
            ],
            "title": "Analyte",
            "type": "string"
          },
          "unit": {
            "description": "Unit of the accompanying measurement.",
            "enum": [
              "mg/dL",
              "mmol/L"
            ],
            "title": "Unit",
            "type": "string"
          },
          "value": {
            "description": "Numeric measurement in the indicated unit.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Value",
            "type": "number"
          }
        },
        "required": [
          "analyte",
          "unit",
          "value"
        ],
        "title": "Analyte",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "ConcentrationResult": {
            "additionalProperties": false,
            "properties": {
              "unit": {
                "description": "Unit of the accompanying measurement.",
                "title": "Unit",
                "type": "string"
              },
              "value": {
                "description": "Numeric measurement in the indicated unit.",
                "title": "Value",
                "type": "number"
              }
            },
            "required": [
              "value",
              "unit"
            ],
            "title": "ConcentrationResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/ConcentrationResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "ConcentrationResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/concentration \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"analyte\": \"glucose\",\n  \"unit\": \"mg/dL\",\n  \"value\": 100\n}'",
            "json": "{\n  \"analyte\": \"glucose\",\n  \"unit\": \"mg/dL\",\n  \"value\": 100\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'analyte': 'glucose', 'unit': 'mg/dL', 'value': 100}\nprint(calculate(\"concentration\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "concentration",
            "evidence": {
              "datasets": {},
              "references": [
                "si"
              ],
              "type": "arithmetic"
            },
            "method": "si-conversion",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "unit": "mmol/L",
              "value": 5.55
            },
            "warnings": [
              "Factors are specific to the named analyte."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Yield = final edible grams / initial edible grams.",
      "id": "cooking-yield",
      "limitations": "Include all ingredients before cooking. Mass changes do not imply nutrient retention.",
      "max_years_exclusive": 125,
      "method": "mass-yield",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "faorecipe"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "cooked_g": {
            "description": "Final edible weight after cooking in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Cooked G",
            "type": "number"
          },
          "raw_g": {
            "description": "Weight before cooking in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Raw G",
            "type": "number"
          }
        },
        "required": [
          "raw_g",
          "cooked_g"
        ],
        "title": "Yield",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "CookingYieldResult": {
            "additionalProperties": false,
            "properties": {
              "change_g": {
                "description": "Final minus initial mass in grams.",
                "title": "Change G",
                "type": "number"
              },
              "yield_factor": {
                "description": "Final edible mass divided by initial edible mass.",
                "title": "Yield Factor",
                "type": "number"
              }
            },
            "required": [
              "yield_factor",
              "change_g"
            ],
            "title": "CookingYieldResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/CookingYieldResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "CookingYieldResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/cooking-yield \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"raw_g\": 500,\n  \"cooked_g\": 350\n}'",
            "json": "{\n  \"raw_g\": 500,\n  \"cooked_g\": 350\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'cooked_g': 350, 'raw_g': 500}\nprint(calculate(\"cooking-yield\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "cooking-yield",
            "evidence": {
              "datasets": {},
              "references": [
                "faorecipe"
              ],
              "type": "arithmetic"
            },
            "method": "mass-yield",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "change_g": -150.0,
              "yield_factor": 0.7
            },
            "warnings": [
              "Include all ingredients before cooking. Mass changes do not imply nutrient retention."
            ]
          }
        }
      ]
    },
    {
      "category": "optimization",
      "conditions": "",
      "evidence_type": "optimization",
      "formula": "Minimize daily cost or absolute gram changes from current intake, plus optional per-100 g penalties. Limits and min/max weights apply per day.",
      "id": "diet-optimization",
      "limitations": "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred.",
      "max_years_exclusive": 125,
      "method": "bounded-diet",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "cost-diet",
        "linear-diet",
        "highs"
      ],
      "requestSchema": {
        "$defs": {
          "Bound": {
            "additionalProperties": false,
            "properties": {
              "maximum": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Inclusive upper limit in the named nutrient unit.",
                "title": "Maximum"
              },
              "minimum": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Inclusive lower limit in the named nutrient unit.",
                "title": "Minimum"
              }
            },
            "title": "Bound",
            "type": "object"
          },
          "Food": {
            "additionalProperties": false,
            "properties": {
              "available_g": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Total available grams across the entire plan.",
                "title": "Available G"
              },
              "cost_per_100g": {
                "description": "Price of 100 edible grams in one consistent currency.",
                "maximum": 10000000.0,
                "minimum": 0,
                "title": "Cost Per 100G",
                "type": "number"
              },
              "current_g": {
                "$ref": "#/$defs/Grams",
                "default": 0,
                "description": "Baseline daily grams for the minimum-change objective."
              },
              "excluded": {
                "default": false,
                "description": "Require zero consumption of this candidate.",
                "title": "Excluded",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "increment_g": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Step"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Optional fixed portion increment in grams per meal."
              },
              "max_g": {
                "$ref": "#/$defs/Grams",
                "description": "Maximum daily grams for this candidate."
              },
              "max_meals": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/SlotCount"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Maximum number of meal appearances over the entire plan."
              },
              "min_g": {
                "$ref": "#/$defs/Grams",
                "default": 0,
                "description": "Minimum daily grams for this candidate."
              },
              "nutrients": {
                "additionalProperties": {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                "description": "Known amounts per 100 edible grams. Include every constrained nutrient.",
                "title": "Nutrients",
                "type": "object"
              },
              "preference_penalty": {
                "default": 0,
                "description": "Additional objective units per 100 g, in currency or deviation grams.",
                "maximum": 10000000.0,
                "minimum": 0,
                "title": "Preference Penalty",
                "type": "number"
              }
            },
            "required": [
              "id",
              "nutrients",
              "cost_per_100g",
              "max_g"
            ],
            "title": "Food",
            "type": "object"
          },
          "Grams": {
            "maximum": 50000,
            "minimum": 0,
            "type": "number"
          },
          "SlotCount": {
            "maximum": 42,
            "minimum": 1,
            "type": "integer"
          },
          "Step": {
            "maximum": 50000,
            "minimum": 0.01,
            "type": "number"
          }
        },
        "additionalProperties": false,
        "properties": {
          "budget": {
            "anyOf": [
              {
                "maximum": 10000000.0,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Maximum total monetary cost across all days.",
            "title": "Budget"
          },
          "candidates": {
            "description": "Unique candidate foods with composition per 100 edible grams.",
            "items": {
              "$ref": "#/$defs/Food"
            },
            "maxItems": 64,
            "minItems": 1,
            "title": "Candidates",
            "type": "array"
          },
          "limits": {
            "additionalProperties": {
              "$ref": "#/$defs/Bound"
            },
            "description": "Required daily bounds by nutrient identifier. Include energy_kcal for energy constraints.",
            "maxProperties": 48,
            "minProperties": 1,
            "title": "Limits",
            "type": "object"
          },
          "objective": {
            "default": "minimum_cost",
            "description": "Minimize monetary cost or absolute gram deviations plus stated penalties.",
            "enum": [
              "minimum_cost",
              "minimum_change"
            ],
            "title": "Objective",
            "type": "string"
          }
        },
        "required": [
          "candidates",
          "limits"
        ],
        "title": "Problem",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "DietOptimizationResult": {
            "additionalProperties": false,
            "properties": {
              "allocation_g": {
                "description": "Grams per candidate for each chronological slot.",
                "items": {
                  "additionalProperties": {
                    "type": "number"
                  },
                  "type": "object"
                },
                "title": "Allocation G",
                "type": "array"
              },
              "cost": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Total monetary cost without preference penalties.",
                "title": "Cost"
              },
              "daily_totals": {
                "description": "Recomputed amounts for constrained nutrients on each day.",
                "items": {
                  "additionalProperties": {
                    "type": "number"
                  },
                  "type": "object"
                },
                "title": "Daily Totals",
                "type": "array"
              },
              "margins": {
                "description": "Daily remaining distances to each nutrient bound.",
                "items": {
                  "additionalProperties": {
                    "$ref": "#/$defs/Slack"
                  },
                  "type": "object"
                },
                "title": "Margins",
                "type": "array"
              },
              "objective": {
                "description": "Minimize monetary cost or absolute gram deviations plus stated penalties.",
                "title": "Objective",
                "type": "string"
              },
              "objective_value": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Final verified objective, including penalties.",
                "title": "Objective Value"
              },
              "status": {
                "description": "Optimal, infeasible, unbounded, limit or solver_error.",
                "title": "Status",
                "type": "string"
              }
            },
            "required": [
              "status",
              "objective",
              "objective_value",
              "cost",
              "allocation_g",
              "daily_totals",
              "margins"
            ],
            "title": "DietOptimizationResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Slack": {
            "additionalProperties": false,
            "properties": {
              "above_minimum": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Achieved amount minus specified lower bound.",
                "title": "Above Minimum"
              },
              "below_maximum": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Specified upper bound minus achieved amount.",
                "title": "Below Maximum"
              }
            },
            "required": [
              "above_minimum",
              "below_maximum"
            ],
            "title": "Slack",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/DietOptimizationResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "DietOptimizationResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/diet-optimization \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"candidates\": [\n    {\n      \"id\": \"a\",\n      \"cost_per_100g\": 1,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 100,\n        \"protein_g\": 10\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"cost_per_100g\": 2.5,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 200,\n        \"protein_g\": 10\n      }\n    }\n  ],\n  \"limits\": {\n    \"energy_kcal\": {\n      \"minimum\": 300,\n      \"maximum\": 400\n    },\n    \"protein_g\": {\n      \"minimum\": 25\n    }\n  }\n}'",
            "json": "{\n  \"candidates\": [\n    {\n      \"id\": \"a\",\n      \"cost_per_100g\": 1,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 100,\n        \"protein_g\": 10\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"cost_per_100g\": 2.5,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 200,\n        \"protein_g\": 10\n      }\n    }\n  ],\n  \"limits\": {\n    \"energy_kcal\": {\n      \"minimum\": 300,\n      \"maximum\": 400\n    },\n    \"protein_g\": {\n      \"minimum\": 25\n    }\n  }\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'candidates': [{'cost_per_100g': 1,\n                 'id': 'a',\n                 'max_g': 300,\n                 'nutrients': {'energy_kcal': 100,\n                               'protein_g': 10}},\n                {'cost_per_100g': 2.5,\n                 'id': 'b',\n                 'max_g': 300,\n                 'nutrients': {'energy_kcal': 200,\n                               'protein_g': 10}}],\n 'limits': {'energy_kcal': {'maximum': 400, 'minimum': 300},\n            'protein_g': {'minimum': 25}}}\nprint(calculate(\"diet-optimization\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "diet-optimization",
            "evidence": {
              "datasets": {},
              "references": [
                "cost-diet",
                "linear-diet",
                "highs"
              ],
              "type": "optimization"
            },
            "method": "bounded-diet",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "allocation_g": [
                {
                  "a": 300.0,
                  "b": 0.0
                }
              ],
              "cost": 3.0,
              "daily_totals": [
                {
                  "energy_kcal": 300.0,
                  "protein_g": 30.0
                }
              ],
              "margins": [
                {
                  "energy_kcal": {
                    "above_minimum": 0.0,
                    "below_maximum": 100.0
                  },
                  "protein_g": {
                    "above_minimum": 5.0,
                    "below_maximum": null
                  }
                }
              ],
              "objective": "minimum_cost",
              "objective_value": 3.0,
              "status": "optimal"
            },
            "warnings": [
              "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Mean and population SD across reported days per nutrient. Include null placeholders for missing days.",
      "id": "dietary-intake-summary",
      "limitations": "One daily total per consecutive local calendar day. Recording variability is not an estimate of physiological requirement.",
      "max_years_exclusive": 125,
      "method": "recorded-days",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "dri-assessment"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "days": {
            "description": "Consecutive daily nutrient totals with null for missing days.",
            "items": {
              "anyOf": [
                {
                  "$ref": "#/$defs/Amounts"
                },
                {
                  "type": "null"
                }
              ]
            },
            "maxItems": 366,
            "minItems": 1,
            "title": "Days",
            "type": "array"
          },
          "keys": {
            "description": "Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients.",
            "items": {
              "type": "string"
            },
            "maxItems": 92,
            "minItems": 1,
            "title": "Keys",
            "type": "array"
          }
        },
        "required": [
          "keys",
          "days"
        ],
        "title": "Diary",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "DailyStats": {
            "additionalProperties": false,
            "properties": {
              "coverage_fraction": {
                "description": "Fraction of the defined observation window with usable data.",
                "title": "Coverage Fraction",
                "type": "number"
              },
              "known_sum": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Sum across observed days or null without records.",
                "title": "Known Sum"
              },
              "mean": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Mean across observed days.",
                "title": "Mean"
              },
              "observed_days": {
                "description": "Days reporting this nutrient.",
                "title": "Observed Days",
                "type": "integer"
              },
              "quartiles": {
                "anyOf": [
                  {
                    "items": {
                      "type": "number"
                    },
                    "type": "array"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "25th, 50th and 75th percentiles using inclusive linear interpolation, for two or more observations.",
                "title": "Quartiles"
              },
              "sd": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Population standard deviation for at least two recorded days.",
                "title": "Sd"
              }
            },
            "required": [
              "observed_days",
              "mean",
              "sd",
              "known_sum",
              "quartiles",
              "coverage_fraction"
            ],
            "title": "DailyStats",
            "type": "object"
          },
          "DietaryIntakeSummaryResult": {
            "additionalProperties": false,
            "properties": {
              "calendar_days": {
                "description": "Days in the diary including gaps.",
                "title": "Calendar Days",
                "type": "integer"
              },
              "summary": {
                "additionalProperties": {
                  "$ref": "#/$defs/DailyStats"
                },
                "description": "Statistics by nutrient identifier.",
                "title": "Summary",
                "type": "object"
              }
            },
            "required": [
              "calendar_days",
              "summary"
            ],
            "title": "DietaryIntakeSummaryResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/DietaryIntakeSummaryResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "DietaryIntakeSummaryResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/dietary-intake-summary \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"days\": [\n    {\n      \"fiber_g\": 23\n    },\n    null,\n    {\n      \"fiber_g\": 27\n    }\n  ],\n  \"keys\": [\n    \"fiber_g\"\n  ]\n}'",
            "json": "{\n  \"days\": [\n    {\n      \"fiber_g\": 23\n    },\n    null,\n    {\n      \"fiber_g\": 27\n    }\n  ],\n  \"keys\": [\n    \"fiber_g\"\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'days': [{'fiber_g': 23}, None, {'fiber_g': 27}],\n 'keys': ['fiber_g']}\nprint(calculate(\"dietary-intake-summary\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "dietary-intake-summary",
            "evidence": {
              "datasets": {},
              "references": [
                "dri-assessment"
              ],
              "type": "descriptive_statistic"
            },
            "method": "recorded-days",
            "method_version": "1.0.0",
            "quality": {
              "complete": false,
              "estimated_inputs": [],
              "missing_inputs": [
                "fiber_g"
              ]
            },
            "result": {
              "calendar_days": 3,
              "summary": {
                "fiber_g": {
                  "coverage_fraction": 0.6666666666666666,
                  "known_sum": 50.0,
                  "mean": 25.0,
                  "observed_days": 2,
                  "quartiles": [
                    24.0,
                    25.0,
                    26.0
                  ],
                  "sd": 2.0
                }
              }
            },
            "warnings": [
              "One daily total per consecutive local calendar day. Recording variability is not an estimate of physiological requirement."
            ]
          }
        }
      ]
    },
    {
      "category": "nutrition",
      "conditions": "Supply one age field or both ISO dates, never both forms. For infants omit energy_kcal. Pregnancy and lactation use the female reference from ages 14 through 50. Nutrient types, daily units and exceptions are in the method notes.",
      "evidence_type": "reference_lookup",
      "formula": "Select by completed age, sex and life stage. AMDR in percent of energy.",
      "id": "dietary-reference",
      "limitations": "Requires a local dri.json for US/Canada reference values. Optional energy_kcal yields gram ranges from age one and separate WHO fat limits from age two. ND omitted. Check nutrient forms and UL exceptions.",
      "max_years_exclusive": 125,
      "method": "dri-tables",
      "method_version": "1.1.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "dri-tables",
        "atwater",
        "who-fats-2023"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "energy_kcal": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "title": "Energy Kcal"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "stage": {
            "default": "standard",
            "description": "Dietary life stage. Pregnancy and lactation tables require ages 14 through 50.",
            "enum": [
              "standard",
              "pregnant",
              "lactating"
            ],
            "title": "Stage",
            "type": "string"
          }
        },
        "required": [
          "sex"
        ],
        "title": "Dietary",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "DietaryReferenceResult": {
            "additionalProperties": false,
            "properties": {
              "amdr_grams_day": {
                "anyOf": [
                  {
                    "additionalProperties": {
                      "items": {
                        "type": "number"
                      },
                      "type": "array"
                    },
                    "type": "object"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Independent daily gram ranges when energy is supplied from age one.",
                "title": "Amdr Grams Day"
              },
              "amdr_percent": {
                "additionalProperties": {
                  "items": {
                    "type": "number"
                  },
                  "type": "array"
                },
                "description": "Acceptable macronutrient distribution ranges as percentages of energy.",
                "title": "Amdr Percent",
                "type": "object"
              },
              "group": {
                "description": "Selected dietary reference table row.",
                "title": "Group",
                "type": "string"
              },
              "values": {
                "additionalProperties": {
                  "additionalProperties": {
                    "type": "number"
                  },
                  "type": "object"
                },
                "description": "Nutrient reference entries keyed by nutrient and reference type. Units appear in the keys.",
                "title": "Values",
                "type": "object"
              },
              "who_fat_limits_grams_day": {
                "anyOf": [
                  {
                    "additionalProperties": {
                      "type": "number"
                    },
                    "type": "object"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Saturated and trans fat limits in g/day when energy is supplied from age two.",
                "title": "Who Fat Limits Grams Day"
              }
            },
            "required": [
              "group",
              "values",
              "amdr_percent",
              "amdr_grams_day",
              "who_fat_limits_grams_day"
            ],
            "title": "DietaryReferenceResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/DietaryReferenceResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "DietaryReferenceResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/dietary-reference \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 15,\n  \"sex\": \"female\",\n  \"energy_kcal\": 2000\n}'",
            "json": "{\n  \"age_years\": 15,\n  \"sex\": \"female\",\n  \"energy_kcal\": 2000\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 15, 'energy_kcal': 2000, 'sex': 'female'}\nprint(calculate(\"dietary-reference\", **inputs))"
          },
          "label": "Example with nutrient values omitted",
          "response": {
            "calculator": "dietary-reference",
            "evidence": {
              "datasets": {
                "dri.json": "9121fd1132cd6ed9f7ac8d4b3269284758fd7b34d2571228c72550fcfa3693fa"
              },
              "references": [
                "dri-tables",
                "atwater",
                "who-fats-2023"
              ],
              "type": "reference_lookup"
            },
            "method": "dri-tables",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amdr_grams_day": {
                "alpha_linolenic_acid": [
                  1.3333333333333333,
                  2.6666666666666665
                ],
                "carbohydrate": [
                  225.0,
                  325.0
                ],
                "fat": [
                  55.55555555555556,
                  77.77777777777777
                ],
                "linoleic_acid": [
                  11.11111111111111,
                  22.22222222222222
                ],
                "protein": [
                  50.0,
                  150.0
                ]
              },
              "amdr_percent": {
                "alpha_linolenic_acid": [
                  0.6,
                  1.2
                ],
                "carbohydrate": [
                  45.0,
                  65.0
                ],
                "fat": [
                  25.0,
                  35.0
                ],
                "linoleic_acid": [
                  5.0,
                  10.0
                ],
                "protein": [
                  10.0,
                  30.0
                ]
              },
              "group": "female14",
              "values": {},
              "who_fat_limits_grams_day": {
                "saturated_fat": 22.22222222222222,
                "trans_fat": 2.2222222222222223
              }
            },
            "warnings": [
              "Requires a local dri.json for US/Canada reference values. Optional energy_kcal yields gram ranges from age one and separate WHO fat limits from age two. ND omitted. Check nutrient forms and UL exceptions."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Edible grams = purchased grams × edible percent / 100.",
      "id": "edible-portion",
      "limitations": "Use an externally verified fraction for this preparation.",
      "max_years_exclusive": 125,
      "method": "edible-fraction",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "edible_percent": {
            "description": "Edible fraction expressed as a percentage of purchased weight.",
            "maximum": 100,
            "minimum": 0,
            "title": "Edible Percent",
            "type": "number"
          },
          "purchased_g": {
            "description": "Purchased mass before removing inedible parts, in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Purchased G",
            "type": "number"
          }
        },
        "required": [
          "purchased_g",
          "edible_percent"
        ],
        "title": "Edible",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "EdiblePortionResult": {
            "additionalProperties": false,
            "properties": {
              "edible_g": {
                "description": "Edible mass in grams.",
                "title": "Edible G",
                "type": "number"
              },
              "refuse_g": {
                "description": "Inedible mass in grams.",
                "title": "Refuse G",
                "type": "number"
              }
            },
            "required": [
              "edible_g",
              "refuse_g"
            ],
            "title": "EdiblePortionResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/EdiblePortionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "EdiblePortionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/edible-portion \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"purchased_g\": 250,\n  \"edible_percent\": 80\n}'",
            "json": "{\n  \"purchased_g\": 250,\n  \"edible_percent\": 80\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'edible_percent': 80, 'purchased_g': 250}\nprint(calculate(\"edible-portion\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "edible-portion",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion"
              ],
              "type": "arithmetic"
            },
            "method": "edible-fraction",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "edible_g": 200.0,
              "refuse_g": 50.0
            },
            "warnings": [
              "Use an externally verified fraction for this preparation."
            ]
          }
        }
      ]
    },
    {
      "category": "energy",
      "conditions": "Supply one age field or both ISO dates, never both forms. Before age three omit PAL and activity. From age three supply exactly one. From gestational week 14 include pre_pregnancy_bmi. Pregnancy and lactation are mutually exclusive and require the female reference from ages 14 through 50.",
      "evidence_type": "published_equation",
      "formula": "EER = intercept + a × years + b × cm + c × kg + growth or life-stage cost.",
      "id": "energy-requirement",
      "limitations": "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only.",
      "max_years_exclusive": 125,
      "method": "dri-2023",
      "method_version": "1.1.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "dri-energy-2023"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "activity": {
            "anyOf": [
              {
                "enum": [
                  "inactive",
                  "low_active",
                  "active",
                  "very_active"
                ],
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Activity band for the method and age group.",
            "title": "Activity"
          },
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "breastfeeding": {
            "anyOf": [
              {
                "enum": [
                  "months_0_6",
                  "months_7_12"
                ],
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Postpartum feeding period. Omit outside lactation.",
            "title": "Breastfeeding"
          },
          "gestation_weeks": {
            "anyOf": [
              {
                "maximum": 42,
                "minimum": 1,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Completed gestational weeks. Omit outside pregnancy.",
            "title": "Gestation Weeks"
          },
          "height_cm": {
            "description": "Stature in cm. Use recumbent length before age two.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "pal": {
            "anyOf": [
              {
                "exclusiveMaximum": 2.5,
                "minimum": 1,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Dimensionless physical activity level for the selected method.",
            "title": "Pal"
          },
          "pre_pregnancy_bmi": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 100,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Pre-pregnancy BMI in kg/m². Required only from week 14.",
            "title": "Pre Pregnancy Bmi"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "sex",
          "weight_kg",
          "height_cm"
        ],
        "title": "Energy",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "EnergyRequirementResult": {
            "additionalProperties": false,
            "properties": {
              "activity": {
                "anyOf": [
                  {
                    "type": "string"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Activity band for the method and age group.",
                "title": "Activity"
              },
              "adjustment_kcal_day": {
                "description": "Growth or life-stage component in kcal/day, already included.",
                "title": "Adjustment Kcal Day",
                "type": "number"
              },
              "kcal_day": {
                "description": "Estimated daily energy in kcal/day.",
                "title": "Kcal Day",
                "type": "number"
              }
            },
            "required": [
              "kcal_day",
              "activity",
              "adjustment_kcal_day"
            ],
            "title": "EnergyRequirementResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/EnergyRequirementResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "EnergyRequirementResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/energy-requirement \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"height_cm\": 50,\n  \"weight_kg\": 3.5\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"height_cm\": 50,\n  \"weight_kg\": 3.5\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_days': 0,\n 'height_cm': 50,\n 'sex': 'male',\n 'weight_kg': 3.5}\nprint(calculate(\"energy-requirement\", **inputs))"
          },
          "label": "Newborn",
          "response": {
            "calculator": "energy-requirement",
            "evidence": {
              "datasets": {},
              "references": [
                "dri-energy-2023"
              ],
              "type": "published_equation"
            },
            "method": "dri-2023",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "activity": null,
              "adjustment_kcal_day": 200.0,
              "kcal_day": 427.26
            },
            "warnings": [
              "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/energy-requirement \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 13,\n  \"height_cm\": 150,\n  \"weight_kg\": 45,\n  \"sex\": \"female\",\n  \"pal\": 1.6\n}'",
            "json": "{\n  \"age_years\": 13,\n  \"height_cm\": 150,\n  \"weight_kg\": 45,\n  \"sex\": \"female\",\n  \"pal\": 1.6\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 13,\n 'height_cm': 150,\n 'pal': 1.6,\n 'sex': 'female',\n 'weight_kg': 45}\nprint(calculate(\"energy-requirement\", **inputs))"
          },
          "label": "Adolescent with PAL",
          "response": {
            "calculator": "energy-requirement",
            "evidence": {
              "datasets": {},
              "references": [
                "dri-energy-2023"
              ],
              "type": "published_equation"
            },
            "method": "dri-2023",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "activity": "active",
              "adjustment_kcal_day": 30.0,
              "kcal_day": 2137.5
            },
            "warnings": [
              "Supply activity or PAL from age three and neither before three. Under two use recumbent length in height_cm. Term infants only."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "28.7 × HbA1c − 46.7 mg/dL. SI regression 1.59 × HbA1c − 2.59.",
      "id": "estimated-average-glucose",
      "limitations": "Adult ADAG estimate. Altered erythrocyte turnover may invalidate it.",
      "max_years_exclusive": 125,
      "method": "adag",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "adag-2008"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "hba1c_percent": {
            "description": "HbA1c on the NGSP percentage scale.",
            "maximum": 12,
            "minimum": 4,
            "title": "Hba1C Percent",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "hba1c_percent"
        ],
        "title": "A1C",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "EstimatedAverageGlucoseResult": {
            "additionalProperties": false,
            "properties": {
              "mg_dl": {
                "description": "Estimated average glucose in mg/dL.",
                "title": "Mg Dl",
                "type": "number"
              },
              "mmol_l": {
                "description": "Estimated average glucose in mmol/L.",
                "title": "Mmol L",
                "type": "number"
              }
            },
            "required": [
              "mg_dl",
              "mmol_l"
            ],
            "title": "EstimatedAverageGlucoseResult",
            "type": "object"
          },
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/EstimatedAverageGlucoseResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "EstimatedAverageGlucoseResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/estimated-average-glucose \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"hba1c_percent\": 6\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"hba1c_percent\": 6\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50, 'hba1c_percent': 6}\nprint(calculate(\"estimated-average-glucose\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "estimated-average-glucose",
            "evidence": {
              "datasets": {},
              "references": [
                "adag-2008"
              ],
              "type": "published_equation"
            },
            "method": "adag",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "mg_dl": 125.49999999999999,
              "mmol_l": 6.950000000000001
            },
            "warnings": [
              "Adult ADAG estimate. Altered erythrocyte turnover may invalidate it."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "FFM / height_m²",
      "id": "fat-free-mass-index",
      "limitations": "Unadjusted index. Requires an independent body fat estimate.",
      "max_years_exclusive": 125,
      "method": "ffmi",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "kouri-1995"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "body_fat_percent": {
            "description": "Body fat as a percentage of weight, on a 0 to 100 scale.",
            "exclusiveMaximum": 100,
            "minimum": 0,
            "title": "Body Fat Percent",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years",
          "body_fat_percent"
        ],
        "title": "BodyFat",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FatFreeMassIndexResult": {
            "additionalProperties": false,
            "properties": {
              "fat_free_mass_kg": {
                "description": "Fat-free mass in kilograms.",
                "title": "Fat Free Mass Kg",
                "type": "number"
              },
              "ffmi_kg_m2": {
                "description": "Unadjusted fat-free mass index in kg/m².",
                "title": "Ffmi Kg M2",
                "type": "number"
              }
            },
            "required": [
              "ffmi_kg_m2",
              "fat_free_mass_kg"
            ],
            "title": "FatFreeMassIndexResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FatFreeMassIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FatFreeMassIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/fat-free-mass-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"body_fat_percent\": 20\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"body_fat_percent\": 20\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'body_fat_percent': 20,\n 'height_cm': 180,\n 'weight_kg': 81}\nprint(calculate(\"fat-free-mass-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "fat-free-mass-index",
            "evidence": {
              "datasets": {},
              "references": [
                "kouri-1995"
              ],
              "type": "published_equation"
            },
            "method": "ffmi",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "fat_free_mass_kg": 64.8,
              "ffmi_kg_m2": 19.999999999999996
            },
            "warnings": [
              "Unadjusted index. Requires an independent body fat estimate."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Natural fiber in g divided by MJ of dietary energy.",
      "id": "fiber-density",
      "limitations": "NNR planning guidance from age two. The child range is not a safety ceiling.",
      "max_years_exclusive": 125,
      "method": "nnr-2023",
      "method_version": "1.0.0",
      "min_years": 2,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "nnr-fibre"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "natural_fiber_g": {
            "description": "Natural fiber in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Natural Fiber G",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal",
          "natural_fiber_g"
        ],
        "title": "Fiber",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FiberDensityResult": {
            "additionalProperties": false,
            "properties": {
              "g_per_mj": {
                "description": "Natural dietary fiber in grams per megajoule.",
                "title": "G Per Mj",
                "type": "number"
              },
              "reference_high_g_mj": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Upper end of the child planning range, g/MJ.",
                "title": "Reference High G Mj"
              },
              "reference_min_g_mj": {
                "description": "Lower end of the planning reference, g/MJ.",
                "title": "Reference Min G Mj",
                "type": "number"
              }
            },
            "required": [
              "g_per_mj",
              "reference_min_g_mj",
              "reference_high_g_mj"
            ],
            "title": "FiberDensityResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FiberDensityResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FiberDensityResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/fiber-density \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 30,\n  \"energy_kcal\": 2000,\n  \"natural_fiber_g\": 25.104\n}'",
            "json": "{\n  \"age_years\": 30,\n  \"energy_kcal\": 2000,\n  \"natural_fiber_g\": 25.104\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 30,\n 'energy_kcal': 2000,\n 'natural_fiber_g': 25.104}\nprint(calculate(\"fiber-density\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "fiber-density",
            "evidence": {
              "datasets": {},
              "references": [
                "nnr-fibre"
              ],
              "type": "guideline_comparison"
            },
            "method": "nnr-2023",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "g_per_mj": 3.0,
              "reference_high_g_mj": null,
              "reference_min_g_mj": 3.0
            },
            "warnings": [
              "NNR planning guidance from age two. The child range is not a safety ceiling."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "If relatives in both groups have diabetes, use first_degree. Use the reference form for eligibility.",
      "evidence_type": "published_score",
      "formula": "Sum eight questionnaire items, bands at 7, 12, 15, 21.",
      "id": "findrisc",
      "limitations": "Eight-item screening score for adults without diagnosed diabetes. The original 2003 study evaluated a different version. No individual probability is inferred.",
      "max_years_exclusive": 125,
      "method": "finnish-eight-item",
      "method_version": "1.1.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "findrisc-form",
        "findrisc-guidance",
        "findrisc-2003"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "bp_medication": {
            "description": "History of regular medication for high blood pressure.",
            "title": "Bp Medication",
            "type": "boolean"
          },
          "daily_activity_30_min": {
            "description": "At least 30 minutes of activity per day.",
            "title": "Daily Activity 30 Min",
            "type": "boolean"
          },
          "daily_fruit_or_vegetables": {
            "description": "Daily intake of vegetables, berries or fruit.",
            "title": "Daily Fruit Or Vegetables",
            "type": "boolean"
          },
          "family": {
            "description": "Select first_degree for a parent, sibling or child with diabetes. Otherwise select extended for a grandparent, aunt, uncle or first cousin.",
            "enum": [
              "none",
              "extended",
              "first_degree"
            ],
            "title": "Family",
            "type": "string"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "high_glucose_history": {
            "description": "Previous elevated blood glucose reading.",
            "title": "High Glucose History",
            "type": "boolean"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "waist_cm": {
            "description": "Waist circumference in centimetres, using the specified protocol.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Waist Cm",
            "type": "number"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years",
          "sex",
          "waist_cm",
          "daily_activity_30_min",
          "daily_fruit_or_vegetables",
          "bp_medication",
          "high_glucose_history",
          "family"
        ],
        "title": "Find",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FindriscResult": {
            "additionalProperties": false,
            "properties": {
              "band": {
                "description": "FINDRISC screening band.",
                "title": "Band",
                "type": "string"
              },
              "points": {
                "description": "Total screening score.",
                "title": "Points",
                "type": "integer"
              }
            },
            "required": [
              "points",
              "band"
            ],
            "title": "FindriscResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FindriscResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FindriscResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/findrisc \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"waist_cm\": 90,\n  \"daily_activity_30_min\": true,\n  \"daily_fruit_or_vegetables\": true,\n  \"bp_medication\": false,\n  \"high_glucose_history\": false,\n  \"family\": \"none\"\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"waist_cm\": 90,\n  \"daily_activity_30_min\": true,\n  \"daily_fruit_or_vegetables\": true,\n  \"bp_medication\": false,\n  \"high_glucose_history\": false,\n  \"family\": \"none\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'bp_medication': False,\n 'daily_activity_30_min': True,\n 'daily_fruit_or_vegetables': True,\n 'family': 'none',\n 'height_cm': 180,\n 'high_glucose_history': False,\n 'sex': 'male',\n 'waist_cm': 90,\n 'weight_kg': 81}\nprint(calculate(\"findrisc\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "findrisc",
            "evidence": {
              "datasets": {},
              "references": [
                "findrisc-form",
                "findrisc-guidance",
                "findrisc-2003"
              ],
              "type": "published_score"
            },
            "method": "finnish-eight-item",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "band": "low",
              "points": 3
            },
            "warnings": [
              "Eight-item screening score for adults without diagnosed diabetes. The original 2003 study evaluated a different version. No individual probability is inferred."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Sum the EU Annex XIV energy contributions separately in kcal and kJ.",
      "id": "food-label-energy",
      "limitations": "Enter mutually exclusive components. Exclude all polyols from carbohydrate, erythritol from polyols, and salatrims from fat. Omitted components mean zero.",
      "max_years_exclusive": 125,
      "method": "eu-annex-xiv",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "eu-1169"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "alcohol_g": {
            "default": 0,
            "description": "Alcohol in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Alcohol G",
            "type": "number"
          },
          "available_carbohydrate_g": {
            "description": "Available carbohydrate mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Available Carbohydrate G",
            "type": "number"
          },
          "erythritol_g": {
            "default": 0,
            "description": "Erythritol in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Erythritol G",
            "type": "number"
          },
          "fat_g": {
            "description": "Fat mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fat G",
            "type": "number"
          },
          "fiber_g": {
            "default": 0,
            "description": "Fiber in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fiber G",
            "type": "number"
          },
          "organic_acids_g": {
            "default": 0,
            "description": "Organic acids in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Organic Acids G",
            "type": "number"
          },
          "polyols_g": {
            "default": 0,
            "description": "Polyols in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Polyols G",
            "type": "number"
          },
          "protein_g": {
            "description": "Protein mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Protein G",
            "type": "number"
          },
          "salatrims_g": {
            "default": 0,
            "description": "Salatrims in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Salatrims G",
            "type": "number"
          }
        },
        "required": [
          "available_carbohydrate_g",
          "fat_g",
          "protein_g"
        ],
        "title": "Label",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FoodLabelEnergyResult": {
            "additionalProperties": false,
            "properties": {
              "kcal": {
                "description": "Energy in kilocalories.",
                "title": "Kcal",
                "type": "number"
              },
              "kj": {
                "description": "Energy in kilojoules.",
                "title": "Kj",
                "type": "number"
              }
            },
            "required": [
              "kcal",
              "kj"
            ],
            "title": "FoodLabelEnergyResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FoodLabelEnergyResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FoodLabelEnergyResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/food-label-energy \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"available_carbohydrate_g\": 10,\n  \"fat_g\": 6,\n  \"protein_g\": 8,\n  \"fiber_g\": 4,\n  \"polyols_g\": 5\n}'",
            "json": "{\n  \"available_carbohydrate_g\": 10,\n  \"fat_g\": 6,\n  \"protein_g\": 8,\n  \"fiber_g\": 4,\n  \"polyols_g\": 5\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'available_carbohydrate_g': 10,\n 'fat_g': 6,\n 'fiber_g': 4,\n 'polyols_g': 5,\n 'protein_g': 8}\nprint(calculate(\"food-label-energy\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "food-label-energy",
            "evidence": {
              "datasets": {},
              "references": [
                "eu-1169"
              ],
              "type": "arithmetic"
            },
            "method": "eu-annex-xiv",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "kcal": 146.0,
              "kj": 610.0
            },
            "warnings": [
              "Enter mutually exclusive components. Exclude all polyols from carbohydrate, erythritol from polyols, and salatrims from fat. Omitted components mean zero."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Amount = value per 100 g × edible grams / 100. Consumed values pass through.",
      "id": "food-portion",
      "limitations": "Supply edible weight in the same preparation state as the nutrient data.",
      "max_years_exclusive": 125,
      "method": "edible-weight",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "basis": {
            "description": "Per 100 edible grams or absolute consumed amounts.",
            "enum": [
              "per_100g",
              "consumed"
            ],
            "title": "Basis",
            "type": "string"
          },
          "estimated": {
            "default": false,
            "description": "True if any supplied weight or nutrient in this portion is estimated.",
            "title": "Estimated",
            "type": "boolean"
          },
          "nutrients": {
            "$ref": "#/$defs/Amounts",
            "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
          },
          "weight_g": {
            "description": "Edible weight in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Weight G",
            "type": "number"
          }
        },
        "required": [
          "weight_g",
          "basis",
          "nutrients"
        ],
        "title": "Portion",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FoodPortionResult": {
            "additionalProperties": false,
            "properties": {
              "amounts": {
                "$ref": "#/$defs/Values",
                "description": "Complete amounts by nutrient, with null for incomplete totals."
              }
            },
            "required": [
              "amounts"
            ],
            "title": "FoodPortionResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FoodPortionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FoodPortionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/food-portion \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"weight_g\": 150,\n  \"basis\": \"per_100g\",\n  \"nutrients\": {\n    \"energy_kcal\": 296\n  }\n}'",
            "json": "{\n  \"weight_g\": 150,\n  \"basis\": \"per_100g\",\n  \"nutrients\": {\n    \"energy_kcal\": 296\n  }\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'basis': 'per_100g',\n 'nutrients': {'energy_kcal': 296},\n 'weight_g': 150}\nprint(calculate(\"food-portion\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "food-portion",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion"
              ],
              "type": "arithmetic"
            },
            "method": "edible-weight",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amounts": {
                "energy_kcal": 444.0
              }
            },
            "warnings": [
              "Supply edible weight in the same preparation state as the nutrient data."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Change = alternative amount − original amount at matched energy, weight or supplied portions.",
      "id": "food-substitution",
      "limitations": "No recommendation is inferred. Energy matching requires both energy amounts to be positive.",
      "max_years_exclusive": 125,
      "method": "portion-delta",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          },
          "Item": {
            "additionalProperties": false,
            "properties": {
              "basis": {
                "description": "Per 100 edible grams or absolute consumed amounts.",
                "enum": [
                  "per_100g",
                  "consumed"
                ],
                "title": "Basis",
                "type": "string"
              },
              "estimated": {
                "default": false,
                "description": "True if any supplied weight or nutrient in this portion is estimated.",
                "title": "Estimated",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "nutrients": {
                "$ref": "#/$defs/Amounts",
                "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "weight_g",
              "basis",
              "nutrients",
              "id"
            ],
            "title": "Item",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "alternative": {
            "$ref": "#/$defs/Item",
            "description": "Replacement edible portion."
          },
          "comparison": {
            "description": "Quantities to hold equal when comparing two foods.",
            "enum": [
              "equal_energy",
              "equal_weight",
              "as_supplied"
            ],
            "title": "Comparison",
            "type": "string"
          },
          "original": {
            "$ref": "#/$defs/Item",
            "description": "Baseline edible portion."
          }
        },
        "required": [
          "original",
          "alternative",
          "comparison"
        ],
        "title": "Swap",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FoodSubstitutionResult": {
            "additionalProperties": false,
            "properties": {
              "alternative_g": {
                "description": "Grams of the replacement portion after matching.",
                "title": "Alternative G",
                "type": "number"
              },
              "changes": {
                "$ref": "#/$defs/Values",
                "description": "Replacement minus original amounts in the units of the nutrient keys."
              }
            },
            "required": [
              "alternative_g",
              "changes"
            ],
            "title": "FoodSubstitutionResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FoodSubstitutionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FoodSubstitutionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/food-substitution \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"original\": {\n    \"id\": \"a\",\n    \"weight_g\": 150,\n    \"basis\": \"per_100g\",\n    \"nutrients\": {\n      \"energy_kcal\": 296,\n      \"protein_g\": 2.7\n    }\n  },\n  \"alternative\": {\n    \"id\": \"b\",\n    \"weight_g\": 150,\n    \"basis\": \"per_100g\",\n    \"nutrients\": {\n      \"energy_kcal\": 222,\n      \"protein_g\": 12\n    }\n  },\n  \"comparison\": \"equal_energy\"\n}'",
            "json": "{\n  \"original\": {\n    \"id\": \"a\",\n    \"weight_g\": 150,\n    \"basis\": \"per_100g\",\n    \"nutrients\": {\n      \"energy_kcal\": 296,\n      \"protein_g\": 2.7\n    }\n  },\n  \"alternative\": {\n    \"id\": \"b\",\n    \"weight_g\": 150,\n    \"basis\": \"per_100g\",\n    \"nutrients\": {\n      \"energy_kcal\": 222,\n      \"protein_g\": 12\n    }\n  },\n  \"comparison\": \"equal_energy\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'alternative': {'basis': 'per_100g',\n                 'id': 'b',\n                 'nutrients': {'energy_kcal': 222,\n                               'protein_g': 12},\n                 'weight_g': 150},\n 'comparison': 'equal_energy',\n 'original': {'basis': 'per_100g',\n              'id': 'a',\n              'nutrients': {'energy_kcal': 296,\n                            'protein_g': 2.7},\n              'weight_g': 150}}\nprint(calculate(\"food-substitution\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "food-substitution",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion"
              ],
              "type": "arithmetic"
            },
            "method": "portion-delta",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "alternative_g": 200.0,
              "changes": {
                "energy_kcal": 0.0,
                "protein_g": 19.95
              }
            },
            "warnings": [
              "No recommendation is inferred. Energy matching requires both energy amounts to be positive."
            ]
          }
        }
      ]
    },
    {
      "category": "longevity",
      "conditions": "",
      "evidence_type": "published_score",
      "formula": "Mean of observed deficit scores in [0,1].",
      "id": "frailty-index",
      "limitations": "Use a validated multidomain deficit set with at least 30 observed items. No universal categories.",
      "max_years_exclusive": 125,
      "method": "deficit-accumulation",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "searle-2008"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "deficits": {
            "description": "Observed scores from a validated multidomain set, each between zero and one.",
            "items": {
              "maximum": 1,
              "minimum": 0,
              "type": "number"
            },
            "maxItems": 200,
            "minItems": 30,
            "title": "Deficits",
            "type": "array"
          }
        },
        "required": [
          "age_years",
          "deficits"
        ],
        "title": "Frailty",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FrailtyIndexResult": {
            "additionalProperties": false,
            "properties": {
              "index": {
                "description": "Mean deficit score on a 0 to 1 scale.",
                "title": "Index",
                "type": "number"
              }
            },
            "required": [
              "index"
            ],
            "title": "FrailtyIndexResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FrailtyIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FrailtyIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/frailty-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 76,\n  \"deficits\": [\n    1,\n    1,\n    1,\n    1,\n    1,\n    1,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0\n  ]\n}'",
            "json": "{\n  \"age_years\": 76,\n  \"deficits\": [\n    1,\n    1,\n    1,\n    1,\n    1,\n    1,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0,\n    0\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 76,\n 'deficits': [1,\n              1,\n              1,\n              1,\n              1,\n              1,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0,\n              0]}\nprint(calculate(\"frailty-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "frailty-index",
            "evidence": {
              "datasets": {},
              "references": [
                "searle-2008"
              ],
              "type": "published_score"
            },
            "method": "deficit-accumulation",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "index": 0.2
            },
            "warnings": [
              "Use a validated multidomain deficit set with at least 30 observed items. No universal categories."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "Requires prior_cvd=false. HDL cannot exceed total cholesterol.",
      "evidence_type": "published_equation",
      "formula": "10-year risk = 1 − S₀ ^ exp(βX − mean), lipid-based sex-specific coefficients.",
      "id": "framingham-cvd",
      "limitations": "Primary prevention in the original age band. General CVD outcome, calibration varies by population.",
      "max_years_exclusive": 75,
      "method": "general-cvd-2008",
      "method_version": "1.0.0",
      "min_years": 30,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "framingham-2008"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "maximum": 74,
            "minimum": 30,
            "title": "Age Years",
            "type": "integer"
          },
          "bp_treatment": {
            "description": "Whether blood pressure is treated.",
            "title": "Bp Treatment",
            "type": "boolean"
          },
          "diabetes": {
            "description": "Whether diabetes is present.",
            "title": "Diabetes",
            "type": "boolean"
          },
          "hdl_mg_dl": {
            "description": "HDL cholesterol concentration in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Hdl Mg Dl",
            "type": "number"
          },
          "prior_cvd": {
            "description": "Prior cardiovascular disease excludes use of this first-event equation.",
            "title": "Prior Cvd",
            "type": "boolean"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "smoker": {
            "description": "Current cigarette smoking status.",
            "title": "Smoker",
            "type": "boolean"
          },
          "systolic_mmhg": {
            "description": "Systolic pressure in mmHg, above the diastolic value.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Systolic Mmhg",
            "type": "number"
          },
          "total_cholesterol_mg_dl": {
            "description": "Total cholesterol in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Total Cholesterol Mg Dl",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "sex",
          "systolic_mmhg",
          "total_cholesterol_mg_dl",
          "hdl_mg_dl",
          "bp_treatment",
          "smoker",
          "diabetes",
          "prior_cvd"
        ],
        "title": "CVD",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FraminghamCvdResult": {
            "additionalProperties": false,
            "properties": {
              "ten_year_percent": {
                "description": "Estimated probability of a first general cardiovascular event over ten years, in percent.",
                "title": "Ten Year Percent",
                "type": "number"
              }
            },
            "required": [
              "ten_year_percent"
            ],
            "title": "FraminghamCvdResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FraminghamCvdResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FraminghamCvdResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/framingham-cvd \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"systolic_mmhg\": 120,\n  \"total_cholesterol_mg_dl\": 200,\n  \"hdl_mg_dl\": 50,\n  \"bp_treatment\": false,\n  \"smoker\": false,\n  \"diabetes\": false,\n  \"prior_cvd\": false\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"systolic_mmhg\": 120,\n  \"total_cholesterol_mg_dl\": 200,\n  \"hdl_mg_dl\": 50,\n  \"bp_treatment\": false,\n  \"smoker\": false,\n  \"diabetes\": false,\n  \"prior_cvd\": false\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'bp_treatment': False,\n 'diabetes': False,\n 'hdl_mg_dl': 50,\n 'prior_cvd': False,\n 'sex': 'male',\n 'smoker': False,\n 'systolic_mmhg': 120,\n 'total_cholesterol_mg_dl': 200}\nprint(calculate(\"framingham-cvd\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "framingham-cvd",
            "evidence": {
              "datasets": {},
              "references": [
                "framingham-2008"
              ],
              "type": "published_equation"
            },
            "method": "general-cvd-2008",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "ten_year_percent": 7.236996133462398
            },
            "warnings": [
              "Primary prevention in the original age band. General CVD outcome, calibration varies by population."
            ]
          }
        }
      ]
    },
    {
      "category": "nutrition",
      "conditions": "",
      "evidence_type": "guideline_comparison",
      "formula": "Daily energy × 0.10 or 0.05 divided by 4 kcal/g.",
      "id": "free-sugars",
      "limitations": "Thresholds for free sugars. The lower threshold is conditional.",
      "max_years_exclusive": 125,
      "method": "who-free-sugars",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "who-sugars-2015",
        "atwater"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal"
        ],
        "title": "Sugar",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FreeSugarsResult": {
            "additionalProperties": false,
            "properties": {
              "five_percent_g": {
                "description": "Free sugar equivalent of 5% of energy, in grams.",
                "title": "Five Percent G",
                "type": "number"
              },
              "ten_percent_g": {
                "description": "Free sugar equivalent of 10% of energy, in grams.",
                "title": "Ten Percent G",
                "type": "number"
              }
            },
            "required": [
              "ten_percent_g",
              "five_percent_g"
            ],
            "title": "FreeSugarsResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FreeSugarsResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FreeSugarsResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/free-sugars \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"energy_kcal\": 2000\n}'",
            "json": "{\n  \"energy_kcal\": 2000\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'energy_kcal': 2000}\nprint(calculate(\"free-sugars\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "free-sugars",
            "evidence": {
              "datasets": {},
              "references": [
                "who-sugars-2015",
                "atwater"
              ],
              "type": "guideline_comparison"
            },
            "method": "who-free-sugars",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "five_percent_g": 25.0,
              "ten_percent_g": 50.0
            },
            "warnings": [
              "Thresholds for free sugars. The lower threshold is conditional."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "VLDL-C = TG/5. LDL-C = TC − HDL-C − VLDL-C.",
      "id": "friedewald",
      "limitations": "Fasting sample, TG below 400 mg/dL. Unreliable at low LDL and high TG. Exclude dysbetalipoproteinemia.",
      "max_years_exclusive": 125,
      "method": "friedewald-1972",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "friedewald-1972"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "fasting_triglycerides_mg_dl": {
            "description": "Triglycerides in a fasting sample in mg/dL.",
            "exclusiveMaximum": 400,
            "exclusiveMinimum": 0,
            "title": "Fasting Triglycerides Mg Dl",
            "type": "number"
          },
          "hdl_mg_dl": {
            "description": "HDL cholesterol concentration in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Hdl Mg Dl",
            "type": "number"
          },
          "total_cholesterol_mg_dl": {
            "description": "Total cholesterol in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Total Cholesterol Mg Dl",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "hdl_mg_dl",
          "total_cholesterol_mg_dl",
          "fasting_triglycerides_mg_dl"
        ],
        "title": "Lipids",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FriedewaldResult": {
            "additionalProperties": false,
            "properties": {
              "ldl_mg_dl": {
                "description": "LDL cholesterol in mg/dL. A lipid panel returns null without an equation.",
                "title": "Ldl Mg Dl",
                "type": "number"
              },
              "non_hdl_mg_dl": {
                "description": "Total minus HDL cholesterol in mg/dL, if both were supplied.",
                "title": "Non Hdl Mg Dl",
                "type": "number"
              },
              "vldl_mg_dl": {
                "description": "Estimated VLDL cholesterol in mg/dL, when calculated.",
                "title": "Vldl Mg Dl",
                "type": "number"
              }
            },
            "required": [
              "ldl_mg_dl",
              "vldl_mg_dl",
              "non_hdl_mg_dl"
            ],
            "title": "FriedewaldResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FriedewaldResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FriedewaldResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/friedewald \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 45,\n  \"hdl_mg_dl\": 50,\n  \"total_cholesterol_mg_dl\": 200,\n  \"fasting_triglycerides_mg_dl\": 150\n}'",
            "json": "{\n  \"age_years\": 45,\n  \"hdl_mg_dl\": 50,\n  \"total_cholesterol_mg_dl\": 200,\n  \"fasting_triglycerides_mg_dl\": 150\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 45,\n 'fasting_triglycerides_mg_dl': 150,\n 'hdl_mg_dl': 50,\n 'total_cholesterol_mg_dl': 200}\nprint(calculate(\"friedewald\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "friedewald",
            "evidence": {
              "datasets": {},
              "references": [
                "friedewald-1972"
              ],
              "type": "published_equation"
            },
            "method": "friedewald-1972",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "ldl_mg_dl": 120.0,
              "non_hdl_mg_dl": 150.0,
              "vldl_mg_dl": 30.0
            },
            "warnings": [
              "Fasting sample, TG below 400 mg/dL. Unreliable at low LDL and high TG. Exclude dysbetalipoproteinemia."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Compare daily fruit and vegetable grams to the WHO age-specific minimum.",
      "id": "fruit-vegetable-intake",
      "limitations": "Exclude starchy roots and juice. Record edible amounts.",
      "max_years_exclusive": 125,
      "method": "who-2023",
      "method_version": "1.0.0",
      "min_years": 2,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "who-carb"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "produce_g": {
            "description": "Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Produce G",
            "type": "number"
          }
        },
        "required": [
          "produce_g"
        ],
        "title": "Produce",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "FruitVegetableIntakeResult": {
            "additionalProperties": false,
            "properties": {
              "gap_g": {
                "description": "Additional grams to reach the comparison minimum, floored at zero.",
                "title": "Gap G",
                "type": "number"
              },
              "minimum_g": {
                "description": "Age-specific daily reference in grams.",
                "title": "Minimum G",
                "type": "number"
              }
            },
            "required": [
              "minimum_g",
              "gap_g"
            ],
            "title": "FruitVegetableIntakeResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/FruitVegetableIntakeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "FruitVegetableIntakeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/fruit-vegetable-intake \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 8,\n  \"produce_g\": 290\n}'",
            "json": "{\n  \"age_years\": 8,\n  \"produce_g\": 290\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 8, 'produce_g': 290}\nprint(calculate(\"fruit-vegetable-intake\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "fruit-vegetable-intake",
            "evidence": {
              "datasets": {},
              "references": [
                "who-carb"
              ],
              "type": "guideline_comparison"
            },
            "method": "who-2023",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "gap_g": 60.0,
              "minimum_g": 350.0
            },
            "warnings": [
              "Exclude starchy roots and juice. Record edible amounts."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Weight each reading by elapsed time to the next reading or exclusive end, capped by max_gap_minutes. Report population SD, CV and percentages of observed time.",
      "id": "glucose-monitoring",
      "limitations": "Descriptive nonpregnancy bands in mg/dL. The window starts at the first reading. Unobserved time is excluded. No individual treatment targets.",
      "max_years_exclusive": 125,
      "method": "duration-weighted",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "cgm-consensus"
      ],
      "requestSchema": {
        "$defs": {
          "Reading": {
            "additionalProperties": false,
            "properties": {
              "at": {
                "description": "At as an ISO timestamp with explicit UTC offset or Z.",
                "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
                "title": "At",
                "type": "string"
              },
              "mg_dl": {
                "description": "Sensor glucose in mg/dL.",
                "exclusiveMinimum": 0,
                "maximum": 2000,
                "title": "Mg Dl",
                "type": "number"
              }
            },
            "required": [
              "at",
              "mg_dl"
            ],
            "title": "Reading",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "end": {
            "description": "End as an ISO timestamp with explicit UTC offset or Z.",
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
            "title": "End",
            "type": "string"
          },
          "max_gap_minutes": {
            "default": 5,
            "description": "Maximum forward duration assigned to a reading in minutes.",
            "maximum": 30,
            "minimum": 1,
            "title": "Max Gap Minutes",
            "type": "integer"
          },
          "readings": {
            "description": "Strictly chronological glucose measurements.",
            "items": {
              "$ref": "#/$defs/Reading"
            },
            "maxItems": 20000,
            "minItems": 2,
            "title": "Readings",
            "type": "array"
          }
        },
        "required": [
          "readings",
          "end"
        ],
        "title": "Series",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "GlucoseMonitoringResult": {
            "additionalProperties": false,
            "properties": {
              "coverage_fraction": {
                "description": "Fraction of the defined observation window with usable data.",
                "title": "Coverage Fraction",
                "type": "number"
              },
              "cv_percent": {
                "description": "Population standard deviation divided by the mean times 100.",
                "title": "Cv Percent",
                "type": "number"
              },
              "mean_mg_dl": {
                "description": "Time-weighted mean glucose in mg/dL.",
                "title": "Mean Mg Dl",
                "type": "number"
              },
              "observed_minutes": {
                "description": "Elapsed minutes with assigned observations.",
                "title": "Observed Minutes",
                "type": "number"
              },
              "sd_mg_dl": {
                "description": "Time-weighted population standard deviation in mg/dL.",
                "title": "Sd Mg Dl",
                "type": "number"
              },
              "time_percent": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Mutually exclusive glucose ranges as percentages of observed time.",
                "title": "Time Percent",
                "type": "object"
              },
              "window_minutes": {
                "description": "Total elapsed minutes, including gaps.",
                "title": "Window Minutes",
                "type": "number"
              }
            },
            "required": [
              "mean_mg_dl",
              "sd_mg_dl",
              "cv_percent",
              "time_percent",
              "observed_minutes",
              "coverage_fraction",
              "window_minutes"
            ],
            "title": "GlucoseMonitoringResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/GlucoseMonitoringResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "GlucoseMonitoringResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/glucose-monitoring \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"readings\": [\n    {\n      \"at\": \"2026-03-20T00:00:00Z\",\n      \"mg_dl\": 80\n    },\n    {\n      \"at\": \"2026-03-20T00:05:00Z\",\n      \"mg_dl\": 120\n    }\n  ],\n  \"end\": \"2026-03-20T00:10:00Z\"\n}'",
            "json": "{\n  \"readings\": [\n    {\n      \"at\": \"2026-03-20T00:00:00Z\",\n      \"mg_dl\": 80\n    },\n    {\n      \"at\": \"2026-03-20T00:05:00Z\",\n      \"mg_dl\": 120\n    }\n  ],\n  \"end\": \"2026-03-20T00:10:00Z\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'end': '2026-03-20T00:10:00Z',\n 'readings': [{'at': '2026-03-20T00:00:00Z', 'mg_dl': 80},\n              {'at': '2026-03-20T00:05:00Z', 'mg_dl': 120}]}\nprint(calculate(\"glucose-monitoring\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "glucose-monitoring",
            "evidence": {
              "datasets": {},
              "references": [
                "cgm-consensus"
              ],
              "type": "descriptive_statistic"
            },
            "method": "duration-weighted",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "coverage_fraction": 1.0,
              "cv_percent": 20.0,
              "mean_mg_dl": 100.0,
              "observed_minutes": 10.0,
              "sd_mg_dl": 20.0,
              "time_percent": {
                "54_to_below_70": 0.0,
                "above_180_to_250": 0.0,
                "above_250": 0.0,
                "below_54": 0.0,
                "in_range": 100.0
              },
              "window_minutes": 10.0
            },
            "warnings": [
              "Descriptive nonpregnancy bands in mg/dL. The window starts at the first reading. Unobserved time is excluded. No individual treatment targets."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "GL = GI × available carbohydrate grams in the portion / 100.",
      "id": "glycemic-load",
      "limitations": "Supply a measured GI on the glucose = 100 scale for the same preparation. No personalized glucose prediction.",
      "max_years_exclusive": 125,
      "method": "glucose-scale",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "glycemic-load"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "available_carbohydrate_g": {
            "description": "Available carbohydrate mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Available Carbohydrate G",
            "type": "number"
          },
          "gi": {
            "description": "Measured glycemic index with glucose set to 100.",
            "maximum": 250,
            "minimum": 0,
            "title": "Gi",
            "type": "number"
          }
        },
        "required": [
          "gi",
          "available_carbohydrate_g"
        ],
        "title": "Glycemic",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "GlycemicLoadResult": {
            "additionalProperties": false,
            "properties": {
              "glycemic_load": {
                "description": "Glycemic load for the supplied portion.",
                "title": "Glycemic Load",
                "type": "number"
              }
            },
            "required": [
              "glycemic_load"
            ],
            "title": "GlycemicLoadResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/GlycemicLoadResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "GlycemicLoadResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/glycemic-load \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"gi\": 50,\n  \"available_carbohydrate_g\": 25\n}'",
            "json": "{\n  \"gi\": 50,\n  \"available_carbohydrate_g\": 25\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'available_carbohydrate_g': 25, 'gi': 50}\nprint(calculate(\"glycemic-load\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "glycemic-load",
            "evidence": {
              "datasets": {},
              "references": [
                "glycemic-load"
              ],
              "type": "arithmetic"
            },
            "method": "glucose-scale",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "glycemic_load": 12.5
            },
            "warnings": [
              "Supply a measured GI on the glucose = 100 scale for the same preparation. No personalized glucose prediction."
            ]
          }
        }
      ]
    },
    {
      "category": "growth",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "reference_lookup",
      "formula": "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.",
      "id": "head-circumference-for-age",
      "limitations": "Birth through day 1826.",
      "max_years_exclusive": 5.000684462696783,
      "method": "who-lms",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "pediatric",
      "populations": [
        "infant",
        "child",
        "pediatric"
      ],
      "references": [
        "who-2006"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "head_cm": {
            "description": "Head circumference in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Head Cm",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          }
        },
        "required": [
          "sex",
          "head_cm"
        ],
        "title": "Head",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "HeadCircumferenceForAgeResult": {
            "additionalProperties": false,
            "properties": {
              "percentile": {
                "description": "Percentile in the reference distribution on a 0 to 100 scale.",
                "title": "Percentile",
                "type": "number"
              },
              "reference": {
                "description": "Growth standard or reference series used.",
                "title": "Reference",
                "type": "string"
              },
              "z_score": {
                "description": "Standard deviation score relative to the selected growth reference.",
                "title": "Z Score",
                "type": "number"
              }
            },
            "required": [
              "reference",
              "z_score",
              "percentile"
            ],
            "title": "HeadCircumferenceForAgeResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/HeadCircumferenceForAgeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "HeadCircumferenceForAgeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/head-circumference-for-age \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"head_cm\": 34.4618\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"head_cm\": 34.4618\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_days': 0, 'head_cm': 34.4618, 'sex': 'male'}\nprint(calculate(\"head-circumference-for-age\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "head-circumference-for-age",
            "evidence": {
              "datasets": {
                "hc.json": "fff413a734dcd85eea76eafd796f48dececcbd9f35c5c90ea3d18befa67a356e"
              },
              "references": [
                "who-2006"
              ],
              "type": "reference_lookup"
            },
            "method": "who-lms",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "percentile": 50.0,
              "reference": "who-2006",
              "z_score": 0.0
            },
            "warnings": [
              "Birth through day 1826."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "published_score",
      "formula": "Sum 13 clipped, proportional component scores. Use food-pattern equivalents per intake period and energy over the same period.",
      "id": "healthy-eating-index",
      "limitations": "Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements.",
      "max_years_exclusive": 125,
      "method": "hei-2020",
      "method_version": "1.0.0",
      "min_years": 2,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "hei-2020",
        "hei-macro"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "added_sugar_g": {
            "description": "Added sugar in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Added Sugar G",
            "type": "number"
          },
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "dairy_cups": {
            "description": "Dairy in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Dairy Cups",
            "type": "number"
          },
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          },
          "fruit_cups": {
            "description": "Fruit in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fruit Cups",
            "type": "number"
          },
          "greens_beans_cups": {
            "description": "Greens beans in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Greens Beans Cups",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "protein_foods_oz": {
            "description": "Protein foods in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Protein Foods Oz",
            "type": "number"
          },
          "refined_grains_oz": {
            "description": "Refined grains in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Refined Grains Oz",
            "type": "number"
          },
          "saturated_fat_g": {
            "description": "Saturated fat in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Saturated Fat G",
            "type": "number"
          },
          "seafood_plants_oz": {
            "description": "Seafood plants in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Seafood Plants Oz",
            "type": "number"
          },
          "sodium_mg": {
            "description": "Mass of sodium in milligrams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Sodium Mg",
            "type": "number"
          },
          "unsaturated_fat_g": {
            "description": "Combined monounsaturated and polyunsaturated fatty acids in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Unsaturated Fat G",
            "type": "number"
          },
          "vegetable_cups": {
            "description": "Vegetable in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Vegetable Cups",
            "type": "number"
          },
          "whole_fruit_cups": {
            "description": "Whole fruit in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Whole Fruit Cups",
            "type": "number"
          },
          "whole_grains_oz": {
            "description": "Whole grains in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Whole Grains Oz",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal",
          "fruit_cups",
          "whole_fruit_cups",
          "vegetable_cups",
          "greens_beans_cups",
          "whole_grains_oz",
          "dairy_cups",
          "protein_foods_oz",
          "seafood_plants_oz",
          "unsaturated_fat_g",
          "saturated_fat_g",
          "refined_grains_oz",
          "sodium_mg",
          "added_sugar_g"
        ],
        "title": "Pattern",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "HealthyEatingIndexResult": {
            "additionalProperties": false,
            "properties": {
              "components": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Individual index component points.",
                "title": "Components",
                "type": "object"
              },
              "score": {
                "description": "Unrounded score in the specified method.",
                "title": "Score",
                "type": "number"
              }
            },
            "required": [
              "components",
              "score"
            ],
            "title": "HealthyEatingIndexResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/HealthyEatingIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "HealthyEatingIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/healthy-eating-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_months\": 360,\n  \"energy_kcal\": 1000,\n  \"fruit_cups\": 0.8,\n  \"whole_fruit_cups\": 0.4,\n  \"vegetable_cups\": 1.1,\n  \"greens_beans_cups\": 0.2,\n  \"whole_grains_oz\": 1.5,\n  \"dairy_cups\": 1.3,\n  \"protein_foods_oz\": 2.5,\n  \"seafood_plants_oz\": 0.8,\n  \"unsaturated_fat_g\": 20,\n  \"saturated_fat_g\": 8,\n  \"refined_grains_oz\": 1.8,\n  \"sodium_mg\": 1100,\n  \"added_sugar_g\": 15\n}'",
            "json": "{\n  \"age_months\": 360,\n  \"energy_kcal\": 1000,\n  \"fruit_cups\": 0.8,\n  \"whole_fruit_cups\": 0.4,\n  \"vegetable_cups\": 1.1,\n  \"greens_beans_cups\": 0.2,\n  \"whole_grains_oz\": 1.5,\n  \"dairy_cups\": 1.3,\n  \"protein_foods_oz\": 2.5,\n  \"seafood_plants_oz\": 0.8,\n  \"unsaturated_fat_g\": 20,\n  \"saturated_fat_g\": 8,\n  \"refined_grains_oz\": 1.8,\n  \"sodium_mg\": 1100,\n  \"added_sugar_g\": 15\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'added_sugar_g': 15,\n 'age_months': 360,\n 'dairy_cups': 1.3,\n 'energy_kcal': 1000,\n 'fruit_cups': 0.8,\n 'greens_beans_cups': 0.2,\n 'protein_foods_oz': 2.5,\n 'refined_grains_oz': 1.8,\n 'saturated_fat_g': 8,\n 'seafood_plants_oz': 0.8,\n 'sodium_mg': 1100,\n 'unsaturated_fat_g': 20,\n 'vegetable_cups': 1.1,\n 'whole_fruit_cups': 0.4,\n 'whole_grains_oz': 1.5}\nprint(calculate(\"healthy-eating-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "healthy-eating-index",
            "evidence": {
              "datasets": {},
              "references": [
                "hei-2020",
                "hei-macro"
              ],
              "type": "published_score"
            },
            "method": "hei-2020",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "components": {
                "added_sugar": 10.0,
                "dairy": 10.0,
                "fatty_acids": 10.0,
                "fruit": 5.0,
                "greens_beans": 5.0,
                "protein_foods": 5.0,
                "refined_grains": 10.0,
                "saturated_fat": 10.0,
                "seafood_plants": 5.0,
                "sodium": 10.0,
                "vegetables": 5.0,
                "whole_fruit": 5.0,
                "whole_grains": 10.0
              },
              "score": 100.0
            },
            "warnings": [
              "Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "published_score",
      "formula": "Sum 13 clipped, proportional component scores. Use food-pattern equivalents per intake period and energy over the same period.",
      "id": "healthy-eating-index-toddler",
      "limitations": "Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements.",
      "max_years_exclusive": 2,
      "method": "hei-toddlers-2020",
      "method_version": "1.0.0",
      "min_years": 1,
      "population": "pediatric",
      "populations": [
        "child",
        "pediatric"
      ],
      "references": [
        "hei-2020"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "added_sugar_g": {
            "description": "Added sugar in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Added Sugar G",
            "type": "number"
          },
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "dairy_cups": {
            "description": "Dairy in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Dairy Cups",
            "type": "number"
          },
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          },
          "fruit_cups": {
            "description": "Fruit in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fruit Cups",
            "type": "number"
          },
          "greens_beans_cups": {
            "description": "Greens beans in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Greens Beans Cups",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "protein_foods_oz": {
            "description": "Protein foods in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Protein Foods Oz",
            "type": "number"
          },
          "refined_grains_oz": {
            "description": "Refined grains in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Refined Grains Oz",
            "type": "number"
          },
          "saturated_fat_g": {
            "description": "Saturated fat in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Saturated Fat G",
            "type": "number"
          },
          "seafood_plants_oz": {
            "description": "Seafood plants in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Seafood Plants Oz",
            "type": "number"
          },
          "sodium_mg": {
            "description": "Mass of sodium in milligrams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Sodium Mg",
            "type": "number"
          },
          "unsaturated_fat_g": {
            "description": "Combined monounsaturated and polyunsaturated fatty acids in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Unsaturated Fat G",
            "type": "number"
          },
          "vegetable_cups": {
            "description": "Vegetable in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Vegetable Cups",
            "type": "number"
          },
          "whole_fruit_cups": {
            "description": "Whole fruit in cup equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Whole Fruit Cups",
            "type": "number"
          },
          "whole_grains_oz": {
            "description": "Whole grains in ounce equivalents.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Whole Grains Oz",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal",
          "fruit_cups",
          "whole_fruit_cups",
          "vegetable_cups",
          "greens_beans_cups",
          "whole_grains_oz",
          "dairy_cups",
          "protein_foods_oz",
          "seafood_plants_oz",
          "unsaturated_fat_g",
          "saturated_fat_g",
          "refined_grains_oz",
          "sodium_mg",
          "added_sugar_g"
        ],
        "title": "Pattern",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "HealthyEatingIndexToddlerResult": {
            "additionalProperties": false,
            "properties": {
              "components": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Individual index component points.",
                "title": "Components",
                "type": "object"
              },
              "score": {
                "description": "Unrounded score in the specified method.",
                "title": "Score",
                "type": "number"
              }
            },
            "required": [
              "components",
              "score"
            ],
            "title": "HealthyEatingIndexToddlerResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/HealthyEatingIndexToddlerResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "HealthyEatingIndexToddlerResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/healthy-eating-index-toddler \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_months\": 18,\n  \"energy_kcal\": 1000,\n  \"fruit_cups\": 0.7,\n  \"whole_fruit_cups\": 0.3,\n  \"vegetable_cups\": 0.9,\n  \"greens_beans_cups\": 0.1,\n  \"whole_grains_oz\": 1.5,\n  \"dairy_cups\": 2,\n  \"protein_foods_oz\": 2,\n  \"seafood_plants_oz\": 0.5,\n  \"unsaturated_fat_g\": 12,\n  \"saturated_fat_g\": 8,\n  \"refined_grains_oz\": 1.5,\n  \"sodium_mg\": 1100,\n  \"added_sugar_g\": 0\n}'",
            "json": "{\n  \"age_months\": 18,\n  \"energy_kcal\": 1000,\n  \"fruit_cups\": 0.7,\n  \"whole_fruit_cups\": 0.3,\n  \"vegetable_cups\": 0.9,\n  \"greens_beans_cups\": 0.1,\n  \"whole_grains_oz\": 1.5,\n  \"dairy_cups\": 2,\n  \"protein_foods_oz\": 2,\n  \"seafood_plants_oz\": 0.5,\n  \"unsaturated_fat_g\": 12,\n  \"saturated_fat_g\": 8,\n  \"refined_grains_oz\": 1.5,\n  \"sodium_mg\": 1100,\n  \"added_sugar_g\": 0\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'added_sugar_g': 0,\n 'age_months': 18,\n 'dairy_cups': 2,\n 'energy_kcal': 1000,\n 'fruit_cups': 0.7,\n 'greens_beans_cups': 0.1,\n 'protein_foods_oz': 2,\n 'refined_grains_oz': 1.5,\n 'saturated_fat_g': 8,\n 'seafood_plants_oz': 0.5,\n 'sodium_mg': 1100,\n 'unsaturated_fat_g': 12,\n 'vegetable_cups': 0.9,\n 'whole_fruit_cups': 0.3,\n 'whole_grains_oz': 1.5}\nprint(calculate(\"healthy-eating-index-toddler\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "healthy-eating-index-toddler",
            "evidence": {
              "datasets": {},
              "references": [
                "hei-2020"
              ],
              "type": "published_score"
            },
            "method": "hei-toddlers-2020",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "components": {
                "added_sugar": 10.0,
                "dairy": 10.0,
                "fatty_acids": 10.0,
                "fruit": 5.0,
                "greens_beans": 5.0,
                "protein_foods": 5.0,
                "refined_grains": 10.0,
                "saturated_fat": 10.0,
                "seafood_plants": 5.0,
                "sodium": 10.0,
                "vegetables": 5.0,
                "whole_fruit": 5.0,
                "whole_grains": 10.0
              },
              "score": 100.0
            },
            "warnings": [
              "Supply FPED-compatible equivalents including legumes in both relevant food groups. Ounces and cups are equivalents, not raw measurements."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Sample SD of NN, RMS successive difference, percentage of adjacent differences >50 ms.",
      "id": "heart-rate-variability",
      "limitations": "Use artifact-corrected normal-to-normal intervals of comparable recording duration.",
      "max_years_exclusive": 125,
      "method": "time-domain",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "hrv-1996",
        "pnn50"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "nn_ms": {
            "description": "Ordered artifact-corrected normal-to-normal beat intervals in milliseconds.",
            "items": {
              "exclusiveMinimum": 0,
              "maximum": 10000,
              "type": "integer"
            },
            "maxItems": 50000,
            "minItems": 2,
            "title": "Nn Ms",
            "type": "array"
          }
        },
        "required": [
          "nn_ms"
        ],
        "title": "Intervals",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "HeartRateVariabilityResult": {
            "additionalProperties": false,
            "properties": {
              "pnn50_percent": {
                "description": "Percentage of adjacent intervals differing by more than 50 ms.",
                "title": "Pnn50 Percent",
                "type": "number"
              },
              "rmssd_ms": {
                "description": "Root mean square of successive differences in milliseconds.",
                "title": "Rmssd Ms",
                "type": "number"
              },
              "sdnn_ms": {
                "description": "Sample standard deviation of NN intervals in milliseconds.",
                "title": "Sdnn Ms",
                "type": "number"
              }
            },
            "required": [
              "rmssd_ms",
              "sdnn_ms",
              "pnn50_percent"
            ],
            "title": "HeartRateVariabilityResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/HeartRateVariabilityResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "HeartRateVariabilityResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/heart-rate-variability \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"nn_ms\": [\n    800,\n    850,\n    950\n  ]\n}'",
            "json": "{\n  \"nn_ms\": [\n    800,\n    850,\n    950\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'nn_ms': [800, 850, 950]}\nprint(calculate(\"heart-rate-variability\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "heart-rate-variability",
            "evidence": {
              "datasets": {},
              "references": [
                "hrv-1996",
                "pnn50"
              ],
              "type": "descriptive_statistic"
            },
            "method": "time-domain",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "pnn50_percent": 50.0,
              "rmssd_ms": 79.05694150420949,
              "sdnn_ms": 76.37626158259734
            },
            "warnings": [
              "Use artifact-corrected normal-to-normal intervals of comparable recording duration."
            ]
          }
        }
      ]
    },
    {
      "category": "growth",
      "conditions": "Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone.",
      "evidence_type": "reference_lookup",
      "formula": "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.",
      "id": "height-for-age",
      "limitations": "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.",
      "max_years_exclusive": 19.083333333333332,
      "method": "who-lms",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "pediatric",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult"
      ],
      "references": [
        "who-2006",
        "who-2007"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "height_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Standing height in centimetres.",
            "title": "Height Cm"
          },
          "length_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Recumbent length in centimetres before 24 months.",
            "title": "Length Cm"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          }
        },
        "required": [
          "sex"
        ],
        "title": "Stature",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "HeightForAgeResult": {
            "additionalProperties": false,
            "properties": {
              "percentile": {
                "description": "Percentile in the reference distribution on a 0 to 100 scale.",
                "title": "Percentile",
                "type": "number"
              },
              "reference": {
                "description": "Growth standard or reference series used.",
                "title": "Reference",
                "type": "string"
              },
              "z_score": {
                "description": "Standard deviation score relative to the selected growth reference.",
                "title": "Z Score",
                "type": "number"
              }
            },
            "required": [
              "reference",
              "z_score",
              "percentile"
            ],
            "title": "HeightForAgeResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/HeightForAgeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "HeightForAgeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/height-for-age \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"length_cm\": 49.8842\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"length_cm\": 49.8842\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_days': 0, 'length_cm': 49.8842, 'sex': 'male'}\nprint(calculate(\"height-for-age\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "height-for-age",
            "evidence": {
              "datasets": {
                "len.json": "aa04c54dd29adc7144b5602c3c6ef1a31d1efd7867766ab05989f6c546c982d0"
              },
              "references": [
                "who-2006",
                "who-2007"
              ],
              "type": "reference_lookup"
            },
            "method": "who-lms",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "percentile": 50.0,
              "reference": "who-2006",
              "z_score": 0.0
            },
            "warnings": [
              "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "IR = GI/405, %S = 100/IR, %B = 360I/(G−63).",
      "id": "homa1",
      "limitations": "Fasting steady state only. HOMA1 approximation. Beta unavailable at glucose ≤63 mg/dL.",
      "max_years_exclusive": 125,
      "method": "matthews-homa1",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "matthews-1985"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "fasting_glucose_mg_dl": {
            "description": "Fasting plasma glucose in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Fasting Glucose Mg Dl",
            "type": "number"
          },
          "fasting_insulin_uiu_ml": {
            "description": "Fasting insulin in µIU/mL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Fasting Insulin Uiu Ml",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "fasting_glucose_mg_dl",
          "fasting_insulin_uiu_ml"
        ],
        "title": "Fasting",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Homa1Result": {
            "additionalProperties": false,
            "properties": {
              "beta_percent": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "HOMA1 beta-cell function percentage, null when glucose is at most 63 mg/dL.",
                "title": "Beta Percent"
              },
              "ir": {
                "description": "Fasting HOMA1 insulin resistance index.",
                "title": "Ir",
                "type": "number"
              },
              "sensitivity_percent": {
                "description": "HOMA1 sensitivity as a percentage.",
                "title": "Sensitivity Percent",
                "type": "number"
              }
            },
            "required": [
              "ir",
              "sensitivity_percent",
              "beta_percent"
            ],
            "title": "Homa1Result",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/Homa1Result",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "Homa1Response",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/homa1 \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"fasting_insulin_uiu_ml\": 10,\n  \"fasting_glucose_mg_dl\": 90\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"fasting_insulin_uiu_ml\": 10,\n  \"fasting_glucose_mg_dl\": 90\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'fasting_glucose_mg_dl': 90,\n 'fasting_insulin_uiu_ml': 10}\nprint(calculate(\"homa1\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "homa1",
            "evidence": {
              "datasets": {},
              "references": [
                "matthews-1985"
              ],
              "type": "published_equation"
            },
            "method": "matthews-homa1",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "beta_percent": 133.33333333333334,
              "ir": 2.2222222222222223,
              "sensitivity_percent": 45.0
            },
            "warnings": [
              "Fasting steady state only. HOMA1 approximation. Beta unavailable at glucose ≤63 mg/dL."
            ]
          }
        }
      ]
    },
    {
      "category": "longevity",
      "conditions": "Use a positive residual SD for each marker and at least one nonzero slope.",
      "evidence_type": "published_equation",
      "formula": "[Σ((x−q)k/s²)+age/variance] / [Σ(k/s)²+1/variance]",
      "id": "kdm",
      "limitations": "Requires externally fitted cohort parameters in matching units. No default calibration.",
      "max_years_exclusive": 125,
      "method": "klemera-doubal",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "klemera-2006"
      ],
      "requestSchema": {
        "$defs": {
          "Marker": {
            "additionalProperties": false,
            "properties": {
              "intercept": {
                "description": "Fitted intercept in the marker’s units.",
                "title": "Intercept",
                "type": "number"
              },
              "observation": {
                "description": "Measured marker value in the calibration units.",
                "title": "Observation",
                "type": "number"
              },
              "residual_sd": {
                "description": "Residual standard deviation in the marker’s units.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Residual Sd",
                "type": "number"
              },
              "slope": {
                "description": "Fitted change in the marker per year.",
                "title": "Slope",
                "type": "number"
              }
            },
            "required": [
              "observation",
              "intercept",
              "slope",
              "residual_sd"
            ],
            "title": "Marker",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "age_variance_years2": {
            "description": "Age variance term from calibration in years squared.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Age Variance Years2",
            "type": "number"
          },
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "markers": {
            "description": "Observed biomarkers and corresponding model coefficients from the same calibration.",
            "items": {
              "$ref": "#/$defs/Marker"
            },
            "maxItems": 128,
            "minItems": 1,
            "title": "Markers",
            "type": "array"
          }
        },
        "required": [
          "age_years",
          "age_variance_years2",
          "markers"
        ],
        "title": "KDM",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "KdmResult": {
            "additionalProperties": false,
            "properties": {
              "difference_years": {
                "description": "Estimated age minus chronological age in years.",
                "title": "Difference Years",
                "type": "number"
              },
              "kdm_years": {
                "description": "Klemera–Doubal age estimate in years.",
                "title": "Kdm Years",
                "type": "number"
              }
            },
            "required": [
              "kdm_years",
              "difference_years"
            ],
            "title": "KdmResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/KdmResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "KdmResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/kdm \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"age_variance_years2\": 4,\n  \"markers\": [\n    {\n      \"observation\": 60,\n      \"intercept\": 0,\n      \"slope\": 1,\n      \"residual_sd\": 2\n    }\n  ]\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"age_variance_years2\": 4,\n  \"markers\": [\n    {\n      \"observation\": 60,\n      \"intercept\": 0,\n      \"slope\": 1,\n      \"residual_sd\": 2\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_variance_years2': 4,\n 'age_years': 50,\n 'markers': [{'intercept': 0,\n              'observation': 60,\n              'residual_sd': 2,\n              'slope': 1}]}\nprint(calculate(\"kdm\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "kdm",
            "evidence": {
              "datasets": {},
              "references": [
                "klemera-2006"
              ],
              "type": "published_equation"
            },
            "method": "klemera-doubal",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "difference_years": 5.0,
              "kdm_years": 55.0
            },
            "warnings": [
              "Requires externally fitted cohort parameters in matching units. No default calibration."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "Male 0.407 kg + 0.267 cm − 19.2. Female 0.252 kg + 0.473 cm − 48.3.",
      "id": "lean-body-mass",
      "limitations": "Adult regression estimate.",
      "max_years_exclusive": 125,
      "method": "boer",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "boer-1984"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years",
          "sex"
        ],
        "title": "SexBody",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "LeanBodyMassResult": {
            "additionalProperties": false,
            "properties": {
              "lean_mass_kg": {
                "description": "Estimated lean body mass in kilograms.",
                "title": "Lean Mass Kg",
                "type": "number"
              }
            },
            "required": [
              "lean_mass_kg"
            ],
            "title": "LeanBodyMassResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/LeanBodyMassResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "LeanBodyMassResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lean-body-mass \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\"\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'height_cm': 180,\n 'sex': 'male',\n 'weight_kg': 81}\nprint(calculate(\"lean-body-mass\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "lean-body-mass",
            "evidence": {
              "datasets": {},
              "references": [
                "boer-1984"
              ],
              "type": "published_equation"
            },
            "method": "boer",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "lean_mass_kg": 61.827
            },
            "warnings": [
              "Adult regression estimate."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "TC must cover HDL. Omit equation to skip estimation. For LDL include triglycerides and the chosen equation. Invalid estimates are rejected.",
      "evidence_type": "published_equation",
      "formula": "Non-HDL = TC − HDL. Martin–Hopkins uses TG / stratum factor. Sampson uses the NIH quadratic regression. All concentrations in mg/dL.",
      "id": "lipid-panel",
      "limitations": "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories.",
      "max_years_exclusive": 125,
      "method": "lipid-panel",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "acc-lipids-2026",
        "sampson-2020",
        "martin-2013",
        "friedewald-1972",
        "lipid-ratios"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "description": "Supply TC and HDL alone for non-HDL. Explicitly select an equation for estimated LDL.",
        "properties": {
          "equation": {
            "anyOf": [
              {
                "enum": [
                  "sampson",
                  "martin-hopkins",
                  "friedewald"
                ],
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Selected equation. Omit for a lipid panel without an LDL estimate.",
            "title": "Equation"
          },
          "fasting": {
            "anyOf": [
              {
                "type": "boolean"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Whether the sample was taken fasting.",
            "title": "Fasting"
          },
          "hdl_mg_dl": {
            "description": "HDL cholesterol concentration in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Hdl Mg Dl",
            "type": "number"
          },
          "total_cholesterol_mg_dl": {
            "description": "Total cholesterol in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Total Cholesterol Mg Dl",
            "type": "number"
          },
          "triglycerides_mg_dl": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Triglycerides in mg/dL.",
            "title": "Triglycerides Mg Dl"
          }
        },
        "required": [
          "total_cholesterol_mg_dl",
          "hdl_mg_dl"
        ],
        "title": "LipidPanel",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "LipidPanelResult": {
            "additionalProperties": false,
            "properties": {
              "equation": {
                "anyOf": [
                  {
                    "type": "string"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Selected equation. Omit for a lipid panel without an LDL estimate.",
                "title": "Equation"
              },
              "ldl_mg_dl": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "LDL cholesterol in mg/dL. A lipid panel returns null without an equation.",
                "title": "Ldl Mg Dl"
              },
              "martin_factor": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "TG to VLDL-C factor from the selected stratum, only for Martin–Hopkins.",
                "title": "Martin Factor"
              },
              "non_hdl_mg_dl": {
                "description": "Total minus HDL cholesterol in mg/dL, if both were supplied.",
                "title": "Non Hdl Mg Dl",
                "type": "number"
              },
              "ratios": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Ratios to HDL computed from the available concentrations in mg/dL.",
                "title": "Ratios",
                "type": "object"
              },
              "vldl_mg_dl": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Estimated VLDL cholesterol in mg/dL, when calculated.",
                "title": "Vldl Mg Dl"
              }
            },
            "required": [
              "non_hdl_mg_dl",
              "ldl_mg_dl",
              "vldl_mg_dl",
              "equation",
              "martin_factor",
              "ratios"
            ],
            "title": "LipidPanelResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/LipidPanelResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "LipidPanelResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"friedewald\"\n}'",
            "json": "{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"friedewald\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'equation': 'friedewald',\n 'fasting': True,\n 'hdl_mg_dl': 40,\n 'total_cholesterol_mg_dl': 250,\n 'triglycerides_mg_dl': 300}\nprint(calculate(\"lipid-panel\", **inputs))"
          },
          "label": "Friedewald",
          "response": {
            "calculator": "lipid-panel",
            "evidence": {
              "datasets": {},
              "references": [
                "acc-lipids-2026",
                "sampson-2020",
                "martin-2013",
                "friedewald-1972",
                "lipid-ratios"
              ],
              "type": "published_equation"
            },
            "method": "lipid-panel",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "equation": "friedewald",
              "ldl_mg_dl": 150.0,
              "martin_factor": null,
              "non_hdl_mg_dl": 210.0,
              "ratios": {
                "ldl_hdl": 3.75,
                "tc_hdl": 6.25,
                "tg_hdl": 7.5
              },
              "vldl_mg_dl": 60.0
            },
            "warnings": [
              "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"sampson\"\n}'",
            "json": "{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"sampson\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'equation': 'sampson',\n 'fasting': True,\n 'hdl_mg_dl': 40,\n 'total_cholesterol_mg_dl': 250,\n 'triglycerides_mg_dl': 300}\nprint(calculate(\"lipid-panel\", **inputs))"
          },
          "label": "Sampson–NIH",
          "response": {
            "calculator": "lipid-panel",
            "evidence": {
              "datasets": {},
              "references": [
                "acc-lipids-2026",
                "sampson-2020",
                "martin-2013",
                "friedewald-1972",
                "lipid-ratios"
              ],
              "type": "published_equation"
            },
            "method": "lipid-panel",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "equation": "sampson",
              "ldl_mg_dl": 154.18251627597692,
              "martin_factor": null,
              "non_hdl_mg_dl": 210.0,
              "ratios": {
                "ldl_hdl": 3.854562906899423,
                "tc_hdl": 6.25,
                "tg_hdl": 7.5
              },
              "vldl_mg_dl": 58.89591919660997
            },
            "warnings": [
              "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"martin-hopkins\"\n}'",
            "json": "{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true,\n  \"equation\": \"martin-hopkins\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'equation': 'martin-hopkins',\n 'fasting': True,\n 'hdl_mg_dl': 40,\n 'total_cholesterol_mg_dl': 250,\n 'triglycerides_mg_dl': 300}\nprint(calculate(\"lipid-panel\", **inputs))"
          },
          "label": "Martin–Hopkins",
          "response": {
            "calculator": "lipid-panel",
            "evidence": {
              "datasets": {},
              "references": [
                "acc-lipids-2026",
                "sampson-2020",
                "martin-2013",
                "friedewald-1972",
                "lipid-ratios"
              ],
              "type": "published_equation"
            },
            "method": "lipid-panel",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "equation": "martin-hopkins",
              "ldl_mg_dl": 163.84615384615384,
              "martin_factor": 6.5,
              "non_hdl_mg_dl": 210.0,
              "ratios": {
                "ldl_hdl": 4.096153846153846,
                "tc_hdl": 6.25,
                "tg_hdl": 7.5
              },
              "vldl_mg_dl": 46.15384615384615
            },
            "warnings": [
              "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-panel \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true\n}'",
            "json": "{\n  \"total_cholesterol_mg_dl\": 250,\n  \"hdl_mg_dl\": 40,\n  \"triglycerides_mg_dl\": 300,\n  \"fasting\": true\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'fasting': True,\n 'hdl_mg_dl': 40,\n 'total_cholesterol_mg_dl': 250,\n 'triglycerides_mg_dl': 300}\nprint(calculate(\"lipid-panel\", **inputs))"
          },
          "label": "Non-HDL only",
          "response": {
            "calculator": "lipid-panel",
            "evidence": {
              "datasets": {},
              "references": [
                "acc-lipids-2026",
                "sampson-2020",
                "martin-2013",
                "friedewald-1972",
                "lipid-ratios"
              ],
              "type": "published_equation"
            },
            "method": "lipid-panel",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "equation": null,
              "ldl_mg_dl": null,
              "martin_factor": null,
              "non_hdl_mg_dl": 210.0,
              "ratios": {
                "tc_hdl": 6.25,
                "tg_hdl": 7.5
              },
              "vldl_mg_dl": null
            },
            "warnings": [
              "Select LDL explicitly. Standard Martin–Hopkins requires 7 ≤ TG < 400. Friedewald requires fasting and TG < 400. Sampson supports TG through 800. Confirm fasting for TG ≥400. No diagnostic categories."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "Supply at least one of LDL, total cholesterol or triglycerides in addition to HDL.",
      "evidence_type": "arithmetic",
      "formula": "Divide each supplied lipid concentration by HDL-C.",
      "id": "lipid-ratios",
      "limitations": "TG/HDL depends on concentration units. Use mg/dL.",
      "max_years_exclusive": 125,
      "method": "lipid-ratios",
      "method_version": "1.1.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "lipid-ratios",
        "acc-lipids-2026"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "hdl_mg_dl": {
            "description": "HDL cholesterol concentration in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Hdl Mg Dl",
            "type": "number"
          },
          "ldl_mg_dl": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Measured LDL cholesterol in mg/dL.",
            "title": "Ldl Mg Dl"
          },
          "total_cholesterol_mg_dl": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Total cholesterol in mg/dL.",
            "title": "Total Cholesterol Mg Dl"
          },
          "triglycerides_mg_dl": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Triglycerides in mg/dL.",
            "title": "Triglycerides Mg Dl"
          }
        },
        "required": [
          "hdl_mg_dl"
        ],
        "title": "Ratio",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "LipidRatiosResult": {
            "additionalProperties": false,
            "properties": {
              "non_hdl_mg_dl": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Total minus HDL cholesterol in mg/dL, if both were supplied.",
                "title": "Non Hdl Mg Dl"
              },
              "ratios": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Ratios to HDL computed from the available concentrations in mg/dL.",
                "title": "Ratios",
                "type": "object"
              }
            },
            "required": [
              "non_hdl_mg_dl",
              "ratios"
            ],
            "title": "LipidRatiosResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/LipidRatiosResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "LipidRatiosResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/lipid-ratios \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"hdl_mg_dl\": 50,\n  \"total_cholesterol_mg_dl\": 200\n}'",
            "json": "{\n  \"hdl_mg_dl\": 50,\n  \"total_cholesterol_mg_dl\": 200\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'hdl_mg_dl': 50, 'total_cholesterol_mg_dl': 200}\nprint(calculate(\"lipid-ratios\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "lipid-ratios",
            "evidence": {
              "datasets": {},
              "references": [
                "lipid-ratios",
                "acc-lipids-2026"
              ],
              "type": "arithmetic"
            },
            "method": "lipid-ratios",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "non_hdl_mg_dl": 150.0,
              "ratios": {
                "tc_hdl": 4.0
              }
            },
            "warnings": [
              "TG/HDL depends on concentration units. Use mg/dL."
            ]
          }
        }
      ]
    },
    {
      "category": "nutrition",
      "conditions": "The three percentages must sum to 100.",
      "evidence_type": "arithmetic",
      "formula": "Grams = kcal × fraction / energy per gram (4, 4, 9).",
      "id": "macronutrients",
      "limitations": "Caller-selected split. Excludes alcohol, polyols and special fiber factors.",
      "max_years_exclusive": 125,
      "method": "general-atwater",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "atwater"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "carbohydrate_percent": {
            "description": "Carbohydrate share of energy in percent.",
            "maximum": 100,
            "minimum": 0,
            "title": "Carbohydrate Percent",
            "type": "number"
          },
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          },
          "fat_percent": {
            "description": "Fat share of energy in percent.",
            "maximum": 100,
            "minimum": 0,
            "title": "Fat Percent",
            "type": "number"
          },
          "protein_percent": {
            "description": "Protein share of energy in percent.",
            "maximum": 100,
            "minimum": 0,
            "title": "Protein Percent",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal",
          "carbohydrate_percent",
          "protein_percent",
          "fat_percent"
        ],
        "title": "Macros",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "MacronutrientsResult": {
            "additionalProperties": false,
            "properties": {
              "carbohydrate_g": {
                "description": "Carbohydrate mass in grams.",
                "title": "Carbohydrate G",
                "type": "number"
              },
              "fat_g": {
                "description": "Fat mass in grams.",
                "title": "Fat G",
                "type": "number"
              },
              "protein_g": {
                "description": "Protein mass in grams.",
                "title": "Protein G",
                "type": "number"
              }
            },
            "required": [
              "carbohydrate_g",
              "protein_g",
              "fat_g"
            ],
            "title": "MacronutrientsResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/MacronutrientsResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "MacronutrientsResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/macronutrients \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"energy_kcal\": 2000,\n  \"carbohydrate_percent\": 50,\n  \"protein_percent\": 20,\n  \"fat_percent\": 30\n}'",
            "json": "{\n  \"energy_kcal\": 2000,\n  \"carbohydrate_percent\": 50,\n  \"protein_percent\": 20,\n  \"fat_percent\": 30\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'carbohydrate_percent': 50,\n 'energy_kcal': 2000,\n 'fat_percent': 30,\n 'protein_percent': 20}\nprint(calculate(\"macronutrients\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "macronutrients",
            "evidence": {
              "datasets": {},
              "references": [
                "atwater"
              ],
              "type": "arithmetic"
            },
            "method": "general-atwater",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "carbohydrate_g": 250.0,
              "fat_g": 66.66666666666667,
              "protein_g": 100.0
            },
            "warnings": [
              "Caller-selected split. Excludes alcohol, polyols and special fiber factors."
            ]
          }
        }
      ]
    },
    {
      "category": "nutrition",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "4 × available carbohydrate + 4 × protein + 9 × fat",
      "id": "meal-energy",
      "limitations": "Excludes alcohol, polyols and special fiber factors.",
      "max_years_exclusive": 125,
      "method": "general-atwater",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "atwater"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "available_carbohydrate_g": {
            "description": "Available carbohydrate mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Available Carbohydrate G",
            "type": "number"
          },
          "fat_g": {
            "description": "Fat mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fat G",
            "type": "number"
          },
          "protein_g": {
            "description": "Protein mass in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Protein G",
            "type": "number"
          }
        },
        "required": [
          "available_carbohydrate_g",
          "protein_g",
          "fat_g"
        ],
        "title": "Meal",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "MealEnergyResult": {
            "additionalProperties": false,
            "properties": {
              "energy_kcal": {
                "description": "Energy in kcal for the meal or daily reference calculation.",
                "title": "Energy Kcal",
                "type": "number"
              }
            },
            "required": [
              "energy_kcal"
            ],
            "title": "MealEnergyResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/MealEnergyResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "MealEnergyResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/meal-energy \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"available_carbohydrate_g\": 10,\n  \"protein_g\": 20,\n  \"fat_g\": 10\n}'",
            "json": "{\n  \"available_carbohydrate_g\": 10,\n  \"protein_g\": 20,\n  \"fat_g\": 10\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'available_carbohydrate_g': 10, 'fat_g': 10, 'protein_g': 20}\nprint(calculate(\"meal-energy\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "meal-energy",
            "evidence": {
              "datasets": {},
              "references": [
                "atwater"
              ],
              "type": "arithmetic"
            },
            "method": "general-atwater",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "energy_kcal": 210.0
            },
            "warnings": [
              "Excludes alcohol, polyols and special fiber factors."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Sum each nutrient after converting to consumed amounts. Missing ingredients produce null totals and known subtotals.",
      "id": "meal-nutrients",
      "limitations": "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy.",
      "max_years_exclusive": 125,
      "method": "edible-meal",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion",
        "faorecipe"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          },
          "Item": {
            "additionalProperties": false,
            "properties": {
              "basis": {
                "description": "Per 100 edible grams or absolute consumed amounts.",
                "enum": [
                  "per_100g",
                  "consumed"
                ],
                "title": "Basis",
                "type": "string"
              },
              "estimated": {
                "default": false,
                "description": "True if any supplied weight or nutrient in this portion is estimated.",
                "title": "Estimated",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "nutrients": {
                "$ref": "#/$defs/Amounts",
                "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "weight_g",
              "basis",
              "nutrients",
              "id"
            ],
            "title": "Item",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "items": {
            "description": "Distinct portions. Count a dish once or enter its components separately.",
            "items": {
              "$ref": "#/$defs/Item"
            },
            "maxItems": 250,
            "minItems": 1,
            "title": "Items",
            "type": "array"
          },
          "keys": {
            "anyOf": [
              {
                "items": {
                  "type": "string"
                },
                "maxItems": 92,
                "minItems": 1,
                "type": "array"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients.",
            "title": "Keys"
          }
        },
        "required": [
          "items"
        ],
        "title": "MealItems",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "MealNutrientsResult": {
            "additionalProperties": false,
            "properties": {
              "amounts": {
                "$ref": "#/$defs/Values",
                "description": "Complete amounts by nutrient, with null for incomplete totals."
              },
              "combined": {
                "$ref": "#/$defs/Values",
                "description": "EPA plus DHA in mg and nine essential amino acids in g when supplied. Null if incomplete."
              },
              "coverage": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Fraction of edible ingredient weight reporting each nutrient.",
                "title": "Coverage",
                "type": "object"
              },
              "known": {
                "$ref": "#/$defs/Values",
                "description": "Unrounded sum of reported contributions. Null if none reported."
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "amounts",
              "combined",
              "known",
              "coverage",
              "weight_g"
            ],
            "title": "MealNutrientsResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/MealNutrientsResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "MealNutrientsResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60\n      }\n    }\n  ]\n}'",
            "json": "{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60\n      }\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'items': [{'basis': 'per_100g',\n            'id': 'a',\n            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},\n            'weight_g': 150},\n           {'basis': 'consumed',\n            'id': 'b',\n            'nutrients': {'energy_kcal': 60},\n            'weight_g': 50}]}\nprint(calculate(\"meal-nutrients\", **inputs))"
          },
          "label": "Fiber unknown",
          "response": {
            "calculator": "meal-nutrients",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion",
                "faorecipe"
              ],
              "type": "arithmetic"
            },
            "method": "edible-meal",
            "method_version": "1.0.0",
            "quality": {
              "complete": false,
              "estimated_inputs": [],
              "missing_inputs": [
                "b/fiber_g"
              ]
            },
            "result": {
              "amounts": {
                "energy_kcal": 300.0,
                "fiber_g": null
              },
              "combined": {},
              "coverage": {
                "energy_kcal": 1.0,
                "fiber_g": 0.75
              },
              "known": {
                "energy_kcal": 300.0,
                "fiber_g": 6.0
              },
              "weight_g": 200.0
            },
            "warnings": [
              "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60,\n        \"fiber_g\": 0\n      }\n    }\n  ]\n}'",
            "json": "{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60,\n        \"fiber_g\": 0\n      }\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'items': [{'basis': 'per_100g',\n            'id': 'a',\n            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},\n            'weight_g': 150},\n           {'basis': 'consumed',\n            'id': 'b',\n            'nutrients': {'energy_kcal': 60, 'fiber_g': 0},\n            'weight_g': 50}]}\nprint(calculate(\"meal-nutrients\", **inputs))"
          },
          "label": "Fiber reported as zero",
          "response": {
            "calculator": "meal-nutrients",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion",
                "faorecipe"
              ],
              "type": "arithmetic"
            },
            "method": "edible-meal",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amounts": {
                "energy_kcal": 300.0,
                "fiber_g": 6.0
              },
              "combined": {},
              "coverage": {
                "energy_kcal": 1.0,
                "fiber_g": 1.0
              },
              "known": {
                "energy_kcal": 300.0,
                "fiber_g": 6.0
              },
              "weight_g": 200.0
            },
            "warnings": [
              "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/meal-nutrients \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60,\n        \"fiber_g\": 2\n      }\n    }\n  ]\n}'",
            "json": "{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 160,\n        \"fiber_g\": 4\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 60,\n        \"fiber_g\": 2\n      }\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'items': [{'basis': 'per_100g',\n            'id': 'a',\n            'nutrients': {'energy_kcal': 160, 'fiber_g': 4},\n            'weight_g': 150},\n           {'basis': 'consumed',\n            'id': 'b',\n            'nutrients': {'energy_kcal': 60, 'fiber_g': 2},\n            'weight_g': 50}]}\nprint(calculate(\"meal-nutrients\", **inputs))"
          },
          "label": "Fiber reported as 2 g",
          "response": {
            "calculator": "meal-nutrients",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion",
                "faorecipe"
              ],
              "type": "arithmetic"
            },
            "method": "edible-meal",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amounts": {
                "energy_kcal": 300.0,
                "fiber_g": 8.0
              },
              "combined": {},
              "coverage": {
                "energy_kcal": 1.0,
                "fiber_g": 1.0
              },
              "known": {
                "energy_kcal": 300.0,
                "fiber_g": 8.0
              },
              "weight_g": 200.0
            },
            "warnings": [
              "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy."
            ]
          }
        }
      ]
    },
    {
      "category": "optimization",
      "conditions": "",
      "evidence_type": "optimization",
      "formula": "Optimize multiple days with optional serving increments, meal constraints, minimum variety per meal and total appearance caps. Allocations are ordered by day then meal.",
      "id": "meal-plan-optimization",
      "limitations": "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred.",
      "max_years_exclusive": 125,
      "method": "bounded-meals",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "cost-diet",
        "linear-diet",
        "highs"
      ],
      "requestSchema": {
        "$defs": {
          "Bound": {
            "additionalProperties": false,
            "properties": {
              "maximum": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Inclusive upper limit in the named nutrient unit.",
                "title": "Maximum"
              },
              "minimum": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Inclusive lower limit in the named nutrient unit.",
                "title": "Minimum"
              }
            },
            "title": "Bound",
            "type": "object"
          },
          "Food": {
            "additionalProperties": false,
            "properties": {
              "available_g": {
                "anyOf": [
                  {
                    "maximum": 10000000.0,
                    "minimum": 0,
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Total available grams across the entire plan.",
                "title": "Available G"
              },
              "cost_per_100g": {
                "description": "Price of 100 edible grams in one consistent currency.",
                "maximum": 10000000.0,
                "minimum": 0,
                "title": "Cost Per 100G",
                "type": "number"
              },
              "current_g": {
                "$ref": "#/$defs/Grams",
                "default": 0,
                "description": "Baseline daily grams for the minimum-change objective."
              },
              "excluded": {
                "default": false,
                "description": "Require zero consumption of this candidate.",
                "title": "Excluded",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "increment_g": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Step"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Optional fixed portion increment in grams per meal."
              },
              "max_g": {
                "$ref": "#/$defs/Grams",
                "description": "Maximum daily grams for this candidate."
              },
              "max_meals": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/SlotCount"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Maximum number of meal appearances over the entire plan."
              },
              "min_g": {
                "$ref": "#/$defs/Grams",
                "default": 0,
                "description": "Minimum daily grams for this candidate."
              },
              "nutrients": {
                "additionalProperties": {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                "description": "Known amounts per 100 edible grams. Include every constrained nutrient.",
                "title": "Nutrients",
                "type": "object"
              },
              "preference_penalty": {
                "default": 0,
                "description": "Additional objective units per 100 g, in currency or deviation grams.",
                "maximum": 10000000.0,
                "minimum": 0,
                "title": "Preference Penalty",
                "type": "number"
              }
            },
            "required": [
              "id",
              "nutrients",
              "cost_per_100g",
              "max_g"
            ],
            "title": "Food",
            "type": "object"
          },
          "Grams": {
            "maximum": 50000,
            "minimum": 0,
            "type": "number"
          },
          "SlotCount": {
            "maximum": 42,
            "minimum": 1,
            "type": "integer"
          },
          "Step": {
            "maximum": 50000,
            "minimum": 0.01,
            "type": "number"
          }
        },
        "additionalProperties": false,
        "properties": {
          "budget": {
            "anyOf": [
              {
                "maximum": 10000000.0,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Maximum total monetary cost across all days.",
            "title": "Budget"
          },
          "candidates": {
            "description": "Unique candidate foods with composition per 100 edible grams.",
            "items": {
              "$ref": "#/$defs/Food"
            },
            "maxItems": 64,
            "minItems": 1,
            "title": "Candidates",
            "type": "array"
          },
          "days": {
            "description": "Number of days in the interval.",
            "maximum": 7,
            "minimum": 1,
            "title": "Days",
            "type": "integer"
          },
          "limits": {
            "additionalProperties": {
              "$ref": "#/$defs/Bound"
            },
            "description": "Required daily bounds by nutrient identifier. Include energy_kcal for energy constraints.",
            "maxProperties": 48,
            "minProperties": 1,
            "title": "Limits",
            "type": "object"
          },
          "meals_per_day": {
            "description": "Number of distinct slots each day.",
            "maximum": 6,
            "minimum": 1,
            "title": "Meals Per Day",
            "type": "integer"
          },
          "min_items": {
            "default": 1,
            "description": "Minimum distinct foods per meal.",
            "maximum": 64,
            "minimum": 1,
            "title": "Min Items",
            "type": "integer"
          },
          "minimum_serving_g": {
            "$ref": "#/$defs/Step",
            "default": 1,
            "description": "Smallest included serving in grams per meal."
          },
          "objective": {
            "default": "minimum_cost",
            "description": "Minimize monetary cost or absolute gram deviations plus stated penalties.",
            "enum": [
              "minimum_cost",
              "minimum_change"
            ],
            "title": "Objective",
            "type": "string"
          },
          "per_meal": {
            "additionalProperties": {
              "$ref": "#/$defs/Bound"
            },
            "description": "Additional nutrient limits applied separately to every meal.",
            "title": "Per Meal",
            "type": "object"
          }
        },
        "required": [
          "candidates",
          "limits",
          "days",
          "meals_per_day"
        ],
        "title": "Plan",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "MealPlanOptimizationResult": {
            "additionalProperties": false,
            "properties": {
              "allocation_g": {
                "description": "Grams per candidate for each chronological slot.",
                "items": {
                  "additionalProperties": {
                    "type": "number"
                  },
                  "type": "object"
                },
                "title": "Allocation G",
                "type": "array"
              },
              "cost": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Total monetary cost without preference penalties.",
                "title": "Cost"
              },
              "daily_totals": {
                "description": "Recomputed amounts for constrained nutrients on each day.",
                "items": {
                  "additionalProperties": {
                    "type": "number"
                  },
                  "type": "object"
                },
                "title": "Daily Totals",
                "type": "array"
              },
              "margins": {
                "description": "Daily remaining distances to each nutrient bound.",
                "items": {
                  "additionalProperties": {
                    "$ref": "#/$defs/Slack"
                  },
                  "type": "object"
                },
                "title": "Margins",
                "type": "array"
              },
              "objective": {
                "description": "Minimize monetary cost or absolute gram deviations plus stated penalties.",
                "title": "Objective",
                "type": "string"
              },
              "objective_value": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Final verified objective, including penalties.",
                "title": "Objective Value"
              },
              "status": {
                "description": "Optimal, infeasible, unbounded, limit or solver_error.",
                "title": "Status",
                "type": "string"
              }
            },
            "required": [
              "status",
              "objective",
              "objective_value",
              "cost",
              "allocation_g",
              "daily_totals",
              "margins"
            ],
            "title": "MealPlanOptimizationResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Slack": {
            "additionalProperties": false,
            "properties": {
              "above_minimum": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Achieved amount minus specified lower bound.",
                "title": "Above Minimum"
              },
              "below_maximum": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Specified upper bound minus achieved amount.",
                "title": "Below Maximum"
              }
            },
            "required": [
              "above_minimum",
              "below_maximum"
            ],
            "title": "Slack",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/MealPlanOptimizationResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "MealPlanOptimizationResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/meal-plan-optimization \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"days\": 2,\n  \"meals_per_day\": 2,\n  \"candidates\": [\n    {\n      \"id\": \"a\",\n      \"cost_per_100g\": 1,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 100,\n        \"protein_g\": 10\n      },\n      \"increment_g\": 50\n    },\n    {\n      \"id\": \"b\",\n      \"cost_per_100g\": 2,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 200,\n        \"protein_g\": 10\n      },\n      \"increment_g\": 50\n    }\n  ],\n  \"per_meal\": {\n    \"energy_kcal\": {\n      \"minimum\": 150,\n      \"maximum\": 150\n    }\n  },\n  \"limits\": {\n    \"energy_kcal\": {\n      \"minimum\": 300,\n      \"maximum\": 400\n    },\n    \"protein_g\": {\n      \"minimum\": 25\n    }\n  },\n  \"min_items\": 1\n}'",
            "json": "{\n  \"days\": 2,\n  \"meals_per_day\": 2,\n  \"candidates\": [\n    {\n      \"id\": \"a\",\n      \"cost_per_100g\": 1,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 100,\n        \"protein_g\": 10\n      },\n      \"increment_g\": 50\n    },\n    {\n      \"id\": \"b\",\n      \"cost_per_100g\": 2,\n      \"max_g\": 300,\n      \"nutrients\": {\n        \"energy_kcal\": 200,\n        \"protein_g\": 10\n      },\n      \"increment_g\": 50\n    }\n  ],\n  \"per_meal\": {\n    \"energy_kcal\": {\n      \"minimum\": 150,\n      \"maximum\": 150\n    }\n  },\n  \"limits\": {\n    \"energy_kcal\": {\n      \"minimum\": 300,\n      \"maximum\": 400\n    },\n    \"protein_g\": {\n      \"minimum\": 25\n    }\n  },\n  \"min_items\": 1\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'candidates': [{'cost_per_100g': 1,\n                 'id': 'a',\n                 'increment_g': 50,\n                 'max_g': 300,\n                 'nutrients': {'energy_kcal': 100,\n                               'protein_g': 10}},\n                {'cost_per_100g': 2,\n                 'id': 'b',\n                 'increment_g': 50,\n                 'max_g': 300,\n                 'nutrients': {'energy_kcal': 200,\n                               'protein_g': 10}}],\n 'days': 2,\n 'limits': {'energy_kcal': {'maximum': 400, 'minimum': 300},\n            'protein_g': {'minimum': 25}},\n 'meals_per_day': 2,\n 'min_items': 1,\n 'per_meal': {'energy_kcal': {'maximum': 150, 'minimum': 150}}}\nprint(calculate(\"meal-plan-optimization\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "meal-plan-optimization",
            "evidence": {
              "datasets": {},
              "references": [
                "cost-diet",
                "linear-diet",
                "highs"
              ],
              "type": "optimization"
            },
            "method": "bounded-meals",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "allocation_g": [
                {
                  "a": 150.0,
                  "b": 0.0
                },
                {
                  "a": 150.0,
                  "b": 0.0
                },
                {
                  "a": 150.0,
                  "b": 0.0
                },
                {
                  "a": 150.0,
                  "b": 0.0
                }
              ],
              "cost": 6.0,
              "daily_totals": [
                {
                  "energy_kcal": 300.0,
                  "protein_g": 30.0
                },
                {
                  "energy_kcal": 300.0,
                  "protein_g": 30.0
                }
              ],
              "margins": [
                {
                  "energy_kcal": {
                    "above_minimum": 0.0,
                    "below_maximum": 100.0
                  },
                  "protein_g": {
                    "above_minimum": 5.0,
                    "below_maximum": null
                  }
                },
                {
                  "energy_kcal": {
                    "above_minimum": 0.0,
                    "below_maximum": 100.0
                  },
                  "protein_g": {
                    "above_minimum": 5.0,
                    "below_maximum": null
                  }
                }
              ],
              "objective": "minimum_cost",
              "objective_value": 6.0,
              "status": "optimal"
            },
            "warnings": [
              "Requires the optimization extra. Supply all constraints and exclusions. No dietary suitability or allergen detection is inferred."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "Systolic pressure must exceed diastolic. Provide the appropriate waist threshold for the population.",
      "evidence_type": "guideline_comparison",
      "formula": "Count waist, TG ≥150, low HDL, BP ≥130 or ≥85, glucose ≥100 including applicable treatment.",
      "id": "metabolic-criteria",
      "limitations": "Provide the population- and sex-specific waist threshold from your guideline. Criteria count only.",
      "max_years_exclusive": 125,
      "method": "harmonized-2009",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "metabolic-2009"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "diastolic_mmhg": {
            "description": "Diastolic pressure in mmHg.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Diastolic Mmhg",
            "type": "number"
          },
          "fasting_glucose_mg_dl": {
            "description": "Fasting plasma glucose in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Fasting Glucose Mg Dl",
            "type": "number"
          },
          "hdl_mg_dl": {
            "description": "HDL cholesterol concentration in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Hdl Mg Dl",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "systolic_mmhg": {
            "description": "Systolic pressure in mmHg, above the diastolic value.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Systolic Mmhg",
            "type": "number"
          },
          "treated_high_tg": {
            "description": "Treatment for high triglycerides.",
            "title": "Treated High Tg",
            "type": "boolean"
          },
          "treated_hyperglycemia": {
            "description": "Treatment for high glucose.",
            "title": "Treated Hyperglycemia",
            "type": "boolean"
          },
          "treated_hypertension": {
            "description": "Treatment for high blood pressure.",
            "title": "Treated Hypertension",
            "type": "boolean"
          },
          "treated_low_hdl": {
            "description": "Treatment for low HDL.",
            "title": "Treated Low Hdl",
            "type": "boolean"
          },
          "triglycerides_mg_dl": {
            "description": "Triglycerides in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Triglycerides Mg Dl",
            "type": "number"
          },
          "waist_cm": {
            "description": "Waist circumference in centimetres, using the specified protocol.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Waist Cm",
            "type": "number"
          },
          "waist_cutoff_cm": {
            "description": "Population-specific waist threshold in centimetres, supplied by the caller.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Waist Cutoff Cm",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "sex",
          "waist_cm",
          "waist_cutoff_cm",
          "triglycerides_mg_dl",
          "hdl_mg_dl",
          "systolic_mmhg",
          "diastolic_mmhg",
          "fasting_glucose_mg_dl",
          "treated_high_tg",
          "treated_low_hdl",
          "treated_hypertension",
          "treated_hyperglycemia"
        ],
        "title": "Syndrome",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "MetabolicCriteriaResult": {
            "additionalProperties": false,
            "properties": {
              "criteria": {
                "additionalProperties": {
                  "type": "boolean"
                },
                "description": "Flags for individual metabolic criteria.",
                "title": "Criteria",
                "type": "object"
              },
              "criteria_met": {
                "description": "Number of criteria met out of five.",
                "title": "Criteria Met",
                "type": "integer"
              }
            },
            "required": [
              "criteria_met",
              "criteria"
            ],
            "title": "MetabolicCriteriaResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/MetabolicCriteriaResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "MetabolicCriteriaResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/metabolic-criteria \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"waist_cm\": 102,\n  \"waist_cutoff_cm\": 102,\n  \"triglycerides_mg_dl\": 150,\n  \"hdl_mg_dl\": 40,\n  \"systolic_mmhg\": 130,\n  \"diastolic_mmhg\": 80,\n  \"fasting_glucose_mg_dl\": 90,\n  \"treated_high_tg\": false,\n  \"treated_low_hdl\": false,\n  \"treated_hypertension\": false,\n  \"treated_hyperglycemia\": false\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"sex\": \"male\",\n  \"waist_cm\": 102,\n  \"waist_cutoff_cm\": 102,\n  \"triglycerides_mg_dl\": 150,\n  \"hdl_mg_dl\": 40,\n  \"systolic_mmhg\": 130,\n  \"diastolic_mmhg\": 80,\n  \"fasting_glucose_mg_dl\": 90,\n  \"treated_high_tg\": false,\n  \"treated_low_hdl\": false,\n  \"treated_hypertension\": false,\n  \"treated_hyperglycemia\": false\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'diastolic_mmhg': 80,\n 'fasting_glucose_mg_dl': 90,\n 'hdl_mg_dl': 40,\n 'sex': 'male',\n 'systolic_mmhg': 130,\n 'treated_high_tg': False,\n 'treated_hyperglycemia': False,\n 'treated_hypertension': False,\n 'treated_low_hdl': False,\n 'triglycerides_mg_dl': 150,\n 'waist_cm': 102,\n 'waist_cutoff_cm': 102}\nprint(calculate(\"metabolic-criteria\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "metabolic-criteria",
            "evidence": {
              "datasets": {},
              "references": [
                "metabolic-2009"
              ],
              "type": "guideline_comparison"
            },
            "method": "harmonized-2009",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "criteria": {
                "glucose": false,
                "hdl": false,
                "pressure": true,
                "triglycerides": true,
                "waist": true
              },
              "criteria_met": 3
            },
            "warnings": [
              "Provide the population- and sex-specific waist threshold from your guideline. Criteria count only."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "",
      "evidence_type": "guideline_comparison",
      "formula": "Selected adult components. Daily produce ≥500 g and whole grain ≥90 g. Weekly fish 300–450 g, fatty fish ≥200 g, red meat ≤350 g.",
      "id": "nordic-diet-adherence",
      "limitations": "Produce excludes potatoes, pulses and juice. Whole grain is dry weight. Fish and red meat are ready-to-eat weights. No composite score.",
      "max_years_exclusive": 125,
      "method": "nnr-2023",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "nnr-2023"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "fatty_fish_week_g": {
            "description": "Cooked fatty fish in grams per week.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fatty Fish Week G",
            "type": "number"
          },
          "fish_week_g": {
            "description": "Total cooked fish in grams per week, including fatty fish.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fish Week G",
            "type": "number"
          },
          "produce_g": {
            "description": "Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Produce G",
            "type": "number"
          },
          "red_meat_week_g": {
            "description": "Cooked red meat in grams per week.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Red Meat Week G",
            "type": "number"
          },
          "whole_grain_g": {
            "description": "Daily whole grains in grams of dry weight.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Whole Grain G",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "produce_g",
          "whole_grain_g",
          "fish_week_g",
          "fatty_fish_week_g",
          "red_meat_week_g"
        ],
        "title": "Nordic",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NordicDietAdherenceResult": {
            "additionalProperties": false,
            "properties": {
              "meets": {
                "additionalProperties": {
                  "type": "boolean"
                },
                "description": "Whether each selected criterion is met.",
                "title": "Meets",
                "type": "object"
              }
            },
            "required": [
              "meets"
            ],
            "title": "NordicDietAdherenceResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NordicDietAdherenceResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NordicDietAdherenceResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nordic-diet-adherence \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 35,\n  \"produce_g\": 600,\n  \"whole_grain_g\": 90,\n  \"fish_week_g\": 350,\n  \"fatty_fish_week_g\": 200,\n  \"red_meat_week_g\": 300\n}'",
            "json": "{\n  \"age_years\": 35,\n  \"produce_g\": 600,\n  \"whole_grain_g\": 90,\n  \"fish_week_g\": 350,\n  \"fatty_fish_week_g\": 200,\n  \"red_meat_week_g\": 300\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 35,\n 'fatty_fish_week_g': 200,\n 'fish_week_g': 350,\n 'produce_g': 600,\n 'red_meat_week_g': 300,\n 'whole_grain_g': 90}\nprint(calculate(\"nordic-diet-adherence\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nordic-diet-adherence",
            "evidence": {
              "datasets": {},
              "references": [
                "nnr-2023"
              ],
              "type": "guideline_comparison"
            },
            "method": "nnr-2023",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "meets": {
                "fatty_fish": true,
                "fish": true,
                "produce": true,
                "red_meat": true,
                "whole_grain": true
              }
            },
            "warnings": [
              "Produce excludes potatoes, pulses and juice. Whole grain is dry weight. Fish and red meat are ready-to-eat weights. No composite score."
            ]
          }
        }
      ]
    },
    {
      "category": "assessment",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Mean of complete daily totals and ratio to each applicable EAR, AI or RDA in the same unit.",
      "id": "nutrient-adequacy",
      "limitations": "Observed intake only. A value below an AI cannot establish inadequacy. EFSA supports adults for magnesium and vitamin D.",
      "max_years_exclusive": 125,
      "method": "recorded-intake",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "dri-tables",
        "dri-assessment",
        "efsa-d",
        "efsa-mg",
        "efsa-ul"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "daily": {
            "description": "Complete observed daily amounts in the nutrient unit.",
            "items": {
              "maximum": 10000000.0,
              "minimum": 0,
              "type": "number"
            },
            "maxItems": 366,
            "minItems": 1,
            "title": "Daily",
            "type": "array"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "nutrient": {
            "description": "Canonical nutrient ID including chemical form and unit.",
            "title": "Nutrient",
            "type": "string"
          },
          "profile": {
            "default": "us_canada",
            "description": "Reference system for the comparison.",
            "enum": [
              "us_canada",
              "efsa"
            ],
            "title": "Profile",
            "type": "string"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "stage": {
            "default": "standard",
            "description": "Dietary life stage. Pregnancy and lactation tables require ages 14 through 50.",
            "enum": [
              "standard",
              "pregnant",
              "lactating"
            ],
            "title": "Stage",
            "type": "string"
          }
        },
        "required": [
          "sex",
          "nutrient",
          "daily"
        ],
        "title": "Observed",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NutrientAdequacyResult": {
            "additionalProperties": false,
            "properties": {
              "days": {
                "description": "Number of days in the interval.",
                "title": "Days",
                "type": "integer"
              },
              "mean": {
                "description": "Mean across observed days.",
                "title": "Mean",
                "type": "number"
              },
              "nutrient": {
                "description": "Canonical nutrient ID including chemical form and unit.",
                "title": "Nutrient",
                "type": "string"
              },
              "percent_of_reference": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Recorded daily mean divided by each reference amount, as a percentage.",
                "title": "Percent Of Reference",
                "type": "object"
              },
              "profile": {
                "description": "Reference system for the comparison.",
                "title": "Profile",
                "type": "string"
              },
              "targets": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Reference amounts in the same unit per day.",
                "title": "Targets",
                "type": "object"
              }
            },
            "required": [
              "nutrient",
              "profile",
              "days",
              "mean",
              "targets",
              "percent_of_reference"
            ],
            "title": "NutrientAdequacyResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NutrientAdequacyResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NutrientAdequacyResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-adequacy \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"nutrient\": \"calcium_mg\",\n  \"sex\": \"female\",\n  \"age_years\": 25,\n  \"daily\": [\n    750,\n    950,\n    1000\n  ]\n}'",
            "json": "{\n  \"nutrient\": \"calcium_mg\",\n  \"sex\": \"female\",\n  \"age_years\": 25,\n  \"daily\": [\n    750,\n    950,\n    1000\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 25,\n 'daily': [750, 950, 1000],\n 'nutrient': 'calcium_mg',\n 'sex': 'female'}\nprint(calculate(\"nutrient-adequacy\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nutrient-adequacy",
            "evidence": {
              "datasets": {
                "dri.json": "9121fd1132cd6ed9f7ac8d4b3269284758fd7b34d2571228c72550fcfa3693fa"
              },
              "references": [
                "dri-tables",
                "dri-assessment",
                "efsa-d",
                "efsa-mg",
                "efsa-ul"
              ],
              "type": "guideline_comparison"
            },
            "method": "recorded-intake",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "days": 3,
              "mean": 900.0,
              "nutrient": "calcium_mg",
              "percent_of_reference": {
                "EAR": 112.5,
                "RDA": 90.0
              },
              "profile": "us_canada",
              "targets": {
                "EAR": 800.0,
                "RDA": 1000.0
              }
            },
            "warnings": [
              "Observed intake only. A value below an AI cannot establish inadequacy. EFSA supports adults for magnesium and vitamin D."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Multiply a single form by its conversion factor. EU label salt = sodium × 2.5 by mass.",
      "id": "nutrient-conversion",
      "limitations": "Use mcg for folate and vitamin A forms, mg for niacin, tryptophan and sodium, g for salt. Do not add a converted value to its source.",
      "max_years_exclusive": 125,
      "method": "nutrient-equivalents",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "eu-1169",
        "ods-retinol",
        "ods-folate",
        "ods-niacin",
        "ods-vitd"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "amount": {
            "description": "Quantity in the source unit defined by the selected rule.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Amount",
            "type": "number"
          },
          "conversion": {
            "description": "Conversion rule, including form and direction.",
            "enum": [
              "salt_to_sodium",
              "sodium_to_salt",
              "vitamin_d_iu_to_mcg",
              "vitamin_d_mcg_to_iu",
              "retinol_to_rae",
              "food_beta_carotene_to_rae",
              "supplement_beta_carotene_to_rae",
              "alpha_carotene_to_rae",
              "beta_cryptoxanthin_to_rae",
              "food_folate_to_dfe",
              "folic_acid_with_food_to_dfe",
              "folic_acid_fasting_to_dfe",
              "tryptophan_to_ne",
              "niacin_to_ne",
              "g_to_mg",
              "mg_to_g",
              "mg_to_mcg",
              "mcg_to_mg"
            ],
            "title": "Conversion",
            "type": "string"
          }
        },
        "required": [
          "amount",
          "conversion"
        ],
        "title": "Equivalent",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NutrientConversionResult": {
            "additionalProperties": false,
            "properties": {
              "unit": {
                "description": "Unit of the accompanying measurement.",
                "title": "Unit",
                "type": "string"
              },
              "value": {
                "description": "Numeric measurement in the indicated unit.",
                "title": "Value",
                "type": "number"
              }
            },
            "required": [
              "value",
              "unit"
            ],
            "title": "NutrientConversionResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NutrientConversionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NutrientConversionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-conversion \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"conversion\": \"vitamin_d_iu_to_mcg\",\n  \"amount\": 800\n}'",
            "json": "{\n  \"conversion\": \"vitamin_d_iu_to_mcg\",\n  \"amount\": 800\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'amount': 800, 'conversion': 'vitamin_d_iu_to_mcg'}\nprint(calculate(\"nutrient-conversion\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nutrient-conversion",
            "evidence": {
              "datasets": {},
              "references": [
                "eu-1169",
                "ods-retinol",
                "ods-folate",
                "ods-niacin",
                "ods-vitd"
              ],
              "type": "arithmetic"
            },
            "method": "nutrient-equivalents",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "unit": "mcg",
              "value": 20.0
            },
            "warnings": [
              "Use mcg for folate and vitamin A forms, mg for niacin, tryptophan and sodium, g for salt. Do not add a converted value to its source."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Reported edible grams divided by total edible grams, independently for each requested nutrient.",
      "id": "nutrient-coverage",
      "limitations": "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy.",
      "max_years_exclusive": 125,
      "method": "mass-coverage",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          },
          "Item": {
            "additionalProperties": false,
            "properties": {
              "basis": {
                "description": "Per 100 edible grams or absolute consumed amounts.",
                "enum": [
                  "per_100g",
                  "consumed"
                ],
                "title": "Basis",
                "type": "string"
              },
              "estimated": {
                "default": false,
                "description": "True if any supplied weight or nutrient in this portion is estimated.",
                "title": "Estimated",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "nutrients": {
                "$ref": "#/$defs/Amounts",
                "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "weight_g",
              "basis",
              "nutrients",
              "id"
            ],
            "title": "Item",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "items": {
            "description": "Distinct portions. Count a dish once or enter its components separately.",
            "items": {
              "$ref": "#/$defs/Item"
            },
            "maxItems": 250,
            "minItems": 1,
            "title": "Items",
            "type": "array"
          },
          "keys": {
            "anyOf": [
              {
                "items": {
                  "type": "string"
                },
                "maxItems": 92,
                "minItems": 1,
                "type": "array"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients.",
            "title": "Keys"
          }
        },
        "required": [
          "items"
        ],
        "title": "MealItems",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NutrientCoverageResult": {
            "additionalProperties": false,
            "properties": {
              "coverage": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Fraction of edible ingredient weight reporting each nutrient.",
                "title": "Coverage",
                "type": "object"
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "coverage",
              "weight_g"
            ],
            "title": "NutrientCoverageResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NutrientCoverageResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NutrientCoverageResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-coverage \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 296,\n        \"protein_g\": 2.7\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 120\n      }\n    }\n  ],\n  \"keys\": [\n    \"protein_g\"\n  ]\n}'",
            "json": "{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"weight_g\": 150,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"energy_kcal\": 296,\n        \"protein_g\": 2.7\n      }\n    },\n    {\n      \"id\": \"b\",\n      \"weight_g\": 50,\n      \"basis\": \"consumed\",\n      \"nutrients\": {\n        \"energy_kcal\": 120\n      }\n    }\n  ],\n  \"keys\": [\n    \"protein_g\"\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'items': [{'basis': 'per_100g',\n            'id': 'a',\n            'nutrients': {'energy_kcal': 296, 'protein_g': 2.7},\n            'weight_g': 150},\n           {'basis': 'consumed',\n            'id': 'b',\n            'nutrients': {'energy_kcal': 120},\n            'weight_g': 50}],\n 'keys': ['protein_g']}\nprint(calculate(\"nutrient-coverage\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nutrient-coverage",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion"
              ],
              "type": "descriptive_statistic"
            },
            "method": "mass-coverage",
            "method_version": "1.0.0",
            "quality": {
              "complete": false,
              "estimated_inputs": [],
              "missing_inputs": [
                "b/protein_g"
              ]
            },
            "result": {
              "coverage": {
                "protein_g": 0.75
              },
              "weight_g": 200.0
            },
            "warnings": [
              "Null totals indicate missing contributions. Coverage describes reported weight, not accuracy."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Scale to 100 g, one supplied serving, 1,000 kcal or 1 MJ. One kcal = 4.184 kJ.",
      "id": "nutrient-density",
      "limitations": "Energy densities require positive reported energy. Units follow the nutrient identifier.",
      "max_years_exclusive": 125,
      "method": "edible-density",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-portion",
        "nnr-fibre"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "basis": {
            "description": "Per 100 edible grams or absolute consumed amounts.",
            "enum": [
              "per_100g",
              "consumed"
            ],
            "title": "Basis",
            "type": "string"
          },
          "estimated": {
            "default": false,
            "description": "True if any supplied weight or nutrient in this portion is estimated.",
            "title": "Estimated",
            "type": "boolean"
          },
          "nutrients": {
            "$ref": "#/$defs/Amounts",
            "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
          },
          "serving_g": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Edible grams per serving.",
            "title": "Serving G"
          },
          "weight_g": {
            "description": "Edible weight in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Weight G",
            "type": "number"
          }
        },
        "required": [
          "weight_g",
          "basis",
          "nutrients"
        ],
        "title": "Density",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NutrientDensityResult": {
            "additionalProperties": false,
            "properties": {
              "per_1000_kcal": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Values"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Nutrients per 1,000 kcal."
              },
              "per_100g": {
                "$ref": "#/$defs/Values",
                "description": "Nutrients per 100 edible grams."
              },
              "per_mj": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Values"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Nutrients per megajoule."
              },
              "per_serving": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Values"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Nutrients per serving."
              }
            },
            "required": [
              "per_100g",
              "per_serving",
              "per_1000_kcal",
              "per_mj"
            ],
            "title": "NutrientDensityResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NutrientDensityResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NutrientDensityResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-density \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"weight_g\": 80,\n  \"basis\": \"consumed\",\n  \"nutrients\": {\n    \"energy_kcal\": 160,\n    \"fiber_g\": 4\n  },\n  \"serving_g\": 40\n}'",
            "json": "{\n  \"weight_g\": 80,\n  \"basis\": \"consumed\",\n  \"nutrients\": {\n    \"energy_kcal\": 160,\n    \"fiber_g\": 4\n  },\n  \"serving_g\": 40\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'basis': 'consumed',\n 'nutrients': {'energy_kcal': 160, 'fiber_g': 4},\n 'serving_g': 40,\n 'weight_g': 80}\nprint(calculate(\"nutrient-density\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nutrient-density",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-portion",
                "nnr-fibre"
              ],
              "type": "arithmetic"
            },
            "method": "edible-density",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "per_1000_kcal": {
                "energy_kcal": 1000.0,
                "fiber_g": 25.0
              },
              "per_100g": {
                "energy_kcal": 200.0,
                "fiber_g": 5.0
              },
              "per_mj": {
                "energy_kcal": 239.00573613766727,
                "fiber_g": 5.975143403441682
              },
              "per_serving": {
                "energy_kcal": 80.0,
                "fiber_g": 2.0
              }
            },
            "warnings": [
              "Energy densities require positive reported energy. Units follow the nutrient identifier."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Retained quantity = original amount × USDA or caller-supplied retention fraction.",
      "id": "nutrient-retention",
      "limitations": "Supply nutrient-specific fractions in [0,1] for the actual process. An unknown fraction gives a null result.",
      "max_years_exclusive": 125,
      "method": "true-retention",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "usda-retention",
        "faorecipe"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          },
          "Code": {
            "pattern": "^[0-9]{4}$",
            "type": "string"
          },
          "Factors": {
            "additionalProperties": {
              "maximum": 1,
              "minimum": 0,
              "type": "number"
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "nutrients": {
            "$ref": "#/$defs/Amounts",
            "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
          },
          "retention": {
            "anyOf": [
              {
                "$ref": "#/$defs/Factors"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Fraction retained for each nutrient from zero to one. Supply 1 for a verified unchanged amount."
          },
          "retention_code": {
            "anyOf": [
              {
                "$ref": "#/$defs/Code"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "USDA Release 6 preparation code, four digits including leading zeros. Supply this or custom fractions."
          }
        },
        "required": [
          "nutrients"
        ],
        "title": "Retention",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "NutrientRetentionResult": {
            "additionalProperties": false,
            "properties": {
              "amounts": {
                "$ref": "#/$defs/Values",
                "description": "Complete amounts by nutrient, with null for incomplete totals."
              }
            },
            "required": [
              "amounts"
            ],
            "title": "NutrientRetentionResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/NutrientRetentionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "NutrientRetentionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/nutrient-retention \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"nutrients\": {\n    \"vitamin_c_mg\": 50\n  },\n  \"retention\": {\n    \"vitamin_c_mg\": 0.8\n  }\n}'",
            "json": "{\n  \"nutrients\": {\n    \"vitamin_c_mg\": 50\n  },\n  \"retention\": {\n    \"vitamin_c_mg\": 0.8\n  }\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'nutrients': {'vitamin_c_mg': 50},\n 'retention': {'vitamin_c_mg': 0.8}}\nprint(calculate(\"nutrient-retention\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "nutrient-retention",
            "evidence": {
              "datasets": {},
              "references": [
                "usda-retention",
                "faorecipe"
              ],
              "type": "arithmetic"
            },
            "method": "true-retention",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amounts": {
                "vitamin_c_mg": 40.0
              }
            },
            "warnings": [
              "Supply nutrient-specific fractions in [0,1] for the actual process. An unknown fraction gives a null result."
            ]
          }
        }
      ]
    },
    {
      "category": "longevity",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "141.50225 + (xb + ln(0.00553 × 1.51714 / 0.0076927)) / 0.090165",
      "id": "phenoage",
      "limitations": "Blood chemistry estimate, distinct from DNA methylation. CRP in mg/dL. The difference is arithmetic, not a residual.",
      "max_years_exclusive": 85,
      "method": "phenoage-090165",
      "method_version": "1.0.0",
      "min_years": 20,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "liu-2018",
        "phenoage-coefficients"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 85,
            "minimum": 20,
            "title": "Age Years",
            "type": "number"
          },
          "albumin_g_l": {
            "description": "Serum albumin in g/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Albumin G L",
            "type": "number"
          },
          "alkaline_phosphatase_u_l": {
            "description": "Alkaline phosphatase activity in U/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Alkaline Phosphatase U L",
            "type": "number"
          },
          "creatinine_umol_l": {
            "description": "Serum creatinine in µmol/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Creatinine Umol L",
            "type": "number"
          },
          "crp_mg_dl": {
            "description": "C-reactive protein in mg/dL, not mg/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Crp Mg Dl",
            "type": "number"
          },
          "glucose_mmol_l": {
            "description": "Blood glucose in mmol/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Glucose Mmol L",
            "type": "number"
          },
          "lymphocytes_percent": {
            "description": "Lymphocytes as a percentage of white blood cells.",
            "maximum": 100,
            "minimum": 0,
            "title": "Lymphocytes Percent",
            "type": "number"
          },
          "mcv_fl": {
            "description": "Mean corpuscular volume in fL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Mcv Fl",
            "type": "number"
          },
          "rdw_percent": {
            "description": "Red cell distribution width in percent.",
            "maximum": 100,
            "minimum": 0,
            "title": "Rdw Percent",
            "type": "number"
          },
          "wbc_10e9_l": {
            "description": "White blood cell count in 10⁹/L.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Wbc 10E9 L",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "albumin_g_l",
          "creatinine_umol_l",
          "glucose_mmol_l",
          "crp_mg_dl",
          "lymphocytes_percent",
          "mcv_fl",
          "rdw_percent",
          "alkaline_phosphatase_u_l",
          "wbc_10e9_l"
        ],
        "title": "Pheno",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "PhenoageResult": {
            "additionalProperties": false,
            "properties": {
              "difference_years": {
                "description": "Estimated age minus chronological age in years.",
                "title": "Difference Years",
                "type": "number"
              },
              "phenoage_years": {
                "description": "Blood chemistry phenotypic age estimate in years.",
                "title": "Phenoage Years",
                "type": "number"
              }
            },
            "required": [
              "phenoage_years",
              "difference_years"
            ],
            "title": "PhenoageResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/PhenoageResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "PhenoageResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/phenoage \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"albumin_g_l\": 43,\n  \"creatinine_umol_l\": 80,\n  \"glucose_mmol_l\": 5,\n  \"crp_mg_dl\": 0.1,\n  \"lymphocytes_percent\": 30,\n  \"mcv_fl\": 90,\n  \"rdw_percent\": 13,\n  \"alkaline_phosphatase_u_l\": 70,\n  \"wbc_10e9_l\": 6\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"albumin_g_l\": 43,\n  \"creatinine_umol_l\": 80,\n  \"glucose_mmol_l\": 5,\n  \"crp_mg_dl\": 0.1,\n  \"lymphocytes_percent\": 30,\n  \"mcv_fl\": 90,\n  \"rdw_percent\": 13,\n  \"alkaline_phosphatase_u_l\": 70,\n  \"wbc_10e9_l\": 6\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'albumin_g_l': 43,\n 'alkaline_phosphatase_u_l': 70,\n 'creatinine_umol_l': 80,\n 'crp_mg_dl': 0.1,\n 'glucose_mmol_l': 5,\n 'lymphocytes_percent': 30,\n 'mcv_fl': 90,\n 'rdw_percent': 13,\n 'wbc_10e9_l': 6}\nprint(calculate(\"phenoage\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "phenoage",
            "evidence": {
              "datasets": {},
              "references": [
                "liu-2018",
                "phenoage-coefficients"
              ],
              "type": "published_equation"
            },
            "method": "phenoage-090165",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "difference_years": -7.365643817400922,
              "phenoage_years": 42.63435618259908
            },
            "warnings": [
              "Blood chemistry estimate, distinct from DNA methylation. CRP in mg/dL. The difference is arithmetic, not a residual."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Ages 5–17 average ≥60 moderate-to-vigorous minutes daily. Adults ≥150 moderate-equivalent minutes weekly plus strength on two days.",
      "id": "physical-activity-adherence",
      "limitations": "One complete week. For youth supply vigorous and bone-strengthening days. From 65 supply multicomponent balance and strength days. General population minimums only.",
      "max_years_exclusive": 125,
      "method": "who-2020",
      "method_version": "1.0.0",
      "min_years": 5,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "who-activity"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "balance_days": {
            "anyOf": [
              {
                "maximum": 7,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Days of multicomponent balance and strength activities from age 65.",
            "title": "Balance Days"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "bone_days": {
            "anyOf": [
              {
                "maximum": 7,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Bone strengthening days per week for ages 5–17.",
            "title": "Bone Days"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "moderate_minutes": {
            "description": "Weekly moderate aerobic minutes, excluding vigorous activity.",
            "maximum": 10080,
            "minimum": 0,
            "title": "Moderate Minutes",
            "type": "number"
          },
          "strength_days": {
            "description": "Muscle strengthening days per week.",
            "maximum": 7,
            "minimum": 0,
            "title": "Strength Days",
            "type": "integer"
          },
          "vigorous_days": {
            "anyOf": [
              {
                "maximum": 7,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Vigorous activity days per week for ages 5–17.",
            "title": "Vigorous Days"
          },
          "vigorous_minutes": {
            "description": "Weekly vigorous aerobic minutes.",
            "maximum": 10080,
            "minimum": 0,
            "title": "Vigorous Minutes",
            "type": "number"
          }
        },
        "required": [
          "moderate_minutes",
          "vigorous_minutes",
          "strength_days"
        ],
        "title": "Week",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "PhysicalActivityAdherenceResult": {
            "additionalProperties": false,
            "properties": {
              "aerobic_minimum_met": {
                "description": "Weekly aerobic minimum reached.",
                "title": "Aerobic Minimum Met",
                "type": "boolean"
              },
              "balance_met": {
                "anyOf": [
                  {
                    "type": "boolean"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Balance activity minimum met, if applicable.",
                "title": "Balance Met"
              },
              "bone_met": {
                "anyOf": [
                  {
                    "type": "boolean"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Bone activity minimum met, if applicable.",
                "title": "Bone Met"
              },
              "strength_met": {
                "description": "Strength activity minimum met, if applicable.",
                "title": "Strength Met",
                "type": "boolean"
              },
              "vigorous_met": {
                "anyOf": [
                  {
                    "type": "boolean"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Vigorous activity minimum met, if applicable.",
                "title": "Vigorous Met"
              },
              "weekly_minutes": {
                "description": "Actual moderate plus vigorous minutes for youth, moderate-equivalent minutes for adults.",
                "title": "Weekly Minutes",
                "type": "number"
              }
            },
            "required": [
              "aerobic_minimum_met",
              "strength_met",
              "vigorous_met",
              "bone_met",
              "balance_met",
              "weekly_minutes"
            ],
            "title": "PhysicalActivityAdherenceResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/PhysicalActivityAdherenceResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "PhysicalActivityAdherenceResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/physical-activity-adherence \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"moderate_minutes\": 90,\n  \"vigorous_minutes\": 30,\n  \"strength_days\": 2\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"moderate_minutes\": 90,\n  \"vigorous_minutes\": 30,\n  \"strength_days\": 2\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'moderate_minutes': 90,\n 'strength_days': 2,\n 'vigorous_minutes': 30}\nprint(calculate(\"physical-activity-adherence\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "physical-activity-adherence",
            "evidence": {
              "datasets": {},
              "references": [
                "who-activity"
              ],
              "type": "guideline_comparison"
            },
            "method": "who-2020",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "aerobic_minimum_met": true,
              "balance_met": null,
              "bone_met": null,
              "strength_met": true,
              "vigorous_met": null,
              "weekly_minutes": 150.0
            },
            "warnings": [
              "One complete week. For youth supply vigorous and bone-strengthening days. From 65 supply multicomponent balance and strength days. General population minimums only."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Mass = portions × portion weight or volume × density. Divide mass by the same factors for inverse measures.",
      "id": "portion-conversion",
      "limitations": "Supply food-specific conversion factors. No assumed density.",
      "max_years_exclusive": 125,
      "method": "mass-equivalents",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "fndds-2023"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "density_g_ml": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Measured mass per milliliter for the specified preparation.",
            "title": "Density G Ml"
          },
          "quantity": {
            "description": "Number of measures in the selected input unit.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Quantity",
            "type": "number"
          },
          "serving_g": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Edible grams per serving.",
            "title": "Serving G"
          },
          "unit": {
            "description": "Unit used for the supplied quantity.",
            "enum": [
              "serving",
              "ml",
              "g"
            ],
            "title": "Unit",
            "type": "string"
          }
        },
        "required": [
          "quantity",
          "unit"
        ],
        "title": "Measure",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "PortionConversionResult": {
            "additionalProperties": false,
            "properties": {
              "servings": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Number of equal portions.",
                "title": "Servings"
              },
              "volume_ml": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Volume in milliliters when density is supplied.",
                "title": "Volume Ml"
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "weight_g",
              "servings",
              "volume_ml"
            ],
            "title": "PortionConversionResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/PortionConversionResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "PortionConversionResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/portion-conversion \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"quantity\": 2,\n  \"unit\": \"serving\",\n  \"serving_g\": 45\n}'",
            "json": "{\n  \"quantity\": 2,\n  \"unit\": \"serving\",\n  \"serving_g\": 45\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'quantity': 2, 'serving_g': 45, 'unit': 'serving'}\nprint(calculate(\"portion-conversion\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "portion-conversion",
            "evidence": {
              "datasets": {},
              "references": [
                "fndds-2023"
              ],
              "type": "arithmetic"
            },
            "method": "mass-equivalents",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "servings": 2.0,
              "volume_ml": null,
              "weight_g": 90.0
            },
            "warnings": [
              "Supply food-specific conversion factors. No assumed density."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Population reference intake = reference kg × age and sex coefficient + stage increment in g/day.",
      "id": "protein-requirement",
      "limitations": "From six months. Select the most recent completed age knot. Use reference body weight, pre-pregnancy for pregnancy. Healthy populations only.",
      "max_years_exclusive": 125,
      "method": "efsa-pri",
      "method_version": "1.0.0",
      "min_years": 0.5,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "efsa-protein"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "reference_weight_kg": {
            "description": "Reference body weight in kg, before pregnancy if applicable.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Reference Weight Kg",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "stage": {
            "default": "standard",
            "description": "EFSA protein reference stage. Subscripts for lactation refer to months.",
            "enum": [
              "standard",
              "trimester_1",
              "trimester_2",
              "trimester_3",
              "lactating_0_6",
              "lactating_after_6"
            ],
            "title": "Stage",
            "type": "string"
          }
        },
        "required": [
          "sex",
          "reference_weight_kg"
        ],
        "title": "Protein",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "ProteinRequirementResult": {
            "additionalProperties": false,
            "properties": {
              "g_day": {
                "description": "Reference protein in grams per day.",
                "title": "G Day",
                "type": "number"
              },
              "g_per_kg": {
                "description": "Daily reference protein per kg in grams.",
                "title": "G Per Kg",
                "type": "number"
              },
              "increment_g": {
                "description": "Stage-specific addition to daily protein in grams.",
                "title": "Increment G",
                "type": "number"
              }
            },
            "required": [
              "g_day",
              "g_per_kg",
              "increment_g"
            ],
            "title": "ProteinRequirementResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/ProteinRequirementResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "ProteinRequirementResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/protein-requirement \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 31,\n  \"sex\": \"female\",\n  \"reference_weight_kg\": 60,\n  \"stage\": \"trimester_2\"\n}'",
            "json": "{\n  \"age_years\": 31,\n  \"sex\": \"female\",\n  \"reference_weight_kg\": 60,\n  \"stage\": \"trimester_2\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 31,\n 'reference_weight_kg': 60,\n 'sex': 'female',\n 'stage': 'trimester_2'}\nprint(calculate(\"protein-requirement\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "protein-requirement",
            "evidence": {
              "datasets": {},
              "references": [
                "efsa-protein"
              ],
              "type": "guideline_comparison"
            },
            "method": "efsa-pri",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "g_day": 58.8,
              "g_per_kg": 0.83,
              "increment_g": 9.0
            },
            "warnings": [
              "From six months. Select the most recent completed age knot. Use reference body weight, pre-pregnancy for pregnancy. Healthy populations only."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "QT / √RR, QT / ∛RR, QT + 154(1 − RR), QT + 1.75(HR − 60). QT in ms and RR in seconds internally.",
      "id": "qtc",
      "limitations": "Rate corrections only. No risk interpretation.",
      "max_years_exclusive": 125,
      "method": "qt-correction",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "qtc-comparison"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "qt_ms": {
            "description": "Measured QT interval in milliseconds.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Qt Ms",
            "type": "number"
          },
          "rr_ms": {
            "description": "Measured RR interval in milliseconds.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Rr Ms",
            "type": "number"
          }
        },
        "required": [
          "qt_ms",
          "rr_ms"
        ],
        "title": "QT",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "QtcResult": {
            "additionalProperties": false,
            "properties": {
              "bazett_ms": {
                "description": "Bazett corrected QT interval in milliseconds.",
                "title": "Bazett Ms",
                "type": "number"
              },
              "framingham_ms": {
                "description": "Framingham corrected QT interval in milliseconds.",
                "title": "Framingham Ms",
                "type": "number"
              },
              "fridericia_ms": {
                "description": "Fridericia corrected QT interval in milliseconds.",
                "title": "Fridericia Ms",
                "type": "number"
              },
              "hodges_ms": {
                "description": "Hodges corrected QT interval in milliseconds.",
                "title": "Hodges Ms",
                "type": "number"
              }
            },
            "required": [
              "bazett_ms",
              "fridericia_ms",
              "framingham_ms",
              "hodges_ms"
            ],
            "title": "QtcResult",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/QtcResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "QtcResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/qtc \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"qt_ms\": 410,\n  \"rr_ms\": 1000\n}'",
            "json": "{\n  \"qt_ms\": 410,\n  \"rr_ms\": 1000\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'qt_ms': 410, 'rr_ms': 1000}\nprint(calculate(\"qtc\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "qtc",
            "evidence": {
              "datasets": {},
              "references": [
                "qtc-comparison"
              ],
              "type": "published_equation"
            },
            "method": "qt-correction",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "bazett_ms": 410.0,
              "framingham_ms": 410.0,
              "fridericia_ms": 410.0,
              "hodges_ms": 410.0
            },
            "warnings": [
              "Rate corrections only. No risk interpretation."
            ]
          }
        }
      ]
    },
    {
      "category": "metabolism",
      "conditions": "The sum of the two logarithms must be positive.",
      "evidence_type": "published_equation",
      "formula": "1 / (log10 fasting insulin + log10 fasting glucose)",
      "id": "quicki",
      "limitations": "Use µIU/mL and mg/dL.",
      "max_years_exclusive": 125,
      "method": "katz",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "katz-2000"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "fasting_glucose_mg_dl": {
            "description": "Fasting plasma glucose in mg/dL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Fasting Glucose Mg Dl",
            "type": "number"
          },
          "fasting_insulin_uiu_ml": {
            "description": "Fasting insulin in µIU/mL.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Fasting Insulin Uiu Ml",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "fasting_glucose_mg_dl",
          "fasting_insulin_uiu_ml"
        ],
        "title": "Fasting",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "QuickiResult": {
            "additionalProperties": false,
            "properties": {
              "quicki": {
                "description": "Quantitative insulin sensitivity check index.",
                "title": "Quicki",
                "type": "number"
              }
            },
            "required": [
              "quicki"
            ],
            "title": "QuickiResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/QuickiResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "QuickiResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/quicki \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"fasting_insulin_uiu_ml\": 10,\n  \"fasting_glucose_mg_dl\": 100\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"fasting_insulin_uiu_ml\": 10,\n  \"fasting_glucose_mg_dl\": 100\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'fasting_glucose_mg_dl': 100,\n 'fasting_insulin_uiu_ml': 10}\nprint(calculate(\"quicki\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "quicki",
            "evidence": {
              "datasets": {},
              "references": [
                "katz-2000"
              ],
              "type": "published_equation"
            },
            "method": "katz",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "quicki": 0.3333333333333333
            },
            "warnings": [
              "Use µIU/mL and mg/dL."
            ]
          }
        }
      ]
    },
    {
      "category": "food",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Apply retention once to raw ingredients, sum amounts, divide by final weight or serving count.",
      "id": "recipe-nutrients",
      "limitations": "Include additions explicitly. Account for discarded liquid or fat in the supplied retention fractions. Coverage uses initial ingredient weights.",
      "max_years_exclusive": 125,
      "method": "recipe-yield",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "faorecipe",
        "usda-retention"
      ],
      "requestSchema": {
        "$defs": {
          "Amounts": {
            "additionalProperties": {
              "anyOf": [
                {
                  "maximum": 10000000.0,
                  "minimum": 0,
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          },
          "Code": {
            "pattern": "^[0-9]{4}$",
            "type": "string"
          },
          "Factors": {
            "additionalProperties": {
              "maximum": 1,
              "minimum": 0,
              "type": "number"
            },
            "type": "object"
          },
          "Ingredient": {
            "additionalProperties": false,
            "properties": {
              "basis": {
                "description": "Per 100 edible grams or absolute consumed amounts.",
                "enum": [
                  "per_100g",
                  "consumed"
                ],
                "title": "Basis",
                "type": "string"
              },
              "estimated": {
                "default": false,
                "description": "True if any supplied weight or nutrient in this portion is estimated.",
                "title": "Estimated",
                "type": "boolean"
              },
              "id": {
                "description": "Opaque caller-provided identifier, unique within a request.",
                "pattern": "^[a-zA-Z0-9._-]{1,64}$",
                "title": "Id",
                "type": "string"
              },
              "nutrients": {
                "$ref": "#/$defs/Amounts",
                "description": "Amounts keyed by /v2/nutrients identifiers. Null or absent entries are unknown."
              },
              "preparation": {
                "description": "Raw items require retention fractions. As-served amounts are already adjusted.",
                "enum": [
                  "raw",
                  "as_served"
                ],
                "title": "Preparation",
                "type": "string"
              },
              "retention": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Factors"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "Fraction retained for each nutrient from zero to one. Supply 1 for a verified unchanged amount."
              },
              "retention_code": {
                "anyOf": [
                  {
                    "$ref": "#/$defs/Code"
                  },
                  {
                    "type": "null"
                  }
                ],
                "default": null,
                "description": "USDA Release 6 preparation code, four digits including leading zeros. Supply this or custom fractions."
              },
              "weight_g": {
                "description": "Edible weight in grams.",
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "title": "Weight G",
                "type": "number"
              }
            },
            "required": [
              "weight_g",
              "basis",
              "nutrients",
              "id",
              "preparation"
            ],
            "title": "Ingredient",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "cooked_g": {
            "description": "Final edible weight after cooking in grams.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Cooked G",
            "type": "number"
          },
          "items": {
            "description": "Distinct portions. Count a dish once or enter its components separately.",
            "items": {
              "$ref": "#/$defs/Ingredient"
            },
            "maxItems": 250,
            "minItems": 1,
            "title": "Items",
            "type": "array"
          },
          "keys": {
            "anyOf": [
              {
                "items": {
                  "type": "string"
                },
                "maxItems": 92,
                "minItems": 1,
                "type": "array"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Distinct nutrient IDs to evaluate. Use an explicit list to detect completely absent nutrients.",
            "title": "Keys"
          },
          "servings": {
            "description": "Number of equal portions.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Servings",
            "type": "number"
          }
        },
        "required": [
          "items",
          "cooked_g",
          "servings"
        ],
        "title": "Recipe",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "RecipeNutrientsResult": {
            "additionalProperties": false,
            "properties": {
              "amounts": {
                "$ref": "#/$defs/Values",
                "description": "Complete amounts by nutrient, with null for incomplete totals."
              },
              "combined": {
                "$ref": "#/$defs/Values",
                "description": "EPA plus DHA in mg and nine essential amino acids in g when supplied. Null if incomplete."
              },
              "coverage": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Fraction of edible ingredient weight reporting each nutrient.",
                "title": "Coverage",
                "type": "object"
              },
              "known": {
                "$ref": "#/$defs/Values",
                "description": "Unrounded sum of reported contributions. Null if none reported."
              },
              "per_100g": {
                "$ref": "#/$defs/Values",
                "description": "Nutrients per 100 edible grams."
              },
              "per_serving": {
                "$ref": "#/$defs/Values",
                "description": "Nutrients per serving."
              },
              "weight_g": {
                "description": "Sum of ingredient weights before applying the final cooked yield.",
                "title": "Weight G",
                "type": "number"
              },
              "yield_factor": {
                "description": "Final edible mass divided by initial edible mass.",
                "title": "Yield Factor",
                "type": "number"
              }
            },
            "required": [
              "per_100g",
              "per_serving",
              "yield_factor",
              "amounts",
              "combined",
              "known",
              "coverage",
              "weight_g"
            ],
            "title": "RecipeNutrientsResult",
            "type": "object"
          },
          "Values": {
            "additionalProperties": {
              "anyOf": [
                {
                  "type": "number"
                },
                {
                  "type": "null"
                }
              ]
            },
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/RecipeNutrientsResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "RecipeNutrientsResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/recipe-nutrients \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"preparation\": \"raw\",\n      \"weight_g\": 300,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"protein_g\": 10\n      },\n      \"retention\": {\n        \"protein_g\": 0.9\n      }\n    }\n  ],\n  \"cooked_g\": 225,\n  \"servings\": 3\n}'",
            "json": "{\n  \"items\": [\n    {\n      \"id\": \"a\",\n      \"preparation\": \"raw\",\n      \"weight_g\": 300,\n      \"basis\": \"per_100g\",\n      \"nutrients\": {\n        \"protein_g\": 10\n      },\n      \"retention\": {\n        \"protein_g\": 0.9\n      }\n    }\n  ],\n  \"cooked_g\": 225,\n  \"servings\": 3\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'cooked_g': 225,\n 'items': [{'basis': 'per_100g',\n            'id': 'a',\n            'nutrients': {'protein_g': 10},\n            'preparation': 'raw',\n            'retention': {'protein_g': 0.9},\n            'weight_g': 300}],\n 'servings': 3}\nprint(calculate(\"recipe-nutrients\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "recipe-nutrients",
            "evidence": {
              "datasets": {},
              "references": [
                "faorecipe",
                "usda-retention"
              ],
              "type": "arithmetic"
            },
            "method": "recipe-yield",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "amounts": {
                "protein_g": 27.0
              },
              "combined": {},
              "coverage": {
                "protein_g": 1.0
              },
              "known": {
                "protein_g": 27.0
              },
              "per_100g": {
                "protein_g": 12.0
              },
              "per_serving": {
                "protein_g": 9.0
              },
              "weight_g": 300.0,
              "yield_factor": 0.75
            },
            "warnings": [
              "Include additions explicitly. Account for discarded liquid or fat in the supplied retention fractions. Coverage uses initial ingredient weights."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "50 (male) or 45.5 (female) + 2.3 kg per inch above 60 inches.",
      "id": "reference-weight",
      "limitations": "Historical adult equation. No target weight or dosing advice.",
      "max_years_exclusive": 125,
      "method": "devine",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "devine-1974"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "height_cm": {
            "description": "Height in centimetres, at least five feet.",
            "maximum": 300,
            "minimum": 152.4,
            "title": "Height Cm",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          }
        },
        "required": [
          "age_years",
          "sex",
          "height_cm"
        ],
        "title": "Devine",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "ReferenceWeightResult": {
            "additionalProperties": false,
            "properties": {
              "weight_kg": {
                "description": "Historical reference weight in kilograms.",
                "title": "Weight Kg",
                "type": "number"
              }
            },
            "required": [
              "weight_kg"
            ],
            "title": "ReferenceWeightResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/ReferenceWeightResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "ReferenceWeightResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/reference-weight \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 40,\n  \"sex\": \"female\",\n  \"height_cm\": 152.4\n}'",
            "json": "{\n  \"age_years\": 40,\n  \"sex\": \"female\",\n  \"height_cm\": 152.4\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 40, 'height_cm': 152.4, 'sex': 'female'}\nprint(calculate(\"reference-weight\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "reference-weight",
            "evidence": {
              "datasets": {},
              "references": [
                "devine-1974"
              ],
              "type": "published_equation"
            },
            "method": "devine",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "weight_kg": 45.5
            },
            "warnings": [
              "Historical adult equation. No target weight or dosing advice."
            ]
          }
        }
      ]
    },
    {
      "category": "energy",
      "conditions": "Mifflin requires age 19 through 78. Specify the regression explicitly.",
      "evidence_type": "published_equation",
      "formula": "Sex-specific linear equations of weight (kg), height (cm) and age (years).",
      "id": "resting-energy",
      "limitations": "Resting energy only. Mifflin derivation cohort ages 19–78.",
      "max_years_exclusive": 125,
      "method": "resting-energy-regression",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "mifflin-1990",
        "roza-1984"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "equation": {
            "description": "Resting energy regression to use.",
            "enum": [
              "mifflin",
              "roza"
            ],
            "title": "Equation",
            "type": "string"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "weight_kg",
          "height_cm",
          "age_years",
          "sex",
          "equation"
        ],
        "title": "Resting",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "RestingEnergyResult": {
            "additionalProperties": false,
            "properties": {
              "equation": {
                "description": "Resting energy regression used.",
                "title": "Equation",
                "type": "string"
              },
              "kcal_day": {
                "description": "Estimated daily energy in kcal/day.",
                "title": "Kcal Day",
                "type": "number"
              }
            },
            "required": [
              "equation",
              "kcal_day"
            ],
            "title": "RestingEnergyResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/RestingEnergyResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "RestingEnergyResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/resting-energy \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"equation\": \"mifflin\"\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"equation\": \"mifflin\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'equation': 'mifflin',\n 'height_cm': 180,\n 'sex': 'male',\n 'weight_kg': 81}\nprint(calculate(\"resting-energy\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "resting-energy",
            "evidence": {
              "datasets": {},
              "references": [
                "mifflin-1990",
                "roza-1984"
              ],
              "type": "published_equation"
            },
            "method": "resting-energy-regression",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "equation": "mifflin",
              "kcal_day": 1690.0
            },
            "warnings": [
              "Resting energy only. Mifflin derivation cohort ages 19–78."
            ]
          }
        }
      ]
    },
    {
      "category": "conversion",
      "conditions": "",
      "evidence_type": "arithmetic",
      "formula": "Sodium mg = NaCl g × 1000 × 22.99 / 58.44",
      "id": "salt-sodium",
      "limitations": "Pure sodium chloride only.",
      "max_years_exclusive": 125,
      "method": "nacl",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "salt"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "unit": {
            "description": "Unit of the accompanying measurement.",
            "enum": [
              "salt_g",
              "sodium_mg"
            ],
            "title": "Unit",
            "type": "string"
          },
          "value": {
            "description": "Numeric measurement in the indicated unit.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Value",
            "type": "number"
          }
        },
        "required": [
          "value",
          "unit"
        ],
        "title": "Salt",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "SaltSodiumResult": {
            "additionalProperties": false,
            "properties": {
              "salt_g": {
                "description": "Mass of pure sodium chloride in grams.",
                "title": "Salt G",
                "type": "number"
              },
              "sodium_mg": {
                "description": "Mass of sodium in milligrams.",
                "title": "Sodium Mg",
                "type": "number"
              }
            },
            "required": [
              "salt_g",
              "sodium_mg"
            ],
            "title": "SaltSodiumResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/SaltSodiumResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "SaltSodiumResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/salt-sodium \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"unit\": \"salt_g\",\n  \"value\": 58.44\n}'",
            "json": "{\n  \"unit\": \"salt_g\",\n  \"value\": 58.44\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'unit': 'salt_g', 'value': 58.44}\nprint(calculate(\"salt-sodium\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "salt-sodium",
            "evidence": {
              "datasets": {},
              "references": [
                "salt"
              ],
              "type": "arithmetic"
            },
            "method": "nacl",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "salt_g": 58.44,
              "sodium_mg": 22990.0
            },
            "warnings": [
              "Pure sodium chloride only."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "Male 7.57H − 5.02A − 1.76W − 309. Female 2.11H − 2.29W − 5.78A + 667.",
      "id": "six-minute-walk",
      "limitations": "Healthy reference sample aged 40–80.",
      "max_years_exclusive": 81,
      "method": "enright-sherrill",
      "method_version": "1.0.0",
      "min_years": 40,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "enright-1998"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "maximum": 80,
            "minimum": 40,
            "title": "Age Years",
            "type": "integer"
          },
          "distance_m": {
            "description": "Distance walked in six minutes, in metres.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Distance M",
            "type": "number"
          },
          "height_cm": {
            "description": "Standing height in centimetres.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Height Cm",
            "type": "number"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "weight_kg",
          "height_cm",
          "sex",
          "distance_m"
        ],
        "title": "Walk",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "SixMinuteWalkResult": {
            "additionalProperties": false,
            "properties": {
              "percent_predicted": {
                "description": "Observed distance as a percentage of predicted distance.",
                "title": "Percent Predicted",
                "type": "number"
              },
              "predicted_m": {
                "description": "Predicted distance in metres.",
                "title": "Predicted M",
                "type": "number"
              }
            },
            "required": [
              "predicted_m",
              "percent_predicted"
            ],
            "title": "SixMinuteWalkResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/SixMinuteWalkResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "SixMinuteWalkResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/six-minute-walk \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"distance_m\": 600\n}'",
            "json": "{\n  \"age_years\": 50,\n  \"height_cm\": 180,\n  \"weight_kg\": 81,\n  \"sex\": \"male\",\n  \"distance_m\": 600\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 50,\n 'distance_m': 600,\n 'height_cm': 180,\n 'sex': 'male',\n 'weight_kg': 81}\nprint(calculate(\"six-minute-walk\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "six-minute-walk",
            "evidence": {
              "datasets": {},
              "references": [
                "enright-1998"
              ],
              "type": "published_equation"
            },
            "method": "enright-sherrill",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "percent_predicted": 90.90358160111506,
              "predicted_m": 660.0400000000002
            },
            "warnings": [
              "Healthy reference sample aged 40–80."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "SRI = 200 × fraction of equal valid state pairs 24 elapsed hours apart − 100.",
      "id": "sleep-regularity-index",
      "limitations": "One state per equally spaced epoch. Use 1 for sleep, 0 for wake and ? for missing. Raw score without a minimum recording duration. Short series are illustrative.",
      "max_years_exclusive": 125,
      "method": "sri",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "sri-2017"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "epoch_seconds": {
            "description": "Fixed sleep observation interval in elapsed seconds. Must divide one day.",
            "maximum": 3600,
            "minimum": 1,
            "title": "Epoch Seconds",
            "type": "integer"
          },
          "start": {
            "description": "Start as an ISO timestamp with explicit UTC offset or Z.",
            "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
            "title": "Start",
            "type": "string"
          },
          "states": {
            "description": "Consecutive epochs encoded as 1 asleep, 0 awake or ? missing.",
            "maxLength": 500000,
            "minLength": 2,
            "pattern": "^[01?]+$",
            "title": "States",
            "type": "string"
          }
        },
        "required": [
          "start",
          "epoch_seconds",
          "states"
        ],
        "title": "SleepState",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "SleepRegularityIndexResult": {
            "additionalProperties": false,
            "properties": {
              "coverage_fraction": {
                "description": "Fraction of the defined observation window with usable data.",
                "title": "Coverage Fraction",
                "type": "number"
              },
              "matched_pairs": {
                "description": "Valid pairs with matching sleep states.",
                "title": "Matched Pairs",
                "type": "integer"
              },
              "pair_days": {
                "description": "Valid paired observations expressed in days.",
                "title": "Pair Days",
                "type": "number"
              },
              "score": {
                "description": "Unrounded score in the specified method.",
                "title": "Score",
                "type": "number"
              },
              "valid_pairs": {
                "description": "Pairs exactly 24 hours apart with both states recorded.",
                "title": "Valid Pairs",
                "type": "integer"
              }
            },
            "required": [
              "score",
              "valid_pairs",
              "matched_pairs",
              "coverage_fraction",
              "pair_days"
            ],
            "title": "SleepRegularityIndexResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/SleepRegularityIndexResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "SleepRegularityIndexResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-regularity-index \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"start\": \"2026-01-01T00:00:00Z\",\n  \"epoch_seconds\": 3600,\n  \"states\": \"111111110000000000000000111111110000000000000000\"\n}'",
            "json": "{\n  \"start\": \"2026-01-01T00:00:00Z\",\n  \"epoch_seconds\": 3600,\n  \"states\": \"111111110000000000000000111111110000000000000000\"\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'epoch_seconds': 3600,\n 'start': '2026-01-01T00:00:00Z',\n 'states': '111111110000000000000000111111110000000000000000'}\nprint(calculate(\"sleep-regularity-index\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "sleep-regularity-index",
            "evidence": {
              "datasets": {},
              "references": [
                "sri-2017"
              ],
              "type": "descriptive_statistic"
            },
            "method": "sri",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "coverage_fraction": 1.0,
              "matched_pairs": 24,
              "pair_days": 1.0,
              "score": 100.0,
              "valid_pairs": 24
            },
            "warnings": [
              "One state per equally spaced epoch. Use 1 for sleep, 0 for wake and ? for missing. Raw score without a minimum recording duration. Short series are illustrative."
            ]
          }
        }
      ]
    },
    {
      "category": "lifestyle",
      "conditions": "",
      "evidence_type": "descriptive_statistic",
      "formula": "Elapsed sleep intervals with population SD. Clock SD in hours is 12/π × sqrt(−2 ln mean resultant length).",
      "id": "sleep-variability",
      "limitations": "One main sleep interval per night in chronological order. Duration spans onset to wake. Opposing clock times with no resultant direction return null.",
      "max_years_exclusive": 125,
      "method": "circular-clock",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "sleep-variability"
      ],
      "requestSchema": {
        "$defs": {
          "Episode": {
            "additionalProperties": false,
            "properties": {
              "end": {
                "description": "End as an ISO timestamp with explicit UTC offset or Z.",
                "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
                "title": "End",
                "type": "string"
              },
              "start": {
                "description": "Start as an ISO timestamp with explicit UTC offset or Z.",
                "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(:[0-9]{2}(\\.[0-9]{1,6})?)?(Z|[+-][0-9]{2}:[0-9]{2})$",
                "title": "Start",
                "type": "string"
              }
            },
            "required": [
              "start",
              "end"
            ],
            "title": "Episode",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "episodes": {
            "description": "Ordered, non-overlapping sleep intervals.",
            "items": {
              "$ref": "#/$defs/Episode"
            },
            "maxItems": 366,
            "minItems": 2,
            "title": "Episodes",
            "type": "array"
          },
          "timezone": {
            "description": "IANA time zone for local clock statistics.",
            "maxLength": 80,
            "minLength": 1,
            "title": "Timezone",
            "type": "string"
          }
        },
        "required": [
          "timezone",
          "episodes"
        ],
        "title": "Nights",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "SleepVariabilityResult": {
            "additionalProperties": false,
            "properties": {
              "duration_sd_hours": {
                "description": "Population standard deviation of elapsed duration in hours.",
                "title": "Duration Sd Hours",
                "type": "number"
              },
              "mean_hours": {
                "description": "Mean elapsed sleep interval in hours.",
                "title": "Mean Hours",
                "type": "number"
              },
              "midpoint_sd_hours": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Circular standard deviation of local sleep midpoints in hours.",
                "title": "Midpoint Sd Hours"
              },
              "onset_sd_hours": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Circular standard deviation of local sleep onset in hours.",
                "title": "Onset Sd Hours"
              },
              "wake_sd_hours": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Circular standard deviation of local wake time in hours.",
                "title": "Wake Sd Hours"
              }
            },
            "required": [
              "mean_hours",
              "duration_sd_hours",
              "onset_sd_hours",
              "wake_sd_hours",
              "midpoint_sd_hours"
            ],
            "title": "SleepVariabilityResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/SleepVariabilityResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "SleepVariabilityResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/sleep-variability \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"timezone\": \"Europe/Tallinn\",\n  \"episodes\": [\n    {\n      \"start\": \"2026-12-01T23:50:00+02:00\",\n      \"end\": \"2026-12-02T07:50:00+02:00\"\n    },\n    {\n      \"start\": \"2026-12-03T00:10:00+02:00\",\n      \"end\": \"2026-12-03T08:10:00+02:00\"\n    }\n  ]\n}'",
            "json": "{\n  \"timezone\": \"Europe/Tallinn\",\n  \"episodes\": [\n    {\n      \"start\": \"2026-12-01T23:50:00+02:00\",\n      \"end\": \"2026-12-02T07:50:00+02:00\"\n    },\n    {\n      \"start\": \"2026-12-03T00:10:00+02:00\",\n      \"end\": \"2026-12-03T08:10:00+02:00\"\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'episodes': [{'end': '2026-12-02T07:50:00+02:00',\n               'start': '2026-12-01T23:50:00+02:00'},\n              {'end': '2026-12-03T08:10:00+02:00',\n               'start': '2026-12-03T00:10:00+02:00'}],\n 'timezone': 'Europe/Tallinn'}\nprint(calculate(\"sleep-variability\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "sleep-variability",
            "evidence": {
              "datasets": {},
              "references": [
                "sleep-variability"
              ],
              "type": "descriptive_statistic"
            },
            "method": "circular-clock",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "duration_sd_hours": 0.0,
              "mean_hours": 8.0,
              "midpoint_sd_hours": 0.1666931204841157,
              "onset_sd_hours": 0.16669312048410595,
              "wake_sd_hours": 0.16669312048410595
            },
            "warnings": [
              "One main sleep interval per night in chronological order. Duration spans onset to wake. Opposing clock times with no resultant direction return null."
            ]
          }
        }
      ]
    },
    {
      "category": "assessment",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Sum separate daily sources. Compare only the forms and sources covered by the applicable upper limit.",
      "id": "supplement-exposure",
      "limitations": "Habitual daily exposure. No UL means no comparison. Use preformed retinol, synthetic folic acid or added niacin where relevant. EFSA magnesium covers added dissociable salts and MgO including water.",
      "max_years_exclusive": 125,
      "method": "daily-exposure",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "dri-tables",
        "dri-assessment",
        "efsa-d",
        "efsa-mg",
        "efsa-ul"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "food": {
            "description": "Daily naturally occurring amount, excluding fortification.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Food",
            "type": "number"
          },
          "fortified": {
            "description": "Daily added amount in food or water, separate from natural content and supplements.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Fortified",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "nutrient": {
            "description": "Canonical nutrient ID including chemical form and unit.",
            "title": "Nutrient",
            "type": "string"
          },
          "profile": {
            "default": "us_canada",
            "description": "Reference system for the comparison.",
            "enum": [
              "us_canada",
              "efsa"
            ],
            "title": "Profile",
            "type": "string"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "stage": {
            "default": "standard",
            "description": "Dietary life stage. Pregnancy and lactation tables require ages 14 through 50.",
            "enum": [
              "standard",
              "pregnant",
              "lactating"
            ],
            "title": "Stage",
            "type": "string"
          },
          "supplements": {
            "description": "Individual daily supplement contributions in the specified nutrient unit.",
            "items": {
              "maximum": 10000000.0,
              "minimum": 0,
              "type": "number"
            },
            "maxItems": 100,
            "title": "Supplements",
            "type": "array"
          }
        },
        "required": [
          "sex",
          "nutrient",
          "food",
          "fortified",
          "supplements"
        ],
        "title": "Exposure",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "SupplementExposureResult": {
            "additionalProperties": false,
            "properties": {
              "above_ul": {
                "anyOf": [
                  {
                    "type": "boolean"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Whether the applicable exposure exceeds the upper level, if established.",
                "title": "Above Ul"
              },
              "compared": {
                "description": "Daily amount within the source scope of the upper limit.",
                "title": "Compared",
                "type": "number"
              },
              "nutrient": {
                "description": "Canonical nutrient ID including chemical form and unit.",
                "title": "Nutrient",
                "type": "string"
              },
              "profile": {
                "description": "Reference system for the comparison.",
                "title": "Profile",
                "type": "string"
              },
              "scope": {
                "description": "Sources included in the comparison.",
                "title": "Scope",
                "type": "string"
              },
              "total": {
                "description": "Sum across the three exposure sources.",
                "title": "Total",
                "type": "number"
              },
              "ul": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Tolerable upper intake level per day, null when unavailable.",
                "title": "Ul"
              }
            },
            "required": [
              "nutrient",
              "profile",
              "total",
              "compared",
              "scope",
              "ul",
              "above_ul"
            ],
            "title": "SupplementExposureResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/SupplementExposureResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "SupplementExposureResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/supplement-exposure \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"profile\": \"efsa\",\n  \"nutrient\": \"magnesium_mg\",\n  \"sex\": \"male\",\n  \"age_years\": 40,\n  \"food\": 310,\n  \"fortified\": 40,\n  \"supplements\": [\n    150,\n    75\n  ]\n}'",
            "json": "{\n  \"profile\": \"efsa\",\n  \"nutrient\": \"magnesium_mg\",\n  \"sex\": \"male\",\n  \"age_years\": 40,\n  \"food\": 310,\n  \"fortified\": 40,\n  \"supplements\": [\n    150,\n    75\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 40,\n 'food': 310,\n 'fortified': 40,\n 'nutrient': 'magnesium_mg',\n 'profile': 'efsa',\n 'sex': 'male',\n 'supplements': [150, 75]}\nprint(calculate(\"supplement-exposure\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "supplement-exposure",
            "evidence": {
              "datasets": {},
              "references": [
                "dri-tables",
                "dri-assessment",
                "efsa-d",
                "efsa-mg",
                "efsa-ul"
              ],
              "type": "guideline_comparison"
            },
            "method": "daily-exposure",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "above_ul": true,
              "compared": 265.0,
              "nutrient": "magnesium_mg",
              "profile": "efsa",
              "scope": "added_and_supplemental",
              "total": 575.0,
              "ul": 250.0
            },
            "warnings": [
              "Habitual daily exposure. No UL means no comparison. Use preformed retinol, synthetic folic acid or added niacin where relevant. EFSA magnesium covers added dissociable salts and MgO including water."
            ]
          }
        }
      ]
    },
    {
      "category": "cardiovascular",
      "conditions": "Supply intensity_percent or zones or both. Reserve needs resting_bpm below the maximum. Use increasing non-overlapping zone bounds.",
      "evidence_type": "published_equation",
      "formula": "Maximum = measured or 208 − 0.7 × age. Reserve target = resting + fraction × reserve. Maximum target = fraction × maximum.",
      "id": "target-heart-rate",
      "limitations": "Adult estimates. Percent of reserve and percent of maximum are different intensity scales. The caller chooses percentages.",
      "max_years_exclusive": 125,
      "method": "heart-rate-intensity",
      "method_version": "1.1.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "tanaka-2001",
        "karvonen",
        "aspc-exercise"
      ],
      "requestSchema": {
        "$defs": {
          "Zone": {
            "additionalProperties": false,
            "properties": {
              "lower_percent": {
                "description": "Lower intensity boundary in percent.",
                "maximum": 100,
                "minimum": 0,
                "title": "Lower Percent",
                "type": "number"
              },
              "upper_percent": {
                "description": "Upper intensity boundary in percent.",
                "maximum": 100,
                "minimum": 0,
                "title": "Upper Percent",
                "type": "number"
              }
            },
            "required": [
              "lower_percent",
              "upper_percent"
            ],
            "title": "Zone",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "description": "Supply a single intensity, an ordered list of ranges, or both.",
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "basis": {
            "default": "reserve",
            "description": "Whether percentages refer to heart rate reserve or maximum rate.",
            "enum": [
              "reserve",
              "maximum"
            ],
            "title": "Basis",
            "type": "string"
          },
          "intensity_percent": {
            "anyOf": [
              {
                "maximum": 100,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Requested intensity as a percentage of the selected basis.",
            "title": "Intensity Percent"
          },
          "measured_max_bpm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Measured maximum heart rate in beats/min. Omit for Tanaka prediction.",
            "title": "Measured Max Bpm"
          },
          "resting_bpm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 10000000.0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Resting heart rate in beats/min, required for reserve.",
            "title": "Resting Bpm"
          },
          "zones": {
            "description": "Ordered, non-overlapping intensity ranges. Adjacent boundaries may coincide.",
            "items": {
              "$ref": "#/$defs/Zone"
            },
            "maxItems": 20,
            "title": "Zones",
            "type": "array"
          }
        },
        "required": [
          "age_years"
        ],
        "title": "Heart",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "TargetHeartRateResult": {
            "additionalProperties": false,
            "properties": {
              "basis": {
                "description": "Whether percentages refer to heart rate reserve or maximum rate.",
                "enum": [
                  "reserve",
                  "maximum"
                ],
                "title": "Basis",
                "type": "string"
              },
              "maximum_bpm": {
                "description": "Maximum rate used for the calculation in beats/min.",
                "title": "Maximum Bpm",
                "type": "number"
              },
              "maximum_source": {
                "description": "Whether the maximum was measured or predicted.",
                "enum": [
                  "measured",
                  "tanaka"
                ],
                "title": "Maximum Source",
                "type": "string"
              },
              "predicted_max_bpm": {
                "description": "Age-predicted maximum rate in beats/min.",
                "title": "Predicted Max Bpm",
                "type": "number"
              },
              "reserve_bpm": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Maximum minus resting rate in beats/min, if supplied.",
                "title": "Reserve Bpm"
              },
              "target_bpm": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Target in beats/min for the supplied percentage, otherwise null.",
                "title": "Target Bpm"
              },
              "zones": {
                "description": "Ordered, non-overlapping intensity ranges. Adjacent boundaries may coincide.",
                "items": {
                  "$ref": "#/$defs/ZoneResult"
                },
                "title": "Zones",
                "type": "array"
              }
            },
            "required": [
              "predicted_max_bpm",
              "maximum_bpm",
              "maximum_source",
              "reserve_bpm",
              "basis",
              "target_bpm",
              "zones"
            ],
            "title": "TargetHeartRateResult",
            "type": "object"
          },
          "ZoneResult": {
            "additionalProperties": false,
            "properties": {
              "lower_bpm": {
                "description": "Lower heart rate boundary in beats/min.",
                "title": "Lower Bpm",
                "type": "number"
              },
              "lower_percent": {
                "description": "Lower intensity boundary in percent.",
                "maximum": 100,
                "minimum": 0,
                "title": "Lower Percent",
                "type": "number"
              },
              "upper_bpm": {
                "description": "Upper heart rate boundary in beats/min.",
                "title": "Upper Bpm",
                "type": "number"
              },
              "upper_percent": {
                "description": "Upper intensity boundary in percent.",
                "maximum": 100,
                "minimum": 0,
                "title": "Upper Percent",
                "type": "number"
              }
            },
            "required": [
              "lower_percent",
              "upper_percent",
              "lower_bpm",
              "upper_bpm"
            ],
            "title": "ZoneResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/TargetHeartRateResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "TargetHeartRateResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 40,\n  \"resting_bpm\": 60,\n  \"intensity_percent\": 50,\n  \"zones\": [\n    {\n      \"lower_percent\": 50,\n      \"upper_percent\": 70\n    },\n    {\n      \"lower_percent\": 70,\n      \"upper_percent\": 85\n    }\n  ]\n}'",
            "json": "{\n  \"age_years\": 40,\n  \"resting_bpm\": 60,\n  \"intensity_percent\": 50,\n  \"zones\": [\n    {\n      \"lower_percent\": 50,\n      \"upper_percent\": 70\n    },\n    {\n      \"lower_percent\": 70,\n      \"upper_percent\": 85\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 40,\n 'intensity_percent': 50,\n 'resting_bpm': 60,\n 'zones': [{'lower_percent': 50, 'upper_percent': 70},\n           {'lower_percent': 70, 'upper_percent': 85}]}\nprint(calculate(\"target-heart-rate\", **inputs))"
          },
          "label": "Predicted maximum and reserve",
          "response": {
            "calculator": "target-heart-rate",
            "evidence": {
              "datasets": {},
              "references": [
                "tanaka-2001",
                "karvonen",
                "aspc-exercise"
              ],
              "type": "published_equation"
            },
            "method": "heart-rate-intensity",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "basis": "reserve",
              "maximum_bpm": 180.0,
              "maximum_source": "tanaka",
              "predicted_max_bpm": 180.0,
              "reserve_bpm": 120.0,
              "target_bpm": 120.0,
              "zones": [
                {
                  "lower_bpm": 120.0,
                  "lower_percent": 50.0,
                  "upper_bpm": 144.0,
                  "upper_percent": 70.0
                },
                {
                  "lower_bpm": 144.0,
                  "lower_percent": 70.0,
                  "upper_bpm": 162.0,
                  "upper_percent": 85.0
                }
              ]
            },
            "warnings": [
              "Adult estimates. Percent of reserve and percent of maximum are different intensity scales. The caller chooses percentages."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/target-heart-rate \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 35,\n  \"basis\": \"maximum\",\n  \"measured_max_bpm\": 185,\n  \"zones\": [\n    {\n      \"lower_percent\": 55,\n      \"upper_percent\": 75\n    }\n  ]\n}'",
            "json": "{\n  \"age_years\": 35,\n  \"basis\": \"maximum\",\n  \"measured_max_bpm\": 185,\n  \"zones\": [\n    {\n      \"lower_percent\": 55,\n      \"upper_percent\": 75\n    }\n  ]\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 35,\n 'basis': 'maximum',\n 'measured_max_bpm': 185,\n 'zones': [{'lower_percent': 55, 'upper_percent': 75}]}\nprint(calculate(\"target-heart-rate\", **inputs))"
          },
          "label": "Measured maximum",
          "response": {
            "calculator": "target-heart-rate",
            "evidence": {
              "datasets": {},
              "references": [
                "tanaka-2001",
                "karvonen",
                "aspc-exercise"
              ],
              "type": "published_equation"
            },
            "method": "heart-rate-intensity",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "basis": "maximum",
              "maximum_bpm": 185.0,
              "maximum_source": "measured",
              "predicted_max_bpm": 183.5,
              "reserve_bpm": null,
              "target_bpm": null,
              "zones": [
                {
                  "lower_bpm": 101.75000000000001,
                  "lower_percent": 55.0,
                  "upper_bpm": 138.75,
                  "upper_percent": 75.0
                }
              ]
            },
            "warnings": [
              "Adult estimates. Percent of reserve and percent of maximum are different intensity scales. The caller chooses percentages."
            ]
          }
        }
      ]
    },
    {
      "category": "energy",
      "conditions": "",
      "evidence_type": "published_equation",
      "formula": "TEE (kcal/day) = basal energy (kcal/day) × physical activity level.",
      "id": "tdee",
      "limitations": "Habitual adult activity at energy balance. Supply a basal estimate or measurement and an explicit PAL. No growth, pregnancy or lactation costs.",
      "max_years_exclusive": 125,
      "method": "fao-pal",
      "method_version": "1.0.0",
      "min_years": 18,
      "population": "adult",
      "populations": [
        "adult",
        "older_adult"
      ],
      "references": [
        "fao-pal"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_years": {
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "exclusiveMaximum": 125,
            "minimum": 18,
            "title": "Age Years",
            "type": "number"
          },
          "bmr_kcal_day": {
            "description": "Supplied basal energy expenditure in kcal/day.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Bmr Kcal Day",
            "type": "number"
          },
          "pal": {
            "description": "Dimensionless physical activity level for the selected method.",
            "maximum": 2.4,
            "minimum": 1.4,
            "title": "Pal",
            "type": "number"
          }
        },
        "required": [
          "age_years",
          "bmr_kcal_day",
          "pal"
        ],
        "title": "Expenditure",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "TdeeResult": {
            "additionalProperties": false,
            "properties": {
              "activity": {
                "description": "Activity band for the method and age group.",
                "title": "Activity",
                "type": "string"
              },
              "pal": {
                "description": "Dimensionless physical activity level for the selected method.",
                "title": "Pal",
                "type": "number"
              },
              "tdee_kcal_day": {
                "description": "Estimated total daily expenditure in kcal/day.",
                "title": "Tdee Kcal Day",
                "type": "number"
              }
            },
            "required": [
              "tdee_kcal_day",
              "activity",
              "pal"
            ],
            "title": "TdeeResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/TdeeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "TdeeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/tdee \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 38,\n  \"bmr_kcal_day\": 1697,\n  \"pal\": 1.75\n}'",
            "json": "{\n  \"age_years\": 38,\n  \"bmr_kcal_day\": 1697,\n  \"pal\": 1.75\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 38, 'bmr_kcal_day': 1697, 'pal': 1.75}\nprint(calculate(\"tdee\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "tdee",
            "evidence": {
              "datasets": {},
              "references": [
                "fao-pal"
              ],
              "type": "published_equation"
            },
            "method": "fao-pal",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "activity": "active_or_moderate",
              "pal": 1.75,
              "tdee_kcal_day": 2969.75
            },
            "warnings": [
              "Habitual adult activity at energy balance. Supply a basal estimate or measurement and an explicit PAL. No growth, pregnancy or lactation costs."
            ]
          }
        }
      ]
    },
    {
      "category": "anthropometry",
      "conditions": "Include hip_cm or height_cm, or both. For adults supply weight_kg to enable the BMI eligibility check.",
      "evidence_type": "guideline_comparison",
      "formula": "Waist divided by hip or height in the same units. NICE waist-to-height boundaries at 0.4, 0.5 and 0.6.",
      "id": "waist-ratios",
      "limitations": "NICE central adiposity bands apply from age five. Adult BMI must be below 35. Below 0.4 the ratio is unclassified.",
      "max_years_exclusive": 125,
      "method": "circumference-ratios",
      "method_version": "1.1.0",
      "min_years": 0,
      "population": "all",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "who-waist",
        "ashwell-2012",
        "nice-ng246"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "description": "Age enables NICE classification. For adults, also supply weight to check eligibility.",
        "properties": {
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "height_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Standing height in centimetres.",
            "title": "Height Cm"
          },
          "hip_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Hip circumference in centimetres.",
            "title": "Hip Cm"
          },
          "waist_cm": {
            "description": "Waist circumference in centimetres, using the specified protocol.",
            "exclusiveMinimum": 0,
            "maximum": 300,
            "title": "Waist Cm",
            "type": "number"
          },
          "weight_kg": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 700,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Measured body mass in kilograms.",
            "title": "Weight Kg"
          }
        },
        "required": [
          "waist_cm"
        ],
        "title": "Ratios",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "WaistRatiosResult": {
            "additionalProperties": false,
            "properties": {
              "central_adiposity": {
                "anyOf": [
                  {
                    "type": "string"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Reference band for the waist-to-height ratio when eligible.",
                "title": "Central Adiposity"
              },
              "unclassified_reason": {
                "anyOf": [
                  {
                    "type": "string"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Reason the ratio has no reference band, otherwise null.",
                "title": "Unclassified Reason"
              },
              "waist_height": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Waist divided by height, or null without height.",
                "title": "Waist Height"
              },
              "waist_hip": {
                "anyOf": [
                  {
                    "type": "number"
                  },
                  {
                    "type": "null"
                  }
                ],
                "description": "Waist divided by hip circumference, or null without hip circumference.",
                "title": "Waist Hip"
              }
            },
            "required": [
              "waist_hip",
              "waist_height",
              "central_adiposity",
              "unclassified_reason"
            ],
            "title": "WaistRatiosResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/WaistRatiosResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "WaistRatiosResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/waist-ratios \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"waist_cm\": 80,\n  \"hip_cm\": 100,\n  \"height_cm\": 160,\n  \"age_years\": 15\n}'",
            "json": "{\n  \"waist_cm\": 80,\n  \"hip_cm\": 100,\n  \"height_cm\": 160,\n  \"age_years\": 15\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 15,\n 'height_cm': 160,\n 'hip_cm': 100,\n 'waist_cm': 80}\nprint(calculate(\"waist-ratios\", **inputs))"
          },
          "label": "Adolescent",
          "response": {
            "calculator": "waist-ratios",
            "evidence": {
              "datasets": {},
              "references": [
                "who-waist",
                "ashwell-2012",
                "nice-ng246"
              ],
              "type": "guideline_comparison"
            },
            "method": "circumference-ratios",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "central_adiposity": "increased",
              "unclassified_reason": null,
              "waist_height": 0.5,
              "waist_hip": 0.8
            },
            "warnings": [
              "NICE central adiposity bands apply from age five. Adult BMI must be below 35. Below 0.4 the ratio is unclassified."
            ]
          }
        },
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/waist-ratios \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"waist_cm\": 82,\n  \"height_cm\": 162,\n  \"weight_kg\": 72,\n  \"age_years\": 45\n}'",
            "json": "{\n  \"waist_cm\": 82,\n  \"height_cm\": 162,\n  \"weight_kg\": 72,\n  \"age_years\": 45\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 45,\n 'height_cm': 162,\n 'waist_cm': 82,\n 'weight_kg': 72}\nprint(calculate(\"waist-ratios\", **inputs))"
          },
          "label": "Adult with weight",
          "response": {
            "calculator": "waist-ratios",
            "evidence": {
              "datasets": {},
              "references": [
                "who-waist",
                "ashwell-2012",
                "nice-ng246"
              ],
              "type": "guideline_comparison"
            },
            "method": "circumference-ratios",
            "method_version": "1.1.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "central_adiposity": "increased",
              "unclassified_reason": null,
              "waist_height": 0.5061728395061729,
              "waist_hip": null
            },
            "warnings": [
              "NICE central adiposity bands apply from age five. Adult BMI must be below 35. Below 0.4 the ratio is unclassified."
            ]
          }
        }
      ]
    },
    {
      "category": "growth",
      "conditions": "Supply one age field or both ISO dates, never both forms. The upper limit is the end of completed month 120.",
      "evidence_type": "reference_lookup",
      "formula": "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.",
      "id": "weight-for-age",
      "limitations": "WHO weight-for-age covers through completed month 120.",
      "max_years_exclusive": 10.083333333333334,
      "method": "who-lms",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "pediatric",
      "populations": [
        "infant",
        "child",
        "adolescent",
        "pediatric"
      ],
      "references": [
        "who-2006",
        "who-2007"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "sex",
          "weight_kg"
        ],
        "title": "Mass",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "WeightForAgeResult": {
            "additionalProperties": false,
            "properties": {
              "percentile": {
                "description": "Percentile in the reference distribution on a 0 to 100 scale.",
                "title": "Percentile",
                "type": "number"
              },
              "reference": {
                "description": "Growth standard or reference series used.",
                "title": "Reference",
                "type": "string"
              },
              "z_score": {
                "description": "Standard deviation score relative to the selected growth reference.",
                "title": "Z Score",
                "type": "number"
              }
            },
            "required": [
              "reference",
              "z_score",
              "percentile"
            ],
            "title": "WeightForAgeResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/WeightForAgeResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "WeightForAgeResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/weight-for-age \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"weight_kg\": 3.3464\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"weight_kg\": 3.3464\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_days': 0, 'sex': 'male', 'weight_kg': 3.3464}\nprint(calculate(\"weight-for-age\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "weight-for-age",
            "evidence": {
              "datasets": {
                "wei.json": "b864fb5769a56d9a8df2e0fc2d7a03eecc68f09929244b88b334fd7ee7c6c1fe"
              },
              "references": [
                "who-2006",
                "who-2007"
              ],
              "type": "reference_lookup"
            },
            "method": "who-lms",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "percentile": 50.0,
              "reference": "who-2006",
              "z_score": 0.0
            },
            "warnings": [
              "WHO weight-for-age covers through completed month 120."
            ]
          }
        }
      ]
    },
    {
      "category": "growth",
      "conditions": "Supply one age field or both ISO dates, never both forms. Before 24 months use length_cm alone. From 24 months use height_cm alone.",
      "evidence_type": "reference_lookup",
      "formula": "z = ((x/M)^L − 1)/(L S). Linear interpolation between reference knots. WHO weight-based tails use adjacent SD spacing beyond ±3.",
      "id": "weight-for-length-height",
      "limitations": "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory.",
      "max_years_exclusive": 5.000684462696783,
      "method": "who-lms",
      "method_version": "1.0.0",
      "min_years": 0,
      "population": "pediatric",
      "populations": [
        "infant",
        "child",
        "pediatric"
      ],
      "references": [
        "who-2006"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "height_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Standing height in centimetres.",
            "title": "Height Cm"
          },
          "length_cm": {
            "anyOf": [
              {
                "exclusiveMinimum": 0,
                "maximum": 300,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Recumbent length in centimetres before 24 months.",
            "title": "Length Cm"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "sex": {
            "description": "Sex category used by the source equation or reference table.",
            "enum": [
              "female",
              "male"
            ],
            "title": "Sex",
            "type": "string"
          },
          "weight_kg": {
            "description": "Measured body mass in kilograms.",
            "exclusiveMinimum": 0,
            "maximum": 700,
            "title": "Weight Kg",
            "type": "number"
          }
        },
        "required": [
          "sex",
          "weight_kg"
        ],
        "title": "WeightSize",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "WeightForLengthHeightResult": {
            "additionalProperties": false,
            "properties": {
              "indicator": {
                "description": "Weight-for-length (wfl) or weight-for-height (wfh).",
                "title": "Indicator",
                "type": "string"
              },
              "percentile": {
                "description": "Percentile in the reference distribution on a 0 to 100 scale.",
                "title": "Percentile",
                "type": "number"
              },
              "reference": {
                "description": "Growth standard or reference series used.",
                "title": "Reference",
                "type": "string"
              },
              "z_score": {
                "description": "Standard deviation score relative to the selected growth reference.",
                "title": "Z Score",
                "type": "number"
              }
            },
            "required": [
              "indicator",
              "reference",
              "z_score",
              "percentile"
            ],
            "title": "WeightForLengthHeightResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/WeightForLengthHeightResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "WeightForLengthHeightResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/weight-for-length-height \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"length_cm\": 50,\n  \"weight_kg\": 3.3278\n}'",
            "json": "{\n  \"sex\": \"male\",\n  \"age_days\": 0,\n  \"length_cm\": 50,\n  \"weight_kg\": 3.3278\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_days': 0,\n 'length_cm': 50,\n 'sex': 'male',\n 'weight_kg': 3.3278}\nprint(calculate(\"weight-for-length-height\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "weight-for-length-height",
            "evidence": {
              "datasets": {
                "wfl.json": "abfe51a8839754806968e60bf09fd091e9d1ac530f3cbd1c6f8d9b008dd469d2"
              },
              "references": [
                "who-2006"
              ],
              "type": "reference_lookup"
            },
            "method": "who-lms",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "indicator": "wfl",
              "percentile": 50.0,
              "reference": "who-2006",
              "z_score": 0.0
            },
            "warnings": [
              "WHO results require local reference files. For term children. Use recumbent length before 24 months and standing height thereafter. A single measurement cannot establish growth trajectory."
            ]
          }
        }
      ]
    },
    {
      "category": "diet",
      "conditions": "Supply one age field or both ISO dates, never both forms.",
      "evidence_type": "guideline_comparison",
      "formula": "Age-specific fruit, vegetable and fiber minimums. Compare free sugars below 10%, saturated fat at most 10% and trans fat at most 1% of energy.",
      "id": "who-diet-adherence",
      "limitations": "Complete daily intake from age two. Use naturally occurring fiber and free sugars. No composite score.",
      "max_years_exclusive": 125,
      "method": "who-components",
      "method_version": "1.0.0",
      "min_years": 2,
      "population": "all",
      "populations": [
        "child",
        "adolescent",
        "pediatric",
        "adult",
        "older_adult"
      ],
      "references": [
        "who-carb",
        "who-diet",
        "who-sugars-2015",
        "who-fats-2023"
      ],
      "requestSchema": {
        "additionalProperties": false,
        "properties": {
          "age_days": {
            "anyOf": [
              {
                "exclusiveMaximum": 45657,
                "minimum": 0,
                "type": "integer"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Elapsed days at the measurement. Supply just one age or the date pair.",
            "title": "Age Days"
          },
          "age_months": {
            "anyOf": [
              {
                "exclusiveMaximum": 1500,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age in months, including fractions. Supply just one age or the date pair.",
            "title": "Age Months"
          },
          "age_years": {
            "anyOf": [
              {
                "exclusiveMaximum": 125,
                "minimum": 0,
                "type": "number"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "Age at measurement in years. For integer inputs use completed years.",
            "title": "Age Years"
          },
          "birth_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO calendar date of birth (YYYY-MM-DD). Requires measurement_date.",
            "title": "Birth Date"
          },
          "energy_kcal": {
            "description": "Energy in kcal for the meal or daily reference calculation.",
            "exclusiveMinimum": 0,
            "maximum": 10000000.0,
            "title": "Energy Kcal",
            "type": "number"
          },
          "free_sugar_g": {
            "description": "Free sugar in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Free Sugar G",
            "type": "number"
          },
          "measurement_date": {
            "anyOf": [
              {
                "pattern": "^\\d{4}-\\d{2}-\\d{2}$",
                "type": "string"
              },
              {
                "type": "null"
              }
            ],
            "default": null,
            "description": "ISO measurement date (YYYY-MM-DD). Requires birth_date.",
            "title": "Measurement Date"
          },
          "natural_fiber_g": {
            "description": "Natural fiber in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Natural Fiber G",
            "type": "number"
          },
          "produce_g": {
            "description": "Daily edible fruit and vegetable weight in grams, excluding juice and starchy roots.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Produce G",
            "type": "number"
          },
          "saturated_fat_g": {
            "description": "Saturated fat in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Saturated Fat G",
            "type": "number"
          },
          "trans_fat_g": {
            "description": "Trans fat in grams.",
            "maximum": 10000000.0,
            "minimum": 0,
            "title": "Trans Fat G",
            "type": "number"
          }
        },
        "required": [
          "energy_kcal",
          "natural_fiber_g",
          "produce_g",
          "free_sugar_g",
          "saturated_fat_g",
          "trans_fat_g"
        ],
        "title": "World",
        "type": "object"
      },
      "responseSchema": {
        "$defs": {
          "Evidence": {
            "additionalProperties": false,
            "properties": {
              "datasets": {
                "additionalProperties": {
                  "type": "string"
                },
                "description": "Reference filenames mapped to SHA-256 checksums used for this result.",
                "title": "Datasets",
                "type": "object"
              },
              "references": {
                "description": "Source identifiers resolved by GET /v2/references.",
                "items": {
                  "type": "string"
                },
                "title": "References",
                "type": "array"
              },
              "type": {
                "description": "Category of evidence supporting the method.",
                "title": "Type",
                "type": "string"
              }
            },
            "required": [
              "type",
              "references",
              "datasets"
            ],
            "title": "Evidence",
            "type": "object"
          },
          "Quality": {
            "additionalProperties": false,
            "properties": {
              "complete": {
                "description": "No required contribution to the requested quantities is missing.",
                "title": "Complete",
                "type": "boolean"
              },
              "estimated_inputs": {
                "description": "Contributions explicitly marked as estimated by the caller.",
                "items": {
                  "type": "string"
                },
                "title": "Estimated Inputs",
                "type": "array"
              },
              "missing_inputs": {
                "description": "Missing contributions or intervals.",
                "items": {
                  "type": "string"
                },
                "title": "Missing Inputs",
                "type": "array"
              }
            },
            "required": [
              "complete",
              "missing_inputs",
              "estimated_inputs"
            ],
            "title": "Quality",
            "type": "object"
          },
          "WhoDietAdherenceResult": {
            "additionalProperties": false,
            "properties": {
              "energy_percent": {
                "additionalProperties": {
                  "type": "number"
                },
                "description": "Shares of total energy, expressed in percent.",
                "title": "Energy Percent",
                "type": "object"
              },
              "meets": {
                "additionalProperties": {
                  "type": "boolean"
                },
                "description": "Whether each selected criterion is met.",
                "title": "Meets",
                "type": "object"
              }
            },
            "required": [
              "meets",
              "energy_percent"
            ],
            "title": "WhoDietAdherenceResult",
            "type": "object"
          }
        },
        "additionalProperties": false,
        "properties": {
          "calculator": {
            "description": "Registry ID used in /v2/calculate/{id}.",
            "title": "Calculator",
            "type": "string"
          },
          "evidence": {
            "$ref": "#/$defs/Evidence",
            "description": "Method classification, source IDs and exact reference files used."
          },
          "method": {
            "description": "Scientific method or family of equations used.",
            "title": "Method",
            "type": "string"
          },
          "method_version": {
            "description": "Revision of the calculation, independent of the package version.",
            "title": "Method Version",
            "type": "string"
          },
          "quality": {
            "$ref": "#/$defs/Quality",
            "description": "Completeness of requested inputs, independent of clinical validity."
          },
          "result": {
            "$ref": "#/$defs/WhoDietAdherenceResult",
            "description": "Method-specific output. Keep full precision for subsequent calculations."
          },
          "warnings": {
            "description": "Applicability and interpretation limits for this method.",
            "items": {
              "type": "string"
            },
            "title": "Warnings",
            "type": "array"
          }
        },
        "required": [
          "calculator",
          "method",
          "method_version",
          "result",
          "warnings",
          "evidence",
          "quality"
        ],
        "title": "WhoDietAdherenceResponse",
        "type": "object"
      },
      "scenarios": [
        {
          "examples": {
            "curl": "curl -fsS http://127.0.0.1:8000/v2/calculate/who-diet-adherence \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n  \"age_years\": 10,\n  \"energy_kcal\": 2100,\n  \"produce_g\": 400,\n  \"natural_fiber_g\": 25,\n  \"free_sugar_g\": 25,\n  \"saturated_fat_g\": 20,\n  \"trans_fat_g\": 1\n}'",
            "json": "{\n  \"age_years\": 10,\n  \"energy_kcal\": 2100,\n  \"produce_g\": 400,\n  \"natural_fiber_g\": 25,\n  \"free_sugar_g\": 25,\n  \"saturated_fat_g\": 20,\n  \"trans_fat_g\": 1\n}",
            "python": "from biomathkit import calculate\n\ninputs = {'age_years': 10,\n 'energy_kcal': 2100,\n 'free_sugar_g': 25,\n 'natural_fiber_g': 25,\n 'produce_g': 400,\n 'saturated_fat_g': 20,\n 'trans_fat_g': 1}\nprint(calculate(\"who-diet-adherence\", **inputs))"
          },
          "label": "Example",
          "response": {
            "calculator": "who-diet-adherence",
            "evidence": {
              "datasets": {},
              "references": [
                "who-carb",
                "who-diet",
                "who-sugars-2015",
                "who-fats-2023"
              ],
              "type": "guideline_comparison"
            },
            "method": "who-components",
            "method_version": "1.0.0",
            "quality": {
              "complete": true,
              "estimated_inputs": [],
              "missing_inputs": []
            },
            "result": {
              "energy_percent": {
                "free_sugar": 4.761904761904762,
                "saturated_fat": 8.571428571428571,
                "trans_fat": 0.42857142857142855
              },
              "meets": {
                "fiber": true,
                "free_sugar": true,
                "produce": true,
                "saturated_fat": true,
                "trans_fat": true
              }
            },
            "warnings": [
              "Complete daily intake from age two. Use naturally occurring fiber and free sugars. No composite score."
            ]
          }
        }
      ]
    }
  ],
  "optional": [
    "aap.json",
    "bfa.json",
    "bmi.json",
    "dri.json",
    "hc.json",
    "hfa.json",
    "len.json",
    "wei.json",
    "wfa.json",
    "wfh.json",
    "wfl.json"
  ],
  "sources": {
    "aap-2017": "https://doi.org/10.1542/peds.2017-1904",
    "abi-2012": "https://pubmed.ncbi.nlm.nih.gov/23159553/",
    "acc-lipids-2026": "https://doi.org/10.1161/CIR.0000000000001423",
    "ada-risk": "https://professional.diabetes.org/sites/dpro/files/2023-12/type_2_diabetes_risk_test.pdf",
    "adag-2008": "https://pubmed.ncbi.nlm.nih.gov/18540046/",
    "aha-2025": "https://www.heart.org/en/health-topics/high-blood-pressure/understanding-blood-pressure-readings",
    "ase-2017": "https://pubmed.ncbi.nlm.nih.gov/28385280/",
    "ashwell-2012": "https://pubmed.ncbi.nlm.nih.gov/22106927/",
    "aspc-exercise": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9586849/",
    "atwater": "https://www.fao.org/4/y5022e/y5022e00.htm",
    "bergman-2011": "https://pubmed.ncbi.nlm.nih.gov/21372804/",
    "boer-1984": "https://pubmed.ncbi.nlm.nih.gov/6496691/",
    "cdc-2022": "https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm",
    "cdc-adult": "https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html",
    "cgm-consensus": "https://doi.org/10.2337/dci19-0028",
    "cost-diet": "https://pubmed.ncbi.nlm.nih.gov/32153808/",
    "devine-1974": "Devine BJ. Gentamicin therapy. Drug Intell Clin Pharm. 1974;8:650–655.",
    "dri-assessment": "https://www.ncbi.nlm.nih.gov/books/NBK222891/",
    "dri-energy-2023": "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/equations-estimate-energy-requirement.html",
    "dri-tables": "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html",
    "efsa-caffeine": "https://www.efsa.europa.eu/en/topics/topic/caffeine",
    "efsa-d": "https://doi.org/10.2903/j.efsa.2016.4547",
    "efsa-mg": "https://doi.org/10.2903/j.efsa.2015.4186",
    "efsa-protein": "https://doi.org/10.2903/j.efsa.2012.2557",
    "efsa-ul": "https://www.efsa.europa.eu/sites/default/files/assets/UL_Summary_tables.pdf",
    "enright-1998": "https://pubmed.ncbi.nlm.nih.gov/9817683/",
    "eu-1169": "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02011R1169-20250401",
    "fao-pal": "https://www.fao.org/4/Y5686e/y5686e07.htm",
    "faorecipe": "https://www.fao.org/4/y4705e/y4705e23.htm",
    "findrisc-2003": "https://pubmed.ncbi.nlm.nih.gov/12610029/",
    "findrisc-form": "https://media.idf.org/media/uploads/sites/2/2026/11/Finrisk-questionnaire.pdf",
    "findrisc-guidance": "https://diabetes.fi/lahteet-ja-kayttoohjeet-kansansairauksien-riskitesti/",
    "fndds-2023": "https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2021_2023_At_A_Glance.pdf",
    "framingham-2008": "https://pubmed.ncbi.nlm.nih.gov/18212285/",
    "friedewald-1972": "https://pubmed.ncbi.nlm.nih.gov/4337382/",
    "glycemic-load": "https://glycemicindex.com/2021/11/glycemic-load-and-diabetes/",
    "hei-2020": "https://epi.grants.cancer.gov/hei/hei-2020-table1.html",
    "hei-macro": "https://epi.grants.cancer.gov/hei/sas-code.html",
    "highs": "https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html",
    "hrv-1996": "https://pubmed.ncbi.nlm.nih.gov/8598068/",
    "karvonen": "Karvonen MJ et al. The effects of training on heart rate. Ann Med Exp Biol Fenn 1957;35:307–315.",
    "katz-2000": "https://pubmed.ncbi.nlm.nih.gov/10902785/",
    "klemera-2006": "https://pubmed.ncbi.nlm.nih.gov/16318865/",
    "kouri-1995": "https://pubmed.ncbi.nlm.nih.gov/7496846/",
    "krakauer-2012": "https://pubmed.ncbi.nlm.nih.gov/22815707/",
    "linear-diet": "https://pubmed.ncbi.nlm.nih.gov/34870073/",
    "lipid-ratios": "https://doi.org/10.2147/VHRM.S6269",
    "liu-2018": "https://pubmed.ncbi.nlm.nih.gov/30596641/",
    "martin-2013": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4226221/#F2",
    "matthews-1985": "https://pubmed.ncbi.nlm.nih.gov/3899825/",
    "metabolic-2009": "https://pubmed.ncbi.nlm.nih.gov/19805654/",
    "mifflin-1990": "https://pubmed.ncbi.nlm.nih.gov/2305711/",
    "mosteller-1987": "https://pubmed.ncbi.nlm.nih.gov/3657876/",
    "navy-1984": "Hodgdon & Beckett, Naval Health Research Center reports 84-11 and 84-29 (1984), Siri density conversion",
    "nice-ng246": "https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity",
    "nnr-2023": "https://pub.norden.org/nord2023-003/recommendations.html",
    "nnr-fibre": "https://pub.norden.org/nord2023-003/dietary-fibre.html",
    "ods-folate": "https://ods.od.nih.gov/factsheets/Folate-HealthProfessional/",
    "ods-niacin": "https://ods.od.nih.gov/factsheets/Niacin-HealthProfessional/",
    "ods-retinol": "https://ods.od.nih.gov/factsheets/VitaminA-HealthProfessional/",
    "ods-vitd": "https://ods.od.nih.gov/factsheets/VitaminD-HealthProfessional/",
    "phenoage-coefficients": "https://doi.org/10.3389/fendo.2026.1995443",
    "pnn50": "https://physionet.org/physiotools/wag/pnnlis-1.htm",
    "qtc-comparison": "https://pubmed.ncbi.nlm.nih.gov/39009079/",
    "roza-1984": "https://pubmed.ncbi.nlm.nih.gov/6741850/",
    "salt": "https://pubchem.ncbi.nlm.nih.gov/compound/Sodium-Chloride",
    "sampson-2020": "https://pubmed.ncbi.nlm.nih.gov/32101259/",
    "searle-2008": "https://pubmed.ncbi.nlm.nih.gov/18826625/",
    "si": "https://www.amamanualofstyle.com/page/si-conversion-calculator",
    "sleep-variability": "https://doi.org/10.1093/sleep/zsab103",
    "sri-2017": "https://doi.org/10.1038/s41598-017-03171-4",
    "tanaka-2001": "https://pubmed.ncbi.nlm.nih.gov/11153730/",
    "thomas-2013": "https://pubmed.ncbi.nlm.nih.gov/23519954/",
    "usda-portion": "https://fdc.nal.usda.gov/Foundation_Foods_Documentation/",
    "usda-retention": "https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/methods-and-application-of-food-composition-laboratory/mafcl-site-pages/nutrient-retention-factors/",
    "valdez-1993": "https://pubmed.ncbi.nlm.nih.gov/8384168/",
    "who-2006": "https://www.who.int/tools/child-growth-standards/standards",
    "who-2007": "https://www.who.int/toolkits/growth-reference-data-for-5to19-years",
    "who-activity": "https://www.who.int/publications/i/item/9789240015128",
    "who-carb": "https://www.who.int/news/item/17-07-2023-who-updates-guidelines-on-fats-and-carbohydrates",
    "who-diet": "https://www.who.int/news-room/fact-sheets/detail/healthy-diet",
    "who-fats-2023": "https://www.who.int/publications/i/item/9789240073630",
    "who-sugars-2015": "https://www.who.int/publications/i/item/9789241549028",
    "who-waist": "https://www.who.int/publications/i/item/9789241501491"
  },
  "version": "2.0.1"
};
