# Architecture

```mermaid
flowchart LR
    A[Attainable yield and gap, 17 crops] --> Y[Yield = attainable − gap]
    W[Published wheat yields] -. check .-> Y
    Y --> E[Examples: ten years of history, fertilizer]
    F[Fertilizer use] --> E
    E --> M[Boosted trees: log of the five-year ratio]
    M --> C[80% range from validation errors]
    C --> P[data.json for the page]
```

**A ratio, not a level.** The model predicts the log of the yield in five years divided by today's. Crops differ by a factor of 30 in tonnes per hectare, and a ratio lets one model serve all of them.

**Absolute error loss.** Yield series have shocks such as droughts and wars. Optimising the median error keeps a few of these from steering the whole model.

**Split by time.** Training, validation and test use separate starting years, in order. A random split would let the model learn from the future.

**Conformal range.** The range is the 80th percentile of validation errors, applied around every forecast. It needs no assumption about the shape of the errors, and the test checks that it holds.
