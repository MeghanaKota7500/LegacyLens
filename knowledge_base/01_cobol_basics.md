# COBOL Program Structure

COBOL programs are organized into four DIVISIONS, always in this order:

1. **IDENTIFICATION DIVISION** — metadata about the program (name, author, date). No executable code.

2. **ENVIRONMENT DIVISION** — hardware and file configuration. Declares external files and maps them to physical devices.

3. **DATA DIVISION** — all data declarations. Split into sections:
   - FILE SECTION: record layouts for files declared in ENVIRONMENT DIVISION
   - WORKING-STORAGE SECTION: variables that persist for the whole program run
   - LINKAGE SECTION: parameters passed in from a calling program

4. **PROCEDURE DIVISION** — the actual executable logic. Organized into paragraphs and sections that are invoked via PERFORM statements.

## Level Numbers

In the DATA DIVISION, every field has a level number. The rules are:
- **01** — top-level record
- **02–49** — subfields, nested hierarchically
- **66** — RENAMES (alternate grouping of existing fields)
- **77** — standalone elementary item (rarely used in modern code)
- **88** — condition name (a named boolean based on a parent field's value)

A record like:
```
01 CUSTOMER-RECORD.
   05 CUST-ID    PIC 9(6).
   05 CUST-NAME  PIC X(30).
```
means CUSTOMER-RECORD is a group item containing two elementary items.

## PIC Clauses

PIC (PICTURE) clauses describe the shape and type of a field:
- `PIC X(30)` — 30 characters of text
- `PIC 9(5)` — 5-digit unsigned integer
- `PIC 9(5)V99` — 5 digits, implied decimal, 2 digits after
- `PIC S9(5)` — signed 5-digit integer
- `PIC 9(5) COMP-3` — packed decimal (compressed binary-coded decimal)
