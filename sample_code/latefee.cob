       IDENTIFICATION DIVISION.
       PROGRAM-ID. LATEFEE.
       AUTHOR. LEGACY-TEAM.
      
      * Applies a late fee to overdue customer accounts.
      * Late fee is 5% of balance, minimum $10, max $50.
      
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-BALANCE             PIC 9(6)V99 VALUE 0.
       01  WS-DAYS-LATE           PIC 9(3)    VALUE 0.
       01  WS-LATE-FEE            PIC 9(4)V99 VALUE 0.
       01  WS-FEE-RATE            PIC 9V9999  VALUE 0.0500.
       01  WS-MIN-FEE             PIC 9(3)V99 VALUE 10.00.
       01  WS-MAX-FEE             PIC 9(3)V99 VALUE 50.00.
       01  WS-GRACE-DAYS          PIC 9(2)    VALUE 5.

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           MOVE 247.50 TO WS-BALANCE.
           MOVE 12 TO WS-DAYS-LATE.
           PERFORM COMPUTE-FEE.
           DISPLAY "Late fee: " WS-LATE-FEE.
           STOP RUN.

       COMPUTE-FEE.
           IF WS-DAYS-LATE <= WS-GRACE-DAYS
               MOVE 0 TO WS-LATE-FEE
           ELSE
               COMPUTE WS-LATE-FEE = WS-BALANCE * WS-FEE-RATE
               IF WS-LATE-FEE < WS-MIN-FEE
                   MOVE WS-MIN-FEE TO WS-LATE-FEE
               END-IF
               IF WS-LATE-FEE > WS-MAX-FEE
                   MOVE WS-MAX-FEE TO WS-LATE-FEE
               END-IF
           END-IF.
