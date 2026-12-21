# ASCII School experiment atlas

Use the [offline walkthrough](atlas.html) by saving the raw HTML file and opening it locally. Use the left and right arrows or the chapter menu. [Printable PDF](atlas.pdf)

The PCA standardizes depth, residual width, active expert count and total expert count on the 11 retained configurations. No performance outcome enters the projection. Directions can flip sign without changing distances. [Projection data](components.csv)

| Component | Explained | Depth | Width | Active experts | All experts |
| --- | ---: | ---: | ---: | ---: | ---: |
| PC1 | 34.3% | 0.239 | -0.654 | 0.239 | 0.676 |
| PC2 | 27.5% | -0.707 | -0.000 | 0.707 | 0.000 |
| PC3 | 21.1% | 0.653 | 0.367 | 0.653 | -0.107 |
| PC4 | 17.1% | -0.126 | 0.661 | -0.126 | 0.729 |

## 1. How big can a fast model be?

![How big can a fast model be?](page-01.png)

## 2. Eleven designs in four dimensions

![Eleven designs in four dimensions](page-02.png)

## 3. Which shapes are behind the points?

![Which shapes are behind the points?](page-03.png)

## 4. Change one design choice at a time

![Change one design choice at a time](page-04.png)

## 5. Six shapes in short training runs

![Six shapes in short training runs](page-05.png)

## 6. Learning continued after the early checks

![Learning continued after the early checks](page-06.png)

## 7. Smaller steps improved retention

![Smaller steps improved retention](page-07.png)

## 8. Does the model still learn new answers?

![Does the model still learn new answers?](page-08.png)

## 9. How many bits can we remove?

![How many bits can we remove?](page-09.png)

## 10. Equal totals can hide different errors

![Equal totals can hide different errors](page-10.png)

## 11. Which skills were sensitive to rounding?

![Which skills were sensitive to rounding?](page-11.png)

## 12. What lowers peak training memory?

![What lowers peak training memory?](page-12.png)

## 13. What helped the binary model recover?

![What helped the binary model recover?](page-13.png)

## 14. Which shapes should we test next?

![Which shapes should we test next?](page-14.png)

## 15. Do low-bit weights recover with practice?

![Do low-bit weights recover with practice?](page-15.png)

## Data and reproduction

[Geometry](../../MODEL-SIZE.md) · [Learning](../../ASCII-CEILING.md) · [Precision](../../ASCII-PRECISION.md) · [Rate tables](../rates/summary.csv) · [Phase receipts](../q4-study/three-seed-phases.csv)

Run `python -m sss_integration.ascii_atlas` from the SSS repository root with NumPy and Matplotlib installed. The output is self-contained.
