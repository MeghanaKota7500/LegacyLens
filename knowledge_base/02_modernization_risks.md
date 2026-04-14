# COBOL Modernization Risks

When translating COBOL to a modern language like Python, these are the traps that cause silent business-logic bugs. Every one of these has caused real production incidents in legacy modernization projects.

## 1. Decimal Precision Loss

COBOL uses fixed-point decimal arithmetic by default. `PIC 9(5)V99` is NOT a float — it's a precise decimal with exactly 2 fractional digits. Translating this to Python `float` introduces rounding errors that compound across millions of financial transactions.

**Fix**: use Python's `decimal.Decimal` class with an explicit precision context. Never use float for money or COBOL numeric fields.

## 2. GO TO and PERFORM THRU

COBOL allows unstructured control flow with `GO TO` and `PERFORM paragraph-1 THRU paragraph-5`, which executes all paragraphs in order. This maps poorly to structured Python. Converting these blindly to function calls can change execution order.

**Fix**: trace the full control flow by hand, then refactor into proper functions. Document the original paragraph ordering as a comment.

## 3. REDEFINES

`REDEFINES` lets the same memory region be interpreted as two different data layouts. For example, a field might be a date in one view and a numeric key in another. Python has no direct equivalent.

**Fix**: model this as two separate attributes on a class, with a clear convention for which interpretation is active.

## 4. EBCDIC vs ASCII

Mainframe COBOL runs on EBCDIC-encoded data. Sort orders differ from ASCII — digits come AFTER letters in EBCDIC but BEFORE letters in ASCII. If the code sorts records, the sort order will silently change after migration.

**Fix**: explicitly test sort-dependent logic. Consider using a custom comparator to preserve EBCDIC ordering where business logic depends on it.

## 5. Implicit Initialization

COBOL WORKING-STORAGE variables are implicitly initialized to spaces (for alphanumeric) or zeros (for numeric) at program start. Python variables are not. Forgetting to initialize in Python can cause UnboundLocalError or unexpected values.

**Fix**: explicitly initialize all translated variables at the top of the translated function.

## 6. COMP-3 Packed Decimal

`COMP-3` stores two decimal digits per byte. When reading raw data files, you must unpack these correctly. A naive byte-by-byte read produces garbage.

**Fix**: use a dedicated packed-decimal parser. Do not try to read COMP-3 fields as plain integers.

## 7. Fall-Through in PERFORM

A paragraph in COBOL will fall through to the next paragraph unless execution is explicitly stopped. This is the opposite of Python function behavior and is an extremely common source of translation bugs.

**Fix**: trace every paragraph's exit condition. Add explicit returns in translated Python.
