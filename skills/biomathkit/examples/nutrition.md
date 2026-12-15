# Keep a missing fiber value visible

> I ate 150 g of food A, labeled 160 kcal and 4 g fiber per 100 g, plus 50 g of food B. My portion of B had 60 kcal and no fiber entry. How much energy and fiber did I eat?

Food A uses a per-100-g label. Food B already gives the consumed amount. Leave its unreported fiber field absent. If the user needs a complete total, ask how much fiber the 50 g portion of B contained.

## Synthetic MCP request

This call uses grouped mode. For full mode use `meal_nutrients` as the tool name and omit `method`.

```json
{
  "name": "calculate_food_and_recipes",
  "arguments": {
    "method": "meal_nutrients",
    "inputs": {
      "items": [
        {
          "id": "a",
          "weight_g": 150,
          "basis": "per_100g",
          "nutrients": {
            "energy_kcal": 160,
            "fiber_g": 4
          }
        },
        {
          "id": "b",
          "weight_g": 50,
          "basis": "consumed",
          "nutrients": {
            "energy_kcal": 60
          }
        }
      ]
    }
  }
}
```

For the CLI, send only the object at `arguments.inputs` to `biomathkit calculate meal-nutrients --stdin`.

## BioMathKit 2.0.1 response

```json
{
  "calculator": "meal-nutrients",
  "method": "edible-meal",
  "method_version": "1.0.0",
  "result": {
    "amounts": {
      "energy_kcal": 300.0,
      "fiber_g": null
    },
    "combined": {},
    "known": {
      "energy_kcal": 300.0,
      "fiber_g": 6.0
    },
    "coverage": {
      "energy_kcal": 1.0,
      "fiber_g": 0.75
    },
    "weight_g": 200.0
  },
  "warnings": [
    "Some nutrient contributions are unknown. Treat known amounts as subtotals and check coverage."
  ],
  "notes": [],
  "evidence": {
    "type": "arithmetic",
    "references": [
      "usda-portion",
      "faorecipe"
    ],
    "datasets": {}
  },
  "quality": {
    "complete": false,
    "missing_inputs": [
      "b/fiber_g"
    ],
    "estimated_inputs": []
  }
}
```

## Explanation

The two portions supply **300.0 kcal**. The meal’s fiber total is **unknown**. Food A accounts for the known **6.0 g**. The coverage of 0.75 means that 75% of the meal’s weight has a reported fiber value. It says nothing about what fraction of the meal’s fiber was reported.
