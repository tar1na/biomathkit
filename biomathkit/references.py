"""Stable reference identities. PubMed keys resolve to the original records."""

from .core import MANIFEST

SOURCES = {
    k: f"https://pubmed.ncbi.nlm.nih.gov/{pid}/"
    for k, pid in {
        "kouri-1995": 7496846,
        "bergman-2011": 21372804,
        "krakauer-2012": 22815707,
        "thomas-2013": 23519954,
        "boer-1984": 6496691,
        "valdez-1993": 8384168,
        "mosteller-1987": 3657876,
        "mifflin-1990": 2305711,
        "roza-1984": 6741850,
        "enright-1998": 9817683,
        "framingham-2008": 18212285,
        "tanaka-2001": 11153730,
        "qtc-comparison": 39009079,
        "matthews-1985": 3899825,
        "katz-2000": 10902785,
        "adag-2008": 18540046,
        "friedewald-1972": 4337382,
        "friedewald-accuracy": 23524048,
        "liu-2018": 30596641,
        "klemera-2006": 16318865,
        "searle-2008": 18826625,
        "findrisc-2003": 12610029,
        "metabolic-2009": 19805654,
        "abi-2012": 23159553,
        "ase-2017": 28385280,
        "hrv-1996": 8598068,
        "ashwell-2012": 22106927,
    }.items()
}
SOURCES.update(
    {
        "cdc-adult": "https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html",
        "who-waist": "https://www.who.int/publications/i/item/9789241501491",
        "navy-1984": "Hodgdon & Beckett, Naval Health Research Center reports 84-11 and 84-29 (1984), Siri density conversion",
        "devine-1974": "Devine BJ. Gentamicin therapy. Drug Intell Clin Pharm. 1974;8:650–655.",
        "who-2006": "https://www.who.int/tools/child-growth-standards/standards",
        "who-2007": "https://www.who.int/toolkits/growth-reference-data-for-5to19-years",
        "cdc-2022": "https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm",
        "aap-2017": "https://doi.org/10.1542/peds.2017-1904",
        "aha-2025": "https://www.heart.org/en/health-topics/high-blood-pressure/understanding-blood-pressure-readings",
        "dri-energy-2023": MANIFEST["dri.json"]["sources"][0].replace(
            "reference-values-vitamins", "equations-estimate-energy-requirement"
        ),
        "dri-tables": "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating/dietary-reference-intakes/tables.html",
        "atwater": "https://www.fao.org/4/y5022e/y5022e00.htm",
        "who-sugars-2015": "https://www.who.int/publications/i/item/9789241549028",
        "si": "https://www.amamanualofstyle.com/page/si-conversion-calculator",
        "salt": "https://pubchem.ncbi.nlm.nih.gov/compound/Sodium-Chloride",
        "pnn50": "https://physionet.org/physiotools/wag/pnnlis-1.htm",
        "ada-risk": "https://professional.diabetes.org/sites/dpro/files/2023-12/type_2_diabetes_risk_test.pdf",
        "findrisc-form": "https://media.idf.org/media/uploads/sites/2/2026/11/Finrisk-questionnaire.pdf",
        "findrisc-guidance": "https://diabetes.fi/lahteet-ja-kayttoohjeet-kansansairauksien-riskitesti/",
        "karvonen": "Karvonen MJ et al. The effects of training on heart rate. Ann Med Exp Biol Fenn 1957;35:307–315.",
    }
)
SOURCES.update(
    {
        "phenoage-coefficients": "https://doi.org/10.3389/fendo.2026.1995443",
        "lipid-ratios": "https://doi.org/10.2147/VHRM.S6269",
    }
)
SOURCES.update(
    {
        "acc-lipids-2026": "https://doi.org/10.1161/CIR.0000000000001423",
        "sampson-2020": "https://pubmed.ncbi.nlm.nih.gov/32101259/",
        "martin-2013": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4226221/#F2",
        "nice-ng246": "https://www.nice.org.uk/guidance/ng246/chapter/Identifying-and-assessing-overweight-obesity-and-central-adiposity",
        "fao-pal": "https://www.fao.org/4/Y5686e/y5686e07.htm",
        "who-fats-2023": "https://www.who.int/publications/i/item/9789240073630",
        "aspc-exercise": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9586849/",
    }
)

CDC_NOTICE = "Source: CDC/NCHS. The [2022 extended BMI data](https://www.cdc.gov/growthcharts/extended-bmi-data-files.htm) are freely available. Use of these data and links implies no endorsement by CDC, ATSDR, HHS or the U.S. Government."

SOURCES.update(
    {
        "usda-portion": "https://fdc.nal.usda.gov/Foundation_Foods_Documentation/",
        "fndds-2023": "https://www.ars.usda.gov/ARSUserFiles/80400530/pdf/fndds/2021_2023_At_A_Glance.pdf",
        "faorecipe": "https://www.fao.org/4/y4705e/y4705e23.htm",
        "usda-retention": "https://www.ars.usda.gov/northeast-area/beltsville-md-bhnrc/beltsville-human-nutrition-research-center/methods-and-application-of-food-composition-laboratory/mafcl-site-pages/nutrient-retention-factors/",
        "eu-1169": "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A02011R1169-20250401",
        "ods-folate": "https://ods.od.nih.gov/factsheets/Folate-HealthProfessional/",
        "ods-retinol": "https://ods.od.nih.gov/factsheets/VitaminA-HealthProfessional/",
        "ods-niacin": "https://ods.od.nih.gov/factsheets/Niacin-HealthProfessional/",
        "ods-vitd": "https://ods.od.nih.gov/factsheets/VitaminD-HealthProfessional/",
        "dri-assessment": "https://www.ncbi.nlm.nih.gov/books/NBK222891/",
        "nnr-fibre": "https://pub.norden.org/nord2023-003/dietary-fibre.html",
        "who-diet": "https://www.who.int/news-room/fact-sheets/detail/healthy-diet",
        "who-carb": "https://www.who.int/news/item/17-07-2023-who-updates-guidelines-on-fats-and-carbohydrates",
        "nnr-2023": "https://pub.norden.org/nord2023-003/recommendations.html",
        "efsa-protein": "https://doi.org/10.2903/j.efsa.2012.2557",
        "efsa-caffeine": "https://www.efsa.europa.eu/en/topics/topic/caffeine",
        "glycemic-load": "https://glycemicindex.com/2021/11/glycemic-load-and-diabetes/",
        "hei-2020": "https://epi.grants.cancer.gov/hei/hei-2020-table1.html",
        "hei-macro": "https://epi.grants.cancer.gov/hei/sas-code.html",
        "sri-2017": "https://doi.org/10.1038/s41598-017-03171-4",
        "sleep-variability": "https://doi.org/10.1093/sleep/zsab103",
        "who-activity": "https://www.who.int/publications/i/item/9789240015128",
        "cgm-consensus": "https://doi.org/10.2337/dci19-0028",
        "cost-diet": "https://pubmed.ncbi.nlm.nih.gov/32153808/",
        "linear-diet": "https://pubmed.ncbi.nlm.nih.gov/34870073/",
        "highs": "https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html",
    }
)
SOURCES.update(
    {
        "efsa-d": "https://doi.org/10.2903/j.efsa.2016.4547",
        "efsa-mg": "https://doi.org/10.2903/j.efsa.2015.4186",
        "efsa-ul": "https://www.efsa.europa.eu/sites/default/files/assets/UL_Summary_tables.pdf",
    }
)

_NHANES = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/"
SOURCES.update(
    {
        "cdc-chemistry": _NHANES + "2021/DataFiles/BIOPRO_L.htm",
        "cdc-lipids": _NHANES + "2007/DataFiles/TRIGLY_E.htm",
        "cdc-iron": _NHANES + "2017/DataFiles/FETIB_J.htm",
        "cdc-urine": _NHANES + "2021/DataFiles/ALB_CR_L.htm",
        "cdc-b": "https://www.cdc.gov/nutrition-report/media/pdfs/2026/06/Water-Soluble-B-Vitamins-508.pdf",
        "ngsp-ifcc": "https://ngsp.org/ifcc.asp",
        "mayo-si": "https://www.mayocliniclabs.com/order-tests/si-unit-conversion.html",
        "quest-si": "https://www.questdiagnostics.com/content/dam/corporate/restricted/documents/test-center/si_units/si_units.pdf",
        "ucum": "https://ucum.org/ucum",
        "fhir-lab": "https://www.hl7.org/fhir/us/core/StructureDefinition-us-core-observation-lab-definitions.html",
        "eas-lpa": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9639807/",
    }
)
SOURCES["nist-urea"] = "https://webbook.nist.gov/cgi/cbook.cgi?ID=C57136"

_GFR = "https://www.niddk.nih.gov/research-funding/research-programs/kidney-clinical-research-epidemiology/laboratory/glomerular-filtration-rate-equations/"
SOURCES.update(
    {
        "ckd-epi-2021": _GFR + "adults",
        "ckid-u25": _GFR + "children-adolescents-young-adults",
        "urine-acr": "https://www.niddk.nih.gov/health-information/professionals/clinical-tools-patient-management/kidney-disease/identify-manage-patients/evaluate-ckd/assess-urine-albumin",
        "proteins": "https://www.ncbi.nlm.nih.gov/books/NBK204/",
        "cbc-indices": "https://www.ncbi.nlm.nih.gov/books/NBK611292/table/ch3.tab29/",
        "differential": "https://www.medschool.lsuhsc.edu/pathology/docs/CBC%20Part%202%20-%20WBC%20Differential%20%26%20Morphology.pdf",
        "nlr": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5217256/",
        "interheart": "https://pubmed.ncbi.nlm.nih.gov/18640459/",
        "merck-anion": "https://www.merckmanuals.com/professional/nephrology/acid-base-regulation-and-disorders/acid-base-disorders",
        "ucsf-osm": "https://hospitalhandbook.ucsf.edu/appendix-formulas/appendix-formulas",
        "uw-fibrosis": "https://cdn.hepatitisc.uw.edu/pdf/evaluation-staging-monitoring/evaluation-staging/core-concept/all",
        "aasld-fib4": "https://www.aasld.org/liver-fellow-network/core-series/clinical-pearls/spare-me-jab-noninvasive-assessment-patients-masld",
        "gmi-2018": "https://doi.org/10.2337/dc18-1581",
        "gmi-consensus": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12532493/",
    }
)

SOURCES.update(
    {
        "variation": "https://pmc.ncbi.nlm.nih.gov/articles/PMC7694803/",
        "sample-cv": "https://itl.nist.gov/div898/software/dataplot/refman2/auxillar/coefvari.htm",
        "linregress": "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.linregress.html",
        "theil-sen": "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.theilslopes.html",
        "mad": "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.median_abs_deviation.html",
        "lab-limits": "https://medlineplus.gov/lab-tests/how-to-understand-your-lab-results/",
    }
)

SOURCES.update(
    {
        "ods-e": "https://ods.od.nih.gov/factsheets/vitaminE-consumer/",
        "efsa-re": "https://doi.org/10.2903/j.efsa.2015.4028",
        "ciaaw": "https://ciaaw.org/abridged-atomic-weights.htm",
        "pubchem-mgo": "https://pubchem.ncbi.nlm.nih.gov/compound/14792",
        "pubchem-caco3": "https://pubchem.ncbi.nlm.nih.gov/compound/10112",
        "pubchem-ferrous": "https://pubchem.ncbi.nlm.nih.gov/compound/62662",
        "ods-k": "https://ods.od.nih.gov/factsheets/Potassium-HealthProfessional/",
        "nist-energy": "https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8",
    }
)

SOURCES.update(
    {
        "decimal-rounding": "https://docs.python.org/3/library/decimal.html#rounding-modes",
        "fhir-r4": "https://hl7.org/fhir/R4/observation.html",
        "loinc-license": "https://loinc.org/kb/license",
    }
)

SOURCES.update(
    {
        "map-estimate": "https://pubmed.ncbi.nlm.nih.gov/30855814/",
        "nice-hbpm": "https://www.nice.org.uk/guidance/ng136/chapter/recommendations#diagnosing-hypertension",
        "acog-dating": "https://pubmed.ncbi.nlm.nih.gov/28426621/",
        "nhs-dating": "https://www.nhs.uk/pregnancy/finding-out/due-date-calculator/",
        "nhs-cycle": "https://www.nhs.uk/conditions/periods/period-problems/",
        "dating-limit": "https://pubmed.ncbi.nlm.nih.gov/33079400/",
        "sleep-efficiency": "https://pubmed.ncbi.nlm.nih.gov/26194727/",
        "social-jetlag": "https://pubmed.ncbi.nlm.nih.gov/16687322/",
        "jetlag-definition": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8707256/",
        "sleep-age": "https://www.cdc.gov/sleep/about/index.html",
        "rockport": "https://pubmed.ncbi.nlm.nih.gov/3600239/",
        "rockport-relative": "https://pmc.ncbi.nlm.nih.gov/articles/PMC4563314/",
        "brzycki": "https://doi.org/10.1080/07303084.1993.10606684",
        "bench-validation": "https://pubmed.ncbi.nlm.nih.gov/7500624/",
        "sweat-rate": "https://pmc.ncbi.nlm.nih.gov/articles/PMC5634236/",
        "met-energy": "https://pubmed.ncbi.nlm.nih.gov/15831804/",
        "ioc-ea": "https://doi.org/10.1136/bjsports-2023-106994",
        "body-components": "https://pubmed.ncbi.nlm.nih.gov/993850/",
        "fena": "https://pubmed.ncbi.nlm.nih.gov/35545442/",
        "figge": "https://pubmed.ncbi.nlm.nih.gov/9824071/",
        "delta-gap": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3562975/",
        "anion-limits": "https://pubmed.ncbi.nlm.nih.gov/17699401/",
        "hillier": "https://pubmed.ncbi.nlm.nih.gov/10225241/",
        "rautaharju": "https://pubmed.ncbi.nlm.nih.gov/30260244/",
        "hard-chd": "https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/hard-coronary-heart-disease-10-year-risk/",
        "cha2ds2-vasc": "https://pubmed.ncbi.nlm.nih.gov/19762550/",
        "has-bled": "https://pubmed.ncbi.nlm.nih.gov/20299623/",
        "esc-af-2024": "https://doi.org/10.1093/eurheartj/ehae176",
        "acc-af-2023": "https://doi.org/10.1161/CIR.0000000000001193",
        "espen-adjusted": "https://www.espen.org/images/files/ESPEN-Fact-Sheets/ESPEN-Fact-Sheet-Nutritional-risk-OMM.pdf",
        "nkf-bsa": "https://www.kidney.org/professionals/kdoqi/cockcroft-gault-equation-estimating-creatinine-clearance",
    }
)
SOURCES.update(
    {
        "delta-ratio": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12242095/",
        "af-criteria": "https://pmc.ncbi.nlm.nih.gov/articles/PMC11104284/",
    }
)
SOURCES.update(
    {
        "cunningham-1991": "https://doi.org/10.1093/ajcn/54.6.963",
        "iraki-ree": "https://pubmed.ncbi.nlm.nih.gov/34931931/",
        "athlete-ree-review": "https://pubmed.ncbi.nlm.nih.gov/37632665/",
        "ace-ree-example": "https://www.acefitness.org/certifiednewsarticle/2882/resting-metabolic-rate-best-ways-to-measure-it-and-raise-it-too/",
        "efsa-water-2010": "https://doi.org/10.2903/j.efsa.2010.1459",
        "nnr-water-2023": "https://pub.norden.org/nord2023-003/fluid-and-water-balance.html",
        "zhou-water": "https://doi.org/10.1186/s12884-019-2301-z",
        "framingham-tables": "https://www.framinghamheartstudy.org/fhs-for-researchers/fhs-risk-functions/cardiovascular-disease-10-year-risk/",
        "marma-2009": "https://doi.org/10.1161/CIRCULATIONAHA.108.835470",
        "framingham-calibration": "https://pubmed.ncbi.nlm.nih.gov/37424687/",
        "heart-age-review": "https://pubmed.ncbi.nlm.nih.gov/34738908/",
    }
)
