# COBOL to Python Translation Patterns

Practical mappings from common COBOL constructs to idiomatic Python equivalents.

## Data Structures

| COBOL | Python |
|-------|--------|
| `01 REC. 05 FIELD PIC X(10).` | `@dataclass class Rec: field: str` |
| `PIC 9(5)` | `int` (validate range 0–99999) |
| `PIC 9(5)V99` | `Decimal` with 2-place quantization |
| `PIC X(n)` | `str` (fixed length — pad or truncate on write) |
| `OCCURS 10 TIMES` | `list` of length 10 |
| `REDEFINES` | Two attributes on same class, documented convention |

## Control Flow

| COBOL | Python |
|-------|--------|
| `IF x = 1 THEN ... END-IF` | `if x == 1: ...` |
| `EVALUATE x WHEN 1 ...` | `match x: case 1: ...` or if/elif |
| `PERFORM PARA-1` | function call to `para_1()` |
| `PERFORM PARA-1 THRU PARA-3` | sequential calls; BE CAREFUL about fall-through |
| `PERFORM UNTIL x > 10` | `while x <= 10:` |
| `PERFORM VARYING i FROM 1 BY 1 UNTIL i > 10` | `for i in range(1, 11):` |

## Arithmetic

COBOL: `COMPUTE TOTAL = PRICE * QUANTITY * (1 + TAX-RATE)`

Python:
```python
from decimal import Decimal
total = price * quantity * (Decimal('1') + tax_rate)
# Quantize to preserve COBOL's fixed decimal places:
total = total.quantize(Decimal('0.01'))
```

## File I/O

COBOL reads records from fixed-width files. A `FILE SECTION` record layout defines the byte positions of each field.

Python equivalent using `struct` or manual slicing:
```python
def parse_record(line: str) -> CustomerRecord:
    return CustomerRecord(
        cust_id=int(line[0:6]),
        cust_name=line[6:36].strip(),
        balance=Decimal(line[36:46]) / Decimal('100'),  # PIC 9(8)V99
    )
```

## Money Safety

NEVER use `float` for money. Always use `Decimal`:
```python
from decimal import Decimal, getcontext
getcontext().prec = 18  # Match mainframe precision

balance = Decimal('0.00')
payment = Decimal('123.45')
balance += payment  # exact, no rounding error
```
