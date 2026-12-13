; Sum the integers from 4 down to 1. RAM[0] holds the counter.
    SET 4
    ST 0
loop: LD 1
    ADD 0
    ST 1
    LD 0
    SUBI 1
    ST 0
    JNZ loop
    LD 1
    OUT
    HALT
