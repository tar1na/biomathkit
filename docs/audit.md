# Food, diary and planning inputs

BioMathKit calculates from measurements you supply. A food name cannot establish a composition, serving weight or glycemic index. Record those inputs alongside the result. The library stores no diary and contacts no food service.

## Portions and meals

Use `GET /v2/nutrients`, `biomathkit nutrients` or the [unit catalog](nutrients.md) to choose canonical keys. All masses are edible amounts unless the input explicitly asks for purchased weight. Weigh a liquid or provide its density.

```python
from biomathkit import calculate

items = [
    dict(id="first", weight_g=150, basis="per_100g", nutrients={"energy_kcal": 160, "fiber_g": 4}),
    dict(id="second", weight_g=50, basis="consumed", nutrients={"energy_kcal": 60}, estimated=True),
]
answer = calculate("meal-nutrients", items=items)
assert answer["result"]["amounts"] == {"energy_kcal": 300, "fiber_g": None}
assert answer["result"]["known"]["fiber_g"] == 6
assert answer["result"]["coverage"]["fiber_g"] == 0.75
assert answer["quality"]["missing_inputs"] == ["second/fiber_g"]
```

A measured zero counts as reported. Use null or omit a nutrient to indicate an unknown value. Supply `keys` to check a fixed set even if no portion contains a value. Without this list, totals cover the union of reported keys. `quality.complete` describes completeness within that scope. `estimated_inputs` records estimates explicitly flagged by the caller. Neither indicator measures predictive accuracy.

Combined values keep EPA plus DHA and the nine essential amino acids separate from their individual components. Never add a subtotal to its own constituents. Available carbohydrate, total carbohydrate, added sugar, free sugar and total sugar are different measurements.

## Cooking

Weigh the edible ingredients before cooking and the finished dish after cooking. Include added water, oils and other ingredients. Enter measured additions separately. For a matching USDA process use a four-digit [retention code](retention.md) instead of custom fractions. Use fractions for the nutrients retained after discarding cooking liquid or fat. Match each fraction to a documented preparation and food, such as a [USDA retention factor](https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/methods-and-application-of-food-composition-laboratory/mafcl-site-pages/nutrient-retention-factors/).

```python
from biomathkit import calculate

dish = calculate(
    "recipe-nutrients",
    cooked_g=250,
    servings=2,
    items=[
        dict(
            id="base",
            weight_g=300,
            basis="per_100g",
            preparation="raw",
            nutrients={"vitamin_c_mg": 40},
            retention={"vitamin_c_mg": 0.75},
        ),
        dict(
            id="finish",
            weight_g=10,
            basis="consumed",
            preparation="as_served",
            nutrients={"vitamin_c_mg": 2},
        ),
    ],
)
assert dish["result"]["per_serving"]["vitamin_c_mg"] == 46
```

These synthetic inputs illustrate the arithmetic. An absent retention fraction leaves the affected cooked total unknown. An as-served ingredient has already been adjusted. The recipe’s weight and coverage fields refer to its inputs. The final weight determines the per-100 g concentration.

## Assessment

Use [recorded intake and exposure](api/assessment.md) for individual reference comparisons. The US/Canada profile uses the verified local DRI table. The adult EFSA profile covers magnesium and vitamin D. The latter uses vitamin D equivalents and assumes minimal skin synthesis. Keep naturally occurring, fortified and supplemental quantities separate. For the EFSA magnesium limit, report applicable readily dissociable salts or magnesium oxide from added sources, including water. Use the same daily unit throughout.

Use dietary folate equivalents, retinol activity equivalents or niacin equivalents for intake comparisons. For upper limits use synthetic folic acid, preformed retinol or added niacin respectively. For US/Canada vitamin E the upper limit applies to supplemental forms. Magnesium has a distinct US/Canada supplemental limit. A null upper limit conveys no assurance of safety. A mean below an adequate intake does not establish a deficiency.

## Diary and sleep

Use [lifestyle methods](api/lifestyle.md) for chronological observations. Every timestamp includes an offset or Z. Use a named IANA zone for circular clock statistics. Duration calculations operate in elapsed UTC time, including across daylight-saving changes. The sleep regularity score compares states exactly 24 elapsed hours apart. Include ? epochs during gaps and report the paired duration alongside the score.

For glucose measurements, each reading represents time until the next sample or exclusive window end, capped at the supplied maximum interval. Percentages use observed time. The nonpregnancy glucose bands are descriptive. A short series can test the computation but cannot support clinical interpretation.

## Optimization

Install the optimization extra with `python -m pip install ".[optimization]"`. Candidate amounts refer to 100 edible grams. Supply the numeric values for every nutrient constrained by the model. Include energy explicitly when it matters. Each objective uses a single consistent currency or gram deviation unit. The input application determines exclusions, ingredient suitability, allergies, and appropriate constraints.

```python
from biomathkit import calculate

foods = [
    dict(id="a", cost_per_100g=1, max_g=300, nutrients={"energy_kcal": 100, "protein_g": 10}),
    dict(id="b", cost_per_100g=2.5, max_g=300, nutrients={"energy_kcal": 200, "protein_g": 10}),
]
result = calculate(
    "diet-optimization",
    candidates=foods,
    limits={"energy_kcal": {"minimum": 300, "maximum": 400}, "protein_g": {"minimum": 25}},
)["result"]
assert result["status"] == "optimal"
assert result["cost"] == 3
```

This small synthetic problem tests a solver. A cost minimum says nothing about dietary suitability beyond the supplied bounds. Daily quantity bounds apply across meals, availability and budget apply to the entire horizon. `min_items` constrains variety in each meal and `max_meals` caps appearances per candidate. An infeasible problem returns no allocation. Check status before reading totals.

See [the full solver contracts](api/optimization.md) and [verification results](verification.md).
