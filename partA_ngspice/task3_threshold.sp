* Part A, Task 3 (extended): lower VDD in 10 mV steps until dv at 2 ns drops below the 25 mV
* sense-amplifier offset. Writes task3_threshold.txt (VDD, dv); plot.py interpolates the crossing.
.include cell.sp
.control
let v_curr = 1.10
let v_step = 0.01
echo "VDD DV" > task3_threshold.txt
while v_curr >= 0.05
    alterparam VDD = $&v_curr
    alterparam VBL = $&v_curr
    reset
    tran 5p 4n uic
    let vdiff = v(blb) - v(bl)
    meas tran current_dv FIND vdiff AT=2.0n
    echo $&v_curr $&current_dv >> task3_threshold.txt
    if current_dv < 0.025
        quit
    end
    let v_curr = v_curr - v_step
end
quit
.endc
.end
