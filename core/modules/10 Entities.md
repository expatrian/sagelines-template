# Entities

- Module: G10
- Concern: How the environment's organization register defines the governed organizations, their tags, types, names, holders and filing names, group labels, roots and scope boundaries
- Applies to: organization
- Set: Sagelines
- Last changed: 2026-11-24-R44
- Depends on: G00, G12, G13

## Scope

This module defines how the environment registers the organizations the set applies to and their canonical identities. The register itself lives in Environment.md (G00-33). How those identities are used in filenames is in G13; which organization a record belongs to is in G12.

## Organization register

**G10-01** The environment's organization register lists every governed organization with its tag, type (G00-42), name, jurisdiction, holder, role and exact filing name. The name is the organization's legal name, or its established name where it has no legal name. The jurisdiction is the one the organization is registered in, left blank where it is registered in none. The holder is the person or governed organization that issues, owns and is bound by what the organization does, recorded where the organization has no legal personality and left blank otherwise. Those are the governed organizations of the set. Role records the organization's relationship to a filing group defined under G10-02. Enter None when no group role applies, or Unconfirmed when the relationship is unknown. Filing names are filename conventions, not instructions to change the legal names printed inside documents. Tags are short, unique and stable; a controller and its subsidiary may share a stem with -c and -s suffixes.

**G10-02** Group labels defined in the environment denote groups of governed organizations, stating which organizations each includes and excludes. Group labels are not additional legal entities.

**G10-03** Excluded organizations, which the environment lists and which are not governed organizations, are outside the set's implementation scope. Records held by a governed organization concerning an excluded organization remain that organization's records.

## Organization roots

**G10-04** Organization roots use TAG - Full Name, the name the register records (G10-01), in its verified spelling. Roots.md records the Drive account of each root (ENV-09), including an organization root held in another organization's account (G00-45).

## Use and change of filing names

**G10-05** Use the filing names in G10-01 for new or materially corrected filenames. Preserve readable historical variants, including those the environment lists; do not expand a short filing name to the full legal name in existing filenames merely for consistency.

**G10-06** Changing a canonical filing name requires an explicit owner decision and an environment revision (G00-35).

## Conformance checks

Use of filing names is checked under G13-29; organization attribution under G12-23.
