import { BioMathKit, type Inputs, type CalculatorId, type Calculation } from "@biomathkit/client";

const bio = new BioMathKit({ baseUrl: "http://127.0.0.1:8000" });
const inputs: Inputs<"bmi"> = { age_years: 35, height_cm: 175, weight_kg: 70 };
const bmi = await bio.calculate("bmi", inputs);
const value: number = bmi.result.bmi_kg_m2;
const units: string[] = bmi.evidence.references;
const [first, second] = await bio.batch([
  { calculator: "bmi", inputs },
  { calculator: "efsa-water", inputs: { age_years: 35, sex: "female", stage: "standard" } },
]);
if ("result" in first) {
  const number: number = first.result.bmi_kg_m2;
  // @ts-expect-error position one returns a BMI, never a water result
  first.result.total_water_ml_day;
}
if ("result" in second) {
  const ml: number = second.result.total_water_ml_day;
}
const list: Calculation[] = [{ calculator: "bmi", inputs }];
const items = await bio.batch(list);
const verified = await bio.verify({ calculator: "bmi", inputs, field: "bmi_kg_m2", reported_value: 22.86, decimals: 2 });
const matches: boolean = verified.result.matches;
// @ts-expect-error no unknown calculator names
const wrong: CalculatorId = "wrist-frame";
// @ts-expect-error no unsupported input fields
await bio.calculate("bmi", { age_years: 35, weight_kg: 70, height_inches: 69 });
// @ts-expect-error input type depends on the selected method
await bio.calculate("efsa-water", inputs);
// @ts-expect-error batch entries also depend on method
await bio.batch([{ calculator: "bmi", inputs }, { calculator: "efsa-water", inputs: { weight_kg: 78 } }]);
// @ts-expect-error results remain method-specific
bmi.result.total_water_ml_day;
// @ts-expect-error dynamic answer verification requires original inputs
await bio.verify({ calculator: "bmi", inputs: {}, reported_value: 45 });
// @ts-expect-error the API cannot replay an optimizer
await bio.verify({ calculator: "diet-optimization", inputs: {}, reported_value: 45 });
