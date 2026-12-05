* Part A, Task 3: VDD (and bitline precharge) from 1.1 V down to 0.6 V in 50 mV steps.
* Writes task3_sweep.txt (VDD, dv at 2 ns).
.include cell.sp
.control
let v_curr = 1.1
let v_step = 0.05
echo "VDD DV" > task3_sweep.txt
while v_curr >= 0.59
    alterparam VDD = $&v_curr
    alterparam VBL = $&v_curr
    reset
    tran 5p 4n uic
    let vdiff = v(blb) - v(bl)
    meas tran current_dv FIND vdiff AT=2.0n
    echo $&v_curr $&current_dv >> task3_sweep.txt
    let v_curr = v_curr - v_step
end
quit
.endc
.end
