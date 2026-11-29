# Brand Assets

- Module: G18
- Concern: The reusable brand assets in 05 Brand: its subfolders, the brand archive, brand asset filenames and the brand vocabulary
- Applies to: organization
- Set: Sagelines
- Last changed: 2026-11-24-R32
- Depends on: G00, G01, G10, G11, G13, G16

## Scope

This module governs 05 Brand (G11-02): the subfolders it holds, how retired brand material is archived, how brand files are named and the vocabulary their names use. The vocabulary is core/schemas/Brand Vocabulary.csv, and tools/check_brand.py checks a listing against G18-01, G18-02 and G18-04 to G18-09. The retention class of brand assets is set in G16-02.

## Folders

**G18-01** 05 Brand holds only these four subfolders, each created when first needed, and no loose files:

- Logos: one subfolder per asset type of the brand vocabulary (G18-05): Logo, Wordmark and Brandmark. They hold the files directly; orientation, colour, colour mode and size are carried by the filename (G18-04), not by deeper folders.
- Guidelines: the brand manual and palette files directly, and font files under Guidelines/Typography/Font Family, kept as the font publisher delivered them.
- Materials: one subfolder per item type, named in the plural form of the brand vocabulary, such as Business Cards, Email Signatures, Social Media, Certificates, Letterhead, Brochures, Presentations or Banners. They hold the files directly.
- Source: editable masters and designer packages that span more than one of the other three, such as a combined source file or a delivered archive.

**G18-02** Classify an asset by what it depicts, not by its file format: a logo's editable file stays with the logo in Logos/Logo, and a business card's source file stays in Materials/Business Cards. Brand material is organized under G18-01 whatever structure it was delivered in.

## Archive

**G18-03** Brand material no longer in use, including superseded designs, earlier brand identities and superseded designer packages, goes to 99 Archive/05 Brand, in one subfolder per retired design or package named for it and, where known, its period, for example 99 Archive/05 Brand/Logo 2020 (Example Studio). Archived brand files keep their names (G13-12).

## Filenames

**G18-04** Files in 05 Brand are reusable brand assets, not business records, and are named in this pattern instead of the general pattern (G13-05): Brand - Asset - Qualifiers - Colour - Rendition (Annotation).ext. Parts are separated by ' - ', appear in this order, and are omitted when they add nothing. Brand is the name shown on the logo, as recorded for each organization in the environment; it is not the filing name of G10-01.

**G18-05** Asset, Qualifiers and Colour take their terms from core/schemas/Brand Vocabulary.csv. An organization may add brand-specific values for qualifiers and colours, such as named brand colours or a designer's variant labels, only by recording them in its root guide (G01-02). Terms are written as the vocabulary spells them; synonyms such as Logomark, Symbol, Icon, FullColor or Original are replaced by the vocabulary term.

**G18-06** Rendition identifies the exported form. For a raster image it is the pixel size as width x height, for example 1080x1080, preceded by the colour mode when the delivery distinguishes colour modes, for example CMYK 1817x1655. For a vector, print or layout file it is the colour mode, RGB or CMYK; a print file's paper size is a qualifier (G18-05) and so comes before it, for example A4 - CMYK. SVG files and files whose colour mode is not stated take no colour mode. Relative size labels such as Small, Medium, S-size, @2x or export suffixes such as -100 are not renditions and are not used.

**G18-07** Language versions use the annotation of G13-21, for example (Language - ES). Brand assets carry no date, except a delivered designer package or archive, which ends with its delivery date (G13-06). A redesign is identified by a version qualifier such as V2, never by Old or New; the design it replaces goes to the brand archive (G18-03).

**G18-08** Files from a third-party publisher, such as font files, font licences and their readme files, keep the publisher's names (G13-01) and are not renamed under G18-04.

**G18-09** Correct designer artefacts in brand filenames: empty leading fields such as '-_', export counters such as -17, duplicate markers such as (1), underscores used as separators, and non-English colour-mode codes such as RVB.

## Conformance checks

**G18-10** Verify the 05 Brand subfolders against G18-01 and G18-02, the brand archive against G18-03, and brand asset names against G18-04 to G18-09, including the vocabulary and the stated pixel sizes. Unchanged legacy names are not findings (G13-14).
