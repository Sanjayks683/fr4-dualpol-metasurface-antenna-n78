# Template execution contract

Reference: `C:/Users/Slegion/Downloads/Course project templet_BECE305L.docx`
SHA-256: `0668d3cd91a133ad8ee6a0285710c7d3e0fed5bf49ac6182feefe1cec2cdf4ab`
Inspected native Word 16 render: `template.pdf`, `template_render/page-1.png` through `page-10.png`. One source section, ten rendered pages.

## Authoritative page and type system

- A4 portrait: 11909 by 16834 twips. Margins: top/bottom/right 1440 twips, left 2160 twips. Header/footer distances 720 twips. Single column.
- Effective template typography is direct Times New Roman formatting, not the unused blue Calibri/Cambria Heading style defaults. Body 12 pt, justified, 1.5 lines; chapter titles 16 pt bold centred; subheadings 14 pt bold left; front-matter headings 14 pt bold centred. Course name 14 pt, code 13 pt, cover title 16 pt. References 12 pt.
- Cover order: project title; course-project label, course and code; three students/registration numbers; guide block; school/institution; original VIT logo; November 2026. Preserve course code ECE305L as printed in the reference. Personal names, registration numbers, signatures, guide name and signing date remain blank. Academic year 2026–2027 and institution remain.
- Front matter order: Declaration, Certificate, Abstract, Table of Contents, lists of figures and tables. The source TOC names lists even though their bodies are missing; add real populated lists.
- Main order: Introduction, Literature Review, Design and Analysis, Results and Discussion, then the user's requested SDG and complex engineering problem chapters, Conclusion and Future Scope, References. Fix the template's erroneous subsection numbering under Chapter 4.
- Tables: black/light-grey header treatment, readable Times New Roman, actual fixed grid and repeating heading row; source table as pattern. Figures inline with caption directly below. Keep captions/figures together and avoid placeholder-only pages.

## Slots and allowed structural expansion

- `word/document.xml` body children 0–7: cover slots; preserve original image relationship and drawing from paragraph 7. Remove student example identities and guide identity.
- Children 9–21: declaration/certificate/abstract slots; replace sample project title, personal identifiers, and unrelated dual-band sample technical content. Preserve front-matter roles, alignment and font sizes. No red text, strikeout or yellow placeholders in completed technical content.
- Children 23–43: contents slot; replace manual dots/fake page numbers with a Word-updated TOC and real field-linked lists. Add the requested chapters before conclusion.
- Children 45–84: chapter, subsection, body, equation, table and reference patterns. Clone these roles to accommodate the actual final antenna and evidence; remove empty spacer paragraphs and unrelated 5.2 GHz/DGS examples. Figures and tables derive from released data, not template example values.
- All technical text will read as connected engineering prose, progressing from the problem to choices, evidence and limitations. No invented measurements, certifications, patent grant, fabricated signatures or completed hardware claims.

## Intentional user-requested or necessary deviations

- Add a restrained black double-line page border on all pages.
- Add front-matter Roman and restarted Arabic body page numbers; this requires a second section with the same page geometry. Cover number is hidden.
- Add real SDG and complex engineering attributes chapters and contents entries before conclusion.
- Reduce excessive spacer paragraphs, keep natural content flow, and use compact table/caption spacing while preserving body 12 pt/1.5 lines. Table text may use 11 pt for readable multi-column comparison data; no arbitrary shrinking of body text.
- Turn the template's effective heading roles into accessible Word styles with matching black Times New Roman typography. Any TOC additions follow these roles.

## Package preservation and verification

Preserve the original `word/media/image1.emf`, `word/theme/theme1.xml`, custom XML parts and the source file itself. Styles, document, numbering (new real bullets only), settings, new footer parts, new image relationships and core metadata may change to implement the report. Record a package part hash inventory before authoring and verify preserve-only parts afterward. Strip personal author metadata in the output.

Microsoft Word is installed and is the pagination/field-update/PDF-export authority. The managed `render_docx.py` rasterizer is run through `render_word_export.py` with Word's exported PDF, avoiding a LibreOffice rewrite. Inspect every rendered final page, verify contents/list page fields, section geometry, all figure/table labels, personal blanks, border, no placeholder technical text, and the unchanged reference SHA-256.

## Follow-up formatting request

The user requested LaTeX-style formula and symbol formatting and centred content within the border. Display and inline mathematics now use editable native Office Math. Side margins are balanced at 1.25 inches each, preserving the original content width; the page border remains symmetric. The body remains justified, while equations, figures, tables, chapter titles and front matter are centred as appropriate.

## Follow-up formatting request

The user requested LaTeX-style formula and symbol formatting and centred content within the border. Display and inline mathematics now use editable native Office Math. Side margins are balanced at 1.25 inches each, preserving the original content width; the page border remains symmetric. The body remains justified, while equations, figures, tables, chapter titles and front matter are centred as appropriate.
