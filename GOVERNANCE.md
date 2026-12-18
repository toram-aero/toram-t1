# TORAM Aero governance (TORAM-T1)

This document collects the rules of the TORAM Aero programme that are summarised in the defining paper (Sections 1
and 9). It is itself a proposal and can be changed through the Request-for-Comments process below.

## Scope

TORAM-T1 is a starting point for a community-wide project. Institutions, universities, research teams, institutes and
the related industry are invited to take part and to propose any change, addition or removal concerning the
measurements, simulations, documentation and other elements of the programme. The aim is a comprehensive database
that serves the development plans of national aviation-industry projects. The benchmark cases, data formats and
deliverable templates are proposals and remain open to revision through the participation process.

## Versions

- Releases v0.x are public previews, open for comments; they are not frozen.
- After a Request-for-Comments (RFC) period, v1.0 will be frozen and never modified.
- Every release receives a DOI (Zenodo). Geometry versions and data-package versions are stated separately where they
  differ (for example, data package v0.3.2 with geometry v0.3.1).

## Request for Comments

- Proposals to change, add or remove any element (geometry, test cases, measurements, data formats, templates,
  documentation) are made by opening an issue in this repository.
- Proposals and their outcome are handled openly in the repository; accepted changes are recorded in `CHANGELOG.md`.

## Organisation

- The programme is founded and coordinated by Dr. Human Amiri until a steering committee exists.
- A steering committee will be formed when at least three organisations have joined in writing.
- No organisation is named as a partner without its agreement.

## Data and licences

- Geometry, data, figures and documents: CC BY 4.0 (`LICENSE-DATA.md`); code: MIT (`LICENSE`).
- Only public, non-confidential inputs are used.
- Participant results are published only with the participant's consent.
- Results are submitted with the CSV templates in `templates/` and a metadata file that records solver, turbulence
  model, grids and convergence.

## Roadmap (proposal)

1. RFC period on the public preview.
2. Opening comparison workshop (TAPW-0) on TC-0 to TC-2; TC-3 as the blind case.
3. Flow-through nacelle and pylon (WBNP) and, later, a high-lift configuration.
4. A wind-tunnel model tested in national facilities.
