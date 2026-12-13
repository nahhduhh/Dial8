SET 4       ; Four inputs to read
ST 0        ; Slot 0 holds how many inputs remain

loop:
IN          ; Read one number
ANDI 1      ; Get 1 for odd or 0 for even
ADD 1       ; Add the odd count saved in slot 1
ST 1        ; Save the updated count

LD 0        ; Load the number of inputs remaining
SUBI 1
ST 0
JNZ loop

LD 1        ; Load the final odd count
OUT
HALT