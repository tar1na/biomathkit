// Server-side example. Keep the token out of browser bundles.
export async function calculateBMI(
  baseURL: string, key: string, age_years: number, height_cm: number, weight_kg: number,
): Promise<{ bmi_kg_m2: number; category: string }> {
  const url = new URL("v1/calculate/bmi", baseURL.replace(/\/?$/, "/"))
  if (url.protocol !== "https:" && !["localhost", "127.0.0.1"].includes(url.hostname))
    throw new Error("Shared endpoints require HTTPS")
  const response = await fetch(url, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ age_years, height_cm, weight_kg }),
    redirect: "error", cache: "no-store", signal: AbortSignal.timeout(15000),
  })
  if (!response.ok) throw new Error(`BioMathKit returned HTTP ${response.status}`)
  return (await response.json()).result
}
