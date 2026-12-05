* Part A, Task 4: Task 1 repeated at 85 C. Writes task4.txt (dv at 2 ns).
.include cell.sp
.options temp=85
.control
tran 5p 4n uic
let vdiff = v(blb) - v(bl)
meas tran dv FIND vdiff AT=2.0n
meas tran qmax MAX v(q) FROM=1n TO=4n
echo "case dv_V qmax_V" > task4.txt
echo "t85 $&dv $&qmax" >> task4.txt
quit
.endc
.end
