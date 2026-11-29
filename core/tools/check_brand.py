#!/usr/bin/env python3
"""Check 05 Brand files against G18-01, G18-02 and G18-04 to G18-09, including qualifier and colour terms
against the vocabulary and the root guide's extra terms (G18-05), and bare language annotations (G13-21); the brand archive (G18-03) is not checked.

Usage: python3 check_brand.py <Brand Vocabulary.csv> <listing.csv> <brands.csv>
listing.csv columns: company,path,name,is_folder,width,height
  path is relative to the company's 05 Brand folder (for example Logos/Logo/x.png);
  width and height are the pixel size Drive reports for raster images, or empty.
  Optional unchanged_legacy=1 marks a verified, readable historical name left unchanged
  (G13-14, G18-10). Blank, 0 or omitted uses all naming checks. Optional asset_type
  gives the vocabulary asset identified from the file. Supply it for placement when
  an unchanged name has no recognizable asset field.
brands.csv columns: company,brand,extra_terms
  extra_terms lists guide extensions separated by ';'. Optional extra_qualifiers and
  extra_colours columns distinguish their roles when checking field order.
Prints one finding per line: company, path, rule, message. Exit status 1 when there are findings.
"""
import csv, re, sys
from datetime import date

RASTER = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'tif', 'tiff', 'bmp'}
FONT_EXTENSIONS = {'ttf', 'otf', 'ttc', 'otc', 'woff', 'woff2', 'eot'}
SVG = {'svg', 'svgz'}
VECTOR_PRINT_LAYOUT = {'ai', 'eps', 'pdf', 'indd', 'idml', 'cdr'}
CATEGORIES = {'Logos', 'Guidelines', 'Materials', 'Source'}
JUNK = [(r'^-_', 'empty leading field', 'G18-09'), (r'(?<!\d)-\d{1,3}$', 'export counter', 'G18-09'), (r'\(\d+\)', 'duplicate marker', 'G18-09'),
        (r'_', 'underscore separator', 'G18-09'), (r'\bRVB\b', 'RVB colour-mode code', 'G18-09'), (r'@\dx', 'density suffix', 'G18-06'),
        (r'\b(Small|Medium|Large|S-size|M-size|L-size)\b', 'relative size label', 'G18-06')]


PERSON_ASSETS = {'Business Card', 'Email Signature', 'Certificate'}  # the Person Name qualifier
RENDITION = re.compile(r'^((RGB|CMYK)( \d+x\d+)?|\d+x\d+)$')


# These vocabulary entries list alternatives. Every other literal is one whole term.
ALTERNATIVES = {
    'Logo Wordmark Brandmark': ('Logo', 'Wordmark', 'Brandmark'),
    'Instagram WhatsApp LinkedIn Facebook X YouTube Email Web':
        ('Instagram', 'WhatsApp', 'LinkedIn', 'Facebook', 'X', 'YouTube', 'Email', 'Web'),
    'Front Back': ('Front', 'Back'),
    'A4 Letter': ('A4', 'Letter'),
    'Black Outline White Outline': ('Black Outline', 'White Outline'),
}


def csv_rows(path):
    with open(path, encoding='utf-8', newline='') as stream:
        yield from csv.DictReader(stream)


def vocab(path):
    """Assets with their folders, and the Qualifier and Colour terms with their patterns (G18-05)."""
    assets = {}
    terms = {'Qualifier': set(), 'Colour': set()}
    patterns = {'Qualifier': [], 'Colour': []}
    for r in csv_rows(path):
        part, term = r['part'], r['term']
        if part == 'Asset':
            assets[term] = r['folder']
        elif part in terms:
            if term == 'V1 V2 ...':
                patterns[part].append(r'V\d+')
            elif term == 'Class A Class B ...':
                patterns[part].append(r'Class [A-Z]')
            elif term == '01 02 ...':
                patterns[part].append(r'\d{2}')
            elif term == 'On Colour':
                patterns[part].append(r'On .+')
            elif term not in ('Person Name', 'Brand colour names'):
                terms[part].update(ALTERNATIVES.get(term, (term,)))
    return assets, terms, patterns


def term_set(value):
    return {t.strip() for t in (value or '').split(';') if t.strip()}


def check(vocab_csv, listing_csv, brands_csv):
    assets, terms, patterns = vocab(vocab_csv)
    material_folders = {folder for folder in assets.values() if folder.startswith('Materials/')}
    brands = {r['company']: r for r in csv_rows(brands_csv)}
    out = []
    for r in csv_rows(listing_csv):
        co, path, name = r['company'], r['path'], r['name']
        parts = path.split('/')
        if r['is_folder'] == '1':
            if len(parts) == 1 and name not in CATEGORIES:
                out.append((co, path, 'G18-01', 'folder outside the four categories'))
            elif len(parts) == 2 and parts[0] == 'Logos' and name not in ('Logo', 'Wordmark', 'Brandmark'):
                out.append((co, path, 'G18-01', 'Logos subfolder is not an asset type'))
            elif len(parts) == 2 and parts[0] == 'Materials' and path not in material_folders:
                out.append((co, path, 'G18-01', 'Materials subfolder is not a vocabulary destination'))
            elif len(parts) >= 3 and parts[0] in ('Logos', 'Materials'):
                out.append((co, path, 'G18-01', 'deeper folder under Logos or Materials'))
            continue
        if len(parts) == 1:
            out.append((co, path, 'G18-01', 'loose file at the top of 05 Brand'))
            continue
        ext = name.rsplit('.', 1)[1].lower() if '.' in name else ''
        typography = parts[:2] == ['Guidelines', 'Typography']
        if ext in FONT_EXTENSIONS:
            if not typography or len(parts) < 4 or not parts[2]:
                out.append((co, path, 'G18-01', 'font belongs under Guidelines/Typography/Font Family'))
            continue
        stem = name[:-(len(ext) + 1)] if ext else name
        spec = brands.get(co, {})
        brand = spec.get('brand', '')
        typed = {'Qualifier': term_set(spec.get('extra_qualifiers')), 'Colour': term_set(spec.get('extra_colours'))}
        extra = term_set(spec.get('extra_terms')) | typed['Qualifier'] | typed['Colour']
        # A Brand Package ends with its delivery date (G18-07, G13-18).
        date_field = ''
        if stem.startswith(brand + ' - Brand Package '):
            package_end = re.search(r' - \d{4}-\d{2}-\d{2}$', stem)
            if package_end:
                date_field = package_end.group()
        body = stem.removesuffix(date_field)
        bare_codes = []
        while annotation := re.search(r' \(([^()]+)\)$', body):
            if body.rsplit(' - ', 1)[-1] in extra:
                break  # a registered qualifier can itself contain parentheses
            label = annotation[1]
            # AI is the explicit provenance annotation in G13-19.
            if label != 'AI' and re.fullmatch(r'[A-Za-z]{2,3}(?:-[A-Za-z]{4})?(?:-[A-Za-z]{2}|-[0-9]{3})?', label):
                bare_codes.append(label)
            body = body[:annotation.start()]
        stem_core = body + date_field
        fields = [f.strip() for f in stem_core.split(' - ')]
        named_asset = fields[1] if len(fields) > 1 else ''
        classified_asset = (r.get('asset_type') or '').strip()
        legacy = r.get('unchanged_legacy') == '1'
        if typography and not classified_asset and named_asset not in assets:
            continue  # publisher's font licences and readme files keep their names
        asset = classified_asset or named_asset
        if asset in assets:
            destination = assets[asset]
            parent = '/'.join(parts[:-1])
            if destination and parent != destination and not (destination == 'Source' and parent.startswith('Source/')):
                out.append((co, path, 'G18-02', f'asset {asset} belongs in {destination}'))
        elif legacy or classified_asset:
            out.append((co, path, 'G18-02', 'supply a vocabulary asset_type to verify placement'))
        if legacy:
            continue  # G18-10 exempts the unchanged name only
        for code in reversed(bare_codes):
            out.append((co, path, 'G18-07', f'ambiguous bare annotation ({code}); identify a language or translation explicitly (G13-21)'))
        if any(re.search(r'[()]', field) and field != brand and field not in extra for field in fields):
            out.append((co, path, 'G18-04', 'misplaced or malformed annotation'))
        if fields[0] != brand:
            out.append((co, path, 'G18-04', f'brand field is not "{brand}"'))
        if named_asset not in assets:
            out.append((co, path, 'G18-05', 'asset field missing or not in the vocabulary'))
        elif classified_asset in assets and named_asset != classified_asset:
            out.append((co, path, 'G18-05', f'asset field differs from classified asset {classified_asset}'))
        for pat, msg, rule in JUNK:
            if re.search(pat, stem):
                out.append((co, path, rule, msg))
        if fields[1:2] == ['Brand Package']:
            if not date_field:
                out.append((co, path, 'G18-07', 'brand package without delivery date'))
            else:
                try:
                    date.fromisoformat(date_field.removeprefix(' - '))
                except ValueError:
                    out.append((co, path, 'G18-07', 'invalid brand package delivery date'))
        middle = fields[2:-1] if date_field else fields[2:]
        if any(field in ('Old', 'New') for field in middle):
            out.append((co, path, 'G18-07', 'Old or New label'))
        rendition = middle.pop() if middle and RENDITION.fullmatch(middle[-1]) else ''
        if ext in SVG and rendition:
            out.append((co, path, 'G18-06', 'SVG takes no colour mode or pixel rendition'))
        elif ext in RASTER:
            w, h = r.get('width'), r.get('height')
            pixels = rendition.split()[-1] if rendition else ''
            if not re.fullmatch(r'\d+x\d+', pixels):
                out.append((co, path, 'G18-06', 'raster rendition requires its pixel size'))
            elif w and h and pixels != f'{w}x{h}':
                out.append((co, path, 'G18-06', f'rendition should end with {w}x{h}'))
        elif ext in VECTOR_PRINT_LAYOUT and rendition and rendition not in ('RGB', 'CMYK'):
            out.append((co, path, 'G18-06', 'vector, print or layout rendition takes only a stated colour mode'))

        colour_seen = False
        allow_person = len(fields) > 1 and fields[1] in PERSON_ASSETS
        for field in middle:
            if RENDITION.fullmatch(field):
                out.append((co, path, 'G18-04', 'rendition must follow all qualifiers and colours'))
                continue
            roles = {part for part in terms if field in terms[part] or field in typed[part]
                     or any(re.fullmatch(p, field) for p in patterns[part])}
            if not roles:
                if field in extra:
                    continue  # an untyped guide extension may occupy either position
                if allow_person:
                    roles = {'Qualifier'}
                    allow_person = False
                else:
                    out.append((co, path, 'G18-05', f'qualifier or colour "{field}" not in the vocabulary or the root guide'))
            if roles == {'Colour'}:
                colour_seen = True
            elif roles == {'Qualifier'} and colour_seen:
                out.append((co, path, 'G18-04', f'qualifier "{field}" must precede colour'))
    return out


if __name__ == '__main__':
    findings = check(*sys.argv[1:4])
    for f in findings:
        print(' | '.join(f))
    print(f'{len(findings)} findings')
    sys.exit(1 if findings else 0)
