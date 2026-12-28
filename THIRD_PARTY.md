# Reference data and dependencies

Copyright © 2026 Teemu Arina. The [AGPL-3.0-only licence](LICENSE) covers BioMathKit code except for the separately licensed Node.js SDK in `packages/client`. The [MIT licence](https://github.com/tar1na/biomathkit/blob/main/packages/client/LICENSE) covers that SDK and its generated TypeScript declarations. The engine, server and reference data keep their existing terms. Teemu Arina confirmed control of the original code and selected these licences. Third-party material retains its own terms. BioMathKit is research software without independent scientific review or clinical validation.

**Source: CDC/NCHS.** The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government.

## Publication review ledger

See [release-review.json](release-review.json) for the version, decisions and outstanding checks. This review distinguishes using a published equation from copying a source publication or database. [US Copyright Office guidance](https://www.copyright.gov/help/faq/faq-protect.html) and the [EU Database Directive](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A31996L0009) illustrate why the scope matters. A pending decision means the basis for this distribution needs review. These automated decisions apply only to the material actually shipped. They do not represent legal advice, independent scientific approval, permission from the publishers or a grant for downstream use of additional datasets.

### Calculators added in 3.1.0

The [evidence review](docs/legacy-methods.md) identifies the sources for the Cunningham equation, EFSA total water values and Framingham cardiovascular risk transformation. The release includes original implementations, numerical parameters and test cases. The optional [risk comparison](scripts/verify_heart_age.py) reads the published coefficients at verification time. No source articles, third-party calculators or additional reference files are bundled.

### Reference tables

The [dataset manifest](biomathkit/datasets/manifest.json) lists expected hashes and sources for all thirteen normalized files. The bundled references are cdc.json and retention.json. The other eleven references are optional local inputs. Users must establish their own rights for retrieval, use and any redistribution.

| Source | What ships | Review as of 2026-12-12 |
|---|---|---|
| USDA retention | Numeric fractions and preparation labels for nutrient retention and recipe calculations. Empty entries are omitted. | [USDA Release 6, 2007](https://catalog.data.gov/dataset/usda-table-of-nutrient-retention-factors-release-6-2007), CC0. [Source text](https://www.ars.usda.gov/ARSUserFiles/80400535/Data/retn/retn06.txt). [Conversion script](scripts/retention.py). |
| WHO 2006 and 2007 | Import code only. Nine LMS files remain external | The pinned [anthro](https://github.com/WorldHealthOrganization/anthro/blob/b776d8a12b1c97369c748b561159fd2ec4f4db58/DESCRIPTION) and [anthroplus](https://github.com/WorldHealthOrganization/anthroplus/blob/7cfcdb39026e9a55de55732bc3cf14c82261bcf7/DESCRIPTION) packages specify GPL-3 and GPL version 3 or later respectively. For use beyond this code, consult [WHO policy](https://www.who.int/about/policies/publishing/copyright). |
| CDC/NCHS | 438 sex and age rows with unchanged LMS and sigma values from the [2022 CSV](https://www.cdc.gov/growthcharts/data/extended-bmi/bmi-age-2022.csv) | [NCHS](https://www.cdc.gov/nchs/products/citations.htm) states a public domain default with identified exceptions. No contrary notice found for these coefficients. The [agency reuse guidance](https://www.cdc.gov/other/agencymaterials.html) specifies attribution, free access, disclaimers and international caveats. Retain the notice above. The review relies on the published terms for these unchanged numeric fields only. Local law may differ. |
| AAP | Import code only. The optional file contains 336 systolic and diastolic pairs from [Flynn et al.](https://doi.org/10.1542/peds.2017-1904), tables 4 and 5, ages 1–12, seven height columns, P90 and P95 | [pedbp 2.1.0](https://github.com/cran/pedbp/blob/0f52b99d1a25ae41fd4bc0dbdb560db641d0f107/DESCRIPTION) specifies GPL-2. Confirm underlying table rights with [AAP permissions](https://publications.aap.org/journals/pages/faq) before redistribution. |
| Health Canada | Import code only. The optional file contains [dietary reference values](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html) for vitamins, elements and macronutrients. Undefined entries omitted. | [Canada's terms](https://www.canada.ca/en/transparency/terms.html) generally require permission for commercial redistribution of protected material. The extract is excluded. The code implements the mathematical energy equations independently. |

The GPL texts in [licenses](licenses) document upstream package terms. No R package code is included.

### Equations, thresholds and scoring instruments

- The [Framingham Heart Study policy](https://www.framinghamheartstudy.org/fhs-for-researchers/policies-and-procedures/framingham-risk-score-policy/) permits public use of the calculators without a licence fee. The study does not endorse BioMathKit. The workbook stays outside the distribution.
- [Johns Hopkins](https://www.hopkinsmedicine.org/news/newsroom/news-releases/2023/06/martinhopkins-method-to-calculate-ldl-or-bad-cholesterol-outperforms-other-equations-study-shows) reports abandonment of the Martin–Hopkins patent application. Its [2026 statement](https://www.hopkinsmedicine.org/news/newsroom/news-releases/2026/07/machine-learning-method-enables-easier-and-wider-use-of-martin-hopkins-equation-to-accurately-assess-ldl-cholesterol-risk) explicitly describes the equations as unrestricted. The standard equation uses 174 numerical divisors below 400 mg/dL from [Martin et al., Figure 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4226221/#F2). Only numeric parameters necessary for computation are used. The article, figure, publisher software and workbook are excluded.
- The [ADA terms](https://professional.diabetes.org/disclaimer/terms-use) restrict reproduction of protected documents. Use the [official ADA test](https://professional.diabetes.org/sites/dpro/files/2023-12/type_2_diabetes_risk_test.pdf) to determine weight points. The package excludes the form, chart, graphics, explanatory prose and logos.
- The [Finnish Diabetes Association](https://diabetes.fi/lahteet-ja-kayttoohjeet-kansansairauksien-riskitesti/) describes FINDRISC eligibility and score bands. The [eight-item form hosted by IDF](https://media.idf.org/media/uploads/sites/2/2026/11/Finrisk-questionnaire.pdf) credits Jaakko Tuomilehto and Jaana Lindström. No general right to reprint or translate the questionnaire was established.
- The screening implementations rely on the distinction between mathematical methods and their expression described by [WIPO](https://www.wipo.int/en/web/copyright/faq-copyright). They implement arithmetic using independently written code and field descriptions. They provide no copies or translations of the forms and confer no rights to use third-party content or branding. No publisher endorsement or express software licence is claimed.
- The [NICE UK licence](https://www.nice.org.uk/reusing-our-content/nice-uk-open-content-licence) has geographic limits. BioMathKit independently compares a ratio with numeric boundaries, with age and BMI eligibility checks. It cites [NG246](https://www.nice.org.uk/guidance/ng246) without copying guidance text, charts, recommendation structure or pathways. Home blood pressure averaging follows the measurement protocol in [NG136](https://www.nice.org.uk/guidance/ng136/chapter/recommendations#diagnosing-hypertension). Seek [permission](https://www.nice.org.uk/reusing-our-content) for reuse of NICE content.

### Reproduce the comparisons

Use a private input directory. Save the nine original WHO text files by filename, the CDC file as `cdc.csv`, the pedbp data as `bp.rda` and Health Canada's three pages as `vitamins.html`, `elements.html` and `macronutrients.html`. Use the URLs in the manifest. Add [the equation page](https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables/equations-estimate-energy-requirement.html) as `eer.html`, [the Framingham workbook](https://www.framinghamheartstudy.org/files/2017/08/gencardio_lipids.xls) as `framingham.xls` and [the AnthroPlus comparison](https://raw.githubusercontent.com/WorldHealthOrganization/anthroplus/7cfcdb39026e9a55de55732bc3cf14c82261bcf7/data-raw/survey_who2007_z.csv) as `check.csv`.

```sh
uv run --locked --with pyreadr --with pandas --with xlrd python -m scripts.review_sources DIRECTORY --rebuild
uv run --locked python -m scripts.compare_growth DIRECTORY/check.csv
```

The first command runs [the importer](scripts/import_tables.py) in a temporary directory, checks the twelve growth, blood pressure and dietary files against the manifest and checks CDC percentiles, estimated energy requirements and Framingham risk. The second compares WHO growth z-scores. Keep downloaded inputs private. These checks cover selected results. No independent scientific validation is claimed.

## Software and artwork

Dependencies are locked in uv.lock. Release CI requires a software bill of materials for each container architecture. Interactive API documentation uses Swagger UI and ReDoc from their default CDNs. The static catalog has no CDN dependency. Only the approved BioMathKit Crescent artwork is included. Design studies and third-party project artwork are excluded.

## Nutrition and longitudinal verification inputs

Food composition, food identity, prices, portions, yield, retention and GI values come from the caller. No general food database is shipped. The [verification program](scripts/verify_food.py) downloads public inputs only on explicit invocation and checks each digest. Keep verification files outside the distribution.

- [USDA Food Surveys Research Group](https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/food-surveys-research-group/docs/fndds-download-databases/), FNDDS 2021–2023. Only independent numerical comparisons are distributed.
- [Thames et al., Nutrition5k, CVPR 2021](https://github.com/google-research-datasets/Nutrition5k), CC BY 4.0. Verification derives aggregate errors from the test split and ingredient-level metadata.
- [National Cancer Institute](https://epi.grants.cancer.gov/hei/hei-2020-table1.html), HEI-2020 and HEI-Toddlers-2020. Original implementations of the mathematical rules. The NCI macro is used to check numerical thresholds locally.
- [Sleep regularity example](https://github.com/dpwindred/sleepreg). Only aggregate counts and a computed result are recorded.
- [SciPy](https://scipy.org/) supplies the optional mathematical solver. The wheel declares a dependency. See the [milp documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) for HiGHS status semantics.

The dietary comparisons cite the relevant EFSA, Nordic, WHO and US/Canada source editions. See the [method bibliography](docs/references.md) for calculation-specific citations. No source organization endorses this project.

### Distribution check for version 2

The [USDA catalog record](https://catalog.data.gov/dataset/usda-table-of-nutrient-retention-factors-release-6-2007) identifies Release 6 under CC0. The normalized file contains 6,994 populated nutrient fractions for 270 preparation codes. Its digest and sources are recorded in the dataset manifest. The source and package inventories were checked against this scope on 2026-12-13. Dietary scoring, sleep statistics and optimization use independently written code. The [NCI reuse guidance](https://www.cancer.gov/policies/copyright-reuse) applies separately to its published materials. No upstream scoring software or study observations are included.

## Laboratory methods in 2.5

The conversion catalog contains independently encoded numerical rules with source links in [the laboratory guide](docs/laboratory.md). The optional verification script reads CDC/NCHS NHANES public-use files for 2007–08, 2017–18 and August 2021–August 2023. It reports aggregate comparisons. No survey records, full laboratory tables, LOINC terminology database or biological variation database are distributed.

The FHIR adapter processes a caller-supplied LOINC identifier on a laboratory observation. The synthetic creatinine observation uses a code documented by [Regenstrief](https://loinc.org/2160-0). The caller must supply its local verified binding and comply with the applicable [LOINC license](https://loinc.org/kb/license). The adapter supports a limited numeric message shape and makes no claim of FHIR certification.


## Preventive benchmark data

[Wellness edition 3](benchmarks/preventive/DATA.md) uses public CDC/NCHS and USDA data and published summary tables. Its daily tracker summaries adapt Robert Furberg, Julia Brinton, Michael Keating and Alexa Ortiz, [Crowd-sourced Fitbit datasets 03.12.2016–05.12.2016](https://doi.org/10.5281/zenodo.53894), 2016, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Records were deduplicated, selected and aggregated into rounded sleep and step statistics. Retain the source attribution with these data. Raw source files are excluded.
