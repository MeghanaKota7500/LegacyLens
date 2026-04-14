       IDENTIFICATION DIVISION.
       PROGRAM-ID. BILLCALC.
       AUTHOR. LEGACY-TEAM.
      
      * Calculates a telecom customer's monthly bill.
      * Reads customer usage from input file, applies plan
      * rates, adds taxes, and writes the final bill amount.
     

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT USAGE-FILE ASSIGN TO "USAGE.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT BILL-FILE ASSIGN TO "BILLS.DAT"
               ORGANIZATION IS LINE SEQUENTIAL.

       DATA DIVISION.
       FILE SECTION.
       FD  USAGE-FILE.
       01  USAGE-RECORD.
           05  CUST-ID            PIC 9(8).
           05  MINUTES-USED       PIC 9(5).
           05  DATA-MB-USED       PIC 9(7).
           05  PLAN-CODE          PIC X(4).

       FD  BILL-FILE.
       01  BILL-RECORD.
           05  OUT-CUST-ID        PIC 9(8).
           05  OUT-BASE-CHARGE    PIC 9(5)V99.
           05  OUT-OVERAGE        PIC 9(5)V99.
           05  OUT-TAX            PIC 9(5)V99.
           05  OUT-TOTAL          PIC 9(6)V99.

       WORKING-STORAGE SECTION.
       01  WS-EOF                 PIC X VALUE 'N'.
       01  WS-BASE-RATE           PIC 9(3)V99 VALUE 29.99.
       01  WS-PER-MIN-RATE        PIC 9(1)V9999 VALUE 0.0250.
       01  WS-FREE-MINUTES        PIC 9(4) VALUE 500.
       01  WS-TAX-RATE            PIC 9V9999 VALUE 0.0875.
       01  WS-OVERAGE-MIN         PIC 9(5)V99.
       01  WS-SUBTOTAL            PIC 9(6)V99.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           OPEN INPUT USAGE-FILE.
           OPEN OUTPUT BILL-FILE.
           PERFORM PROCESS-RECORDS UNTIL WS-EOF = 'Y'.
           CLOSE USAGE-FILE.
           CLOSE BILL-FILE.
           STOP RUN.

       PROCESS-RECORDS.
           READ USAGE-FILE
               AT END MOVE 'Y' TO WS-EOF
               NOT AT END PERFORM CALCULATE-BILL
           END-READ.

       CALCULATE-BILL.
           MOVE CUST-ID TO OUT-CUST-ID.
           MOVE WS-BASE-RATE TO OUT-BASE-CHARGE.

           IF MINUTES-USED > WS-FREE-MINUTES
               COMPUTE WS-OVERAGE-MIN =
                   (MINUTES-USED - WS-FREE-MINUTES) * WS-PER-MIN-RATE
               MOVE WS-OVERAGE-MIN TO OUT-OVERAGE
           ELSE
               MOVE 0 TO OUT-OVERAGE
           END-IF.

           COMPUTE WS-SUBTOTAL = OUT-BASE-CHARGE + OUT-OVERAGE.
           COMPUTE OUT-TAX = WS-SUBTOTAL * WS-TAX-RATE.
           COMPUTE OUT-TOTAL = WS-SUBTOTAL + OUT-TAX.

           WRITE BILL-RECORD.
