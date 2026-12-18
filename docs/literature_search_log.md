# Systematic search for national reference configurations (paper Section 3, Table 2)

Executed on 1 December 2026. Purpose: establish whether a **publicly available** reference transport-aircraft
configuration has been defined in Türkiye, and document the national user community of international benchmarks.

## Protocol

| Item | Value |
|---|---|
| Databases | TR Dizin (publication metadata), YÖK National Thesis Centre, DergiPark, Scopus |
| Not searched | Web of Science, Google Scholar (optional; high overlap with Scopus); complemented on 18 Dec 2026 by OpenAlex (below) |
| Languages | Turkish and English search strings |
| Inclusion | a defined, publicly documented reference geometry for transport-aircraft aerodynamics |
| Out of scope | confidential industrial models, internal reports |

## TR Dizin (search.trdizin.gov.tr, "Yayın", exact phrases)

TR Dizin indexes title, abstract and keywords only; papers citing a benchmark only in their reference list are not found.

| Search string | Hits | Relevant |
|---|---|---|
| "common research model" | 0 | — |
| "NASA CRM" | 0 | — |
| "DLR-F6" / "DLR-F4" / "DLR-F25" | 0 / 0 / 0 | — |
| "JAXA standard model" / "CHN-T1" | 0 / 0 | — |
| "ortak araştırma modeli" | 0 | — |
| "referans model" uçak / "standart model" rüzgar tüneli | 0 / 0 | — |
| "referans uçak" / "reference aircraft" | 1 / 1 | not relevant (runway design) |
| "yolcu uçağı" rüzgar tüneli | 0 | — |
| "kanat-gövde" transonik / "wing-body" transonic | 0 / 0 | — |
| "transport aircraft" CFD | 0 | — |
| "drag prediction workshop" / "high lift prediction" | 0 / 0 | — |
| "bölgesel jet" / "regional jet" | 2 / 2 | aircraft selection and emission studies; no reference model |
| "yolcu uçağı" HAD | 2 | not relevant |
| "transonik kanat" | 1 | airfoil optimisation with a genetic algorithm (2003) |
| control query: rüzgar tüneli | 85 | search works |

## YÖK National Thesis Centre (tez.yok.gov.tr)

| Search string | Hits | Theses found (thesis no.) |
|---|---|---|
| common research model | 5 | 1001616 (İTÜ, PhD 2026); 1003041 (Atılım, PhD 2026); 948945 (İTÜ, MSc 2025, DPW-7/8 cases); 947361 (İTÜ, PhD 2025); 881472 (İTÜ, MSc 2023) |
| drag prediction workshop | 2 | 948945; 181057 (ODTÜ, MSc 2006) |
| DLR-F6 | 3 | 866232 (İTÜ, MSc 2023); 742052 (Atılım, PhD 2022); 518018 (İTÜ, 2018) |
| high lift prediction workshop | 1 | 947361 |
| ortak araştırma modeli | 0 | — |
| referans uçak modeli | 0 | — |
| bölgesel yolcu uçağı | 2 | 353803 (İTÜ, MSc 2014, regional jet design optimisation); 815504 (Erciyes, 2023) |
| yolcu uçağı rüzgar tüneli | 0 | — |
| transport aircraft wind tunnel | 0 | — |

Nine distinct theses (2006–2026) use the CRM, DLR-F6 or workshop geometries (948945 and 947361 appear under several strings).

## DergiPark

The internal search engine does not honour exact phrases (more than 7000 unrelated hits for "common research model"
and "drag prediction workshop"); DergiPark could therefore not be searched systematically. Its journals are covered
through TR Dizin (metadata) and general web search (full text; e.g. Batan et al., 2024).

## Scopus (advanced search)

| # | Query | Hits | Findings |
|---|---|---|---|
| S1 | TITLE-ABS-KEY("common research model") AND AFFILCOUNTRY(Turkey) | 2 | HiLiftPW-4 and HiLiftPW-5 participation (İTÜ) |
| S2 | TITLE-ABS-KEY("drag prediction workshop" OR "high lift prediction workshop" OR "DLR-F6" OR "DLR-F4" OR "JAXA standard model" OR "CHN-T1" OR "NASA CRM" OR "DLR-F25") AND AFFILCOUNTRY(Turkey) | 7 | workshop participation (HiLiftPW-4/5, JSM, DPW); no Turkish reference model |
| S3 | TITLE-ABS-KEY(("reference aircraft" OR "research model" OR "standard model" OR "benchmark configuration" OR "generic transport") AND (aerodynamic* OR "wind tunnel" OR CFD) AND (transport OR airliner OR passenger OR "regional jet")) AND AFFILCOUNTRY(Turkey) | 3 | none is a Turkish reference model |
| S4 | REF("common research model" OR "drag prediction workshop" OR "DLR-F6" OR "high lift prediction workshop") AND AFFILCOUNTRY(Turkey) | 28 | 15 articles, 11 conference papers, 2 reviews |
| S5 (global) | TITLE-ABS-KEY(("standard model" OR "common research model" OR "reference configuration" OR "benchmark configuration") AND ("regional jet" OR "single-aisle" OR "narrow-body" OR "100-seat" OR "100-passenger") AND aerodynamic*) | 6 | no new open cruise model of the 100–130-seat class |

## OpenAlex (complementary search, 18 December 2026)

Open bibliographic index; covers most Scopus/Web of Science journals, DergiPark journals with DOIs and many Turkish
institutional repositories (AVESIS, İTÜ, METU). Works endpoint, `search` parameter (title, abstract, indexed full
text), at most 100 records per query; script `literature_search/openalex_search.py`, raw records
`literature_search/openalex_results_2026-12-18.csv`. Filter TR = at least one author affiliated in Türkiye.

| # | Query | Filter | Records | Findings |
|---|---|---|---|---|
| O1 | "common research model" | TR | 43 | HiLiftPW/DPW participation (HEMLAB, İTÜ), CRM wing-box structural studies, theses using benchmark wings; many full-text matches unrelated to aerodynamics |
| O2a–f | "drag prediction workshop", "high lift prediction workshop", "DLR-F6", "JAXA standard model", "CHN-T1", "DLR-F25" | TR | 12 / 8 / 10 / 3 / 0 / 0 | workshop participation and solver/turbulence-model theses using the benchmarks |
| O3a–c | "reference aircraft", "benchmark configuration", "generic transport" (with aerodynamic terms) | TR | 6 / 4 / 4 | design, flutter, flight-control and cost studies; no reference geometry |
| O4a–b | "ortak araştırma modeli", "referans uçak modeli" | — | 2 / 1 | not relevant |
| O5–O6 (global) | "reference configuration" "regional jet"; "standard model" "single-aisle" (with "aerodynamic") | — | 23 / 16 | CHN-T1 and CAE-AVM papers, design studies; no new open cruise model of the 100–130-seat class |

Screening: 132 records (118 distinct) screened by title; where the title left the question open, by abstract (e.g.
METU 2024 thesis "Aerodynamic and geometric optimization of a transport aircraft wing using design of experiments":
a wing optimisation study, no reference configuration defined). Result: no publicly available reference transport
configuration defined in Türkiye; the search adds further Turkish theses and papers that use the CRM, DLR-F6, JSM and
workshop cases.

## Result

No publicly available reference transport configuration defined in Türkiye was found. At least 28 Scopus documents
with Turkish affiliations and nine graduate theses rely on international benchmarks.
