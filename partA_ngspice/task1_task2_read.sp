* Part A, Tasks 1 and 2: read at 27 C with the handout access width (0.16u), then with 0.24u.
* Writes read_w016.csv, read_w024.csv (time v(bl) v(blb) v(q) v(qb)) and task1_task2.txt (measurements).
.include cell.sp
.control
set wr_singlescale
set wr_vecnames
echo "case dv_V qmax_V" > task1_task2.txt

tran 5p 4n uic
let vdiff = v(blb) - v(bl)
meas tran dv FIND vdiff AT=2.0n
meas tran qmax MAX v(q) FROM=1n TO=4n
wrdata read_w016.csv v(bl) v(blb) v(q) v(qb)
echo "w016 $&dv $&qmax" >> task1_task2.txt

alterparam WACC = 0.24u
reset
tran 5p 4n uic
let vdiff = v(blb) - v(bl)
meas tran dv FIND vdiff AT=2.0n
meas tran qmax MAX v(q) FROM=1n TO=4n
wrdata read_w024.csv v(bl) v(blb) v(q) v(qb)
echo "w024 $&dv $&qmax" >> task1_task2.txt
quit
.endc
.end
