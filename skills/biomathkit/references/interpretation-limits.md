# Interpretation limits

Separate the source measurements, calculator output and explanation. Label a calculated estimate as an estimate. A match with a reported value can show that a method reproduces it. That alone cannot identify the original equation or establish measurement accuracy.

A reference percentile describes a comparison with a particular population and edition. A screening score or threshold does not establish a diagnosis. Do not infer a trend from one observation or a cause from a time series. Describe limitations relevant to this result, including short recordings and missing contributions.

Keep medical decisions outside the calculation. When someone asks what a result means for their diagnosis or treatment, explain the method’s scope and direct individual interpretation to a qualified clinician. BioMathKit is research and educational software without independent clinical validation.

## Check the value that reaches the user

In [benchmark question 48](https://github.com/tar1na/biomathkit/blob/v2.0.1/benchmarks/calculations/results.md#q48--laboratory), the tool returned a divisor of 7.0. A model reported 6.9. Tool execution succeeded and the final answer was wrong. Prefer direct rendering of the returned object. If a client displays only prose, compare each stated number and unit against the corresponding field before sending it.
