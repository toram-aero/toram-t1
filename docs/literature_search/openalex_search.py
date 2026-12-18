#!/usr/bin/env python3
"""Complementary OpenAlex search for national reference configurations (paper Section 3, Table 2).

Executed on 18 December 2026; results in openalex_results_2026-12-18.csv (screened in ../literature_search_log.md).
Each query uses the OpenAlex works endpoint with the `search` parameter (title, abstract and indexed full text) and,
where given, the filter `authorships.countries:TR` (at least one author with an affiliation in Türkiye); at most 100
records per query, best match first. OpenAlex changes over time, so a rerun can return a different set.

Usage: python docs/literature_search/openalex_search.py [output.csv]
"""
import csv, json, sys, time, urllib.parse, urllib.request

TR = "authorships.countries:TR"
QUERIES = [
    ("O1", '"common research model"', TR),
    ("O2a", '"drag prediction workshop"', TR),
    ("O2b", '"high lift prediction workshop"', TR),
    ("O2c", '"DLR-F6"', TR),
    ("O2d", '"JAXA standard model"', TR),
    ("O2e", '"CHN-T1"', TR),
    ("O2f", '"DLR-F25"', TR),
    ("O3a", '"reference aircraft" aerodynamic transport', TR),
    ("O3b", '"benchmark configuration" aircraft aerodynamic', TR),
    ("O3c", '"generic transport" aircraft wind tunnel', TR),
    ("O4a", '"ortak araştırma modeli"', ""),
    ("O4b", '"referans uçak modeli"', ""),
    ("O5", '"reference configuration" "regional jet" aerodynamic', ""),
    ("O6", '"standard model" "single-aisle" aerodynamic', ""),
]


def run(query, flt):
    params = {"search": query, "per-page": "100",
              "select": "doi,title,publication_year,primary_location"}
    if flt:
        params["filter"] = flt
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)["results"]


def main(out="openalex_results_rerun.csv"):
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["query_id", "query", "filter", "year", "title", "venue", "doi"])
        for qid, q, flt in QUERIES:
            for rec in run(q, flt):
                src = ((rec.get("primary_location") or {}).get("source") or {}).get("display_name", "")
                doi = (rec.get("doi") or "").replace("https://doi.org/", "")
                w.writerow([qid, q, flt, rec.get("publication_year"), rec.get("title"), src, doi])
            time.sleep(1)


if __name__ == "__main__":
    main(*sys.argv[1:])
