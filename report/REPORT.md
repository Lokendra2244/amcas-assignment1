<h1 class="bg-orange">AMCAS Assignment 1: Simulating Memory — Devices to Systems</h1>
**<span style="color:rgb(0, 176, 240)"><b>Priyesh Shukla | IIIT Hyderabad | Monsoon 2026  </b></span>

**Submitted By:** Lokendra Singh Kanawat  
**Roll No.:** 2025702008

---

## <u>Part A — 6T SRAM Cell Analysis Using ngspice</u>

### <u>Objective</u>
The objective of this part is to study the behaviour of a 6T SRAM cell at the circuit level using ngspice. The analysis focuses on read stability, bitline sensing margin, transistor sizing, supply-voltage scaling, and temperature dependence.

The experiments investigate:
1. Baseline read operation at 27°C.
2. Read disturb as the cell transistor width is increased.
3. The minimum supply voltage required to maintain a useful read signal.
4. The effect of temperature on the bitline differential.

### <u>Task 1 — Baseline Read Operation</u>
The baseline 6T SRAM cell was simulated with:
* **Technology:** 45 nm
* **Supply voltage:** 1.1 V
* **Temperature:** 27°C
* **Cell transistor width:** 0.16 $\mu$m
* **Wordline pulse width:** 2 ns

The bitline differential was calculated as:
$$\Delta V_{BL} = |V(BL) - V(BLB)|$$

The measured differential was:
$$\Delta V_{BL} = 729.86\text{ mV}$$

The reference value discussed in Lecture 1 was approximately 69 mV. The measured value is therefore substantially larger than the reference sensing margin.

It is important to distinguish the bitline sensing differential from cell stability. A large bitline differential is desirable during a read because it provides the sense amplifier with a strong signal. It does not indicate that the SRAM cell is unstable.

Cell stability is instead determined by the behaviour of the internal storage nodes $Q$ and $Q_B$. In the baseline simulation, the stored state was preserved after the read operation.

**Result:** The baseline cell produces a strong read signal of approximately 730 mV while maintaining its stored state.

---

### <u>Task 2 — Read Disturb and Transistor Sizing</u>
The effect of increasing the transistor width was investigated by comparing the baseline width of 0.16 $\mu$m with a larger width of 0.24 $\mu$m. The important quantity for evaluating read disturb is the voltage excursion of the internal storage node $Q$ during the read operation.

#### Baseline: W = 0.16 $\mu$m
For the baseline transistor width, the internal node $Q$ rises to approximately:
$$V(Q)_{\text{peak}} \approx 205\text{ mV}$$

The node subsequently returns to its original value after the read operation. Therefore:
* A noticeable read disturb is present.
* The cell does not flip its stored state.
* The disturbance is temporary.
* The cell remains functionally stable.

#### Increased Width: W = 0.24 $\mu$m
For the larger transistor width:
$$V(Q)_{\text{peak}} = 271.2\text{ mV}$$

The larger transistor produces a substantially greater voltage excursion at the storage node. This demonstrates that transistor sizing has a direct impact on read stability. Increasing the transistor strength can improve current drive and potentially improve sensing, but it also increases the disturbance imposed on the internal storage node during a read.

At 27°C, the 0.24 $\mu$m cell still does not experience a destructive read because $Q$ and $Q_B$ do not cross sufficiently to cause a state reversal.

#### Comparison

| Parameter | W = 0.16 $\mu$m | W = 0.24 $\mu$m |
| :--- | :--- | :--- |
| **Peak Q during read** | $\approx 205\text{ mV}$ | $271.2\text{ mV}$ |
| **Read disturb** | Moderate | Higher |
| **State flip** | No | No |
| **Stability** | Good | Degraded but functional |

#### Read-Disturb Plots
![Figure 1a: Baseline read disturb](figs/task2_plot.png)![Figure 1b: Increased-width read disturb](figs/task2_plot_0.24u.png)  

The comparison clearly shows that increasing transistor width increases the read disturbance at the internal storage node.

---

### Task 3 — Supply Voltage Sweep
The supply voltage was swept from 1.1 V down to 0.6 V in 50 mV steps. The resulting bitline differential decreased monotonically as the supply voltage was reduced.

The minimum value in the required sweep was $\Delta V_{BL}(0.60\text{ V}) = 143.94\text{ mV}$. The target minimum sensing differential was approximately 25 mV. Therefore, the SRAM cell remains comfortably above the required sensing threshold throughout the specified 0.6–1.1 V range.

#### Extended Sweep
To determine the actual point at which the differential falls below 25 mV, the supply voltage was extended below 0.6 V. The relevant results were:

| $V_{DD}$ | $\Delta V_{BL}$ |
| :--- | :--- |
| 0.45 V | 25.7346 mV |
| 0.44 V | 21.7920 mV |

The threshold therefore lies between 0.44 V and 0.45 V. Using linear interpolation:
$$V_{DD,\text{threshold}} \approx 0.44 + \frac{25 - 21.7920}{25.7346 - 21.7920} (0.45 - 0.44)$$

Which gives:
$$V_{DD,\text{threshold}} \approx 0.448\text{ V}$$

Thus, the cell maintains more than 25 mV of bitline differential down to approximately 0.448 V. The required operating range therefore has a substantial voltage margin.

![Figure 2: Bitline differential versus supply voltage.](figs/task3_sweep_plot.png)  ![Figure 3: Effect of temperature on the SRAM read differential.](figs/task4_temp_plot.png)


---

### Task 4 — Temperature Dependence
The baseline cell was simulated at 85°C to evaluate the impact of temperature on read sensing.
* At 27°C: $\Delta V_{BL,27^\circ\text{C}} = 729.86\text{ mV}$
* At 85°C: $\Delta V_{BL,85^\circ\text{C}} = 582.12\text{ mV}$

The absolute reduction is:
$$\Delta V_{\text{loss}} = 729.86 - 582.12 = 147.74\text{ mV}$$

The relative reduction is:
$$\text{Reduction} = \frac{147.74}{729.86} \times 100 \approx 20.24\%$$

The higher temperature reduces the available bitline sensing margin. This is consistent with the expected degradation of transistor electrical characteristics at elevated temperature. However, the resulting differential of 582.12 mV is still substantially greater than the 25 mV minimum sensing target. Therefore, the cell remains well within the required sensing margin at 85°C.

---

### Part A Summary

| Experiment | Main Result | Interpretation |
| :--- | :--- | :--- |
| **Baseline read** | $\Delta V_{BL} = 729.86\text{ mV}$ | Strong sensing signal |
| **W = 0.16 $\mu$m** | $Q_{\text{peak}} \approx 205\text{ mV}$ | Stable read |
| **W = 0.24 $\mu$m** | $Q_{\text{peak}} = 271.2\text{ mV}$ | Larger read disturb, but no state flip |
| **$V_{DD}$ = 0.60 V** | $\Delta V_{BL} = 143.94\text{ mV}$ | Well above 25 mV target |
| **Extended sweep** | Threshold $\approx 0.448\text{ V}$ | Considerable supply margin |
| **85°C** | $\Delta V_{BL} = 582.12\text{ mV}$ | $\approx 20.24\%$ reduction, but still safe |

The SRAM simulations demonstrate the trade-off between read performance and stability. Increasing transistor strength increases read disturb, while reducing supply voltage and increasing temperature both reduce the available sensing margin.

---

## Part B — SRAM Cache Analysis Using CACTI

### Objective
The objective of this part is to evaluate the performance, energy, and physical characteristics of an SRAM cache using CACTI.

The baseline cache configuration is:
* **Capacity:** 2 MB
* **Technology:** 45 nm
* **Associativity:** 8-way
* **Cache-line size:** 64 B
* **Banks:** 4
* **Ports:** 1 read/write
* **Temperature:** 350 K
* **Optimization target:** $\text{ED}^2$

---

### Task 1 — Baseline 2 MB SRAM Cache
The baseline CACTI simulation produced the following results:
* **Access time:** 2.90184 ns
* **Dynamic read energy:** 792.885 pJ
* **Leakage power:** 562.632 mW
* **Total area:** 11.474 $\text{mm}^2$

The cache therefore provides a sub-3 ns access time while occupying approximately 11.47 $\text{mm}^2$.

---

### Task 2 — Cache Capacity Sweep
The cache capacity was varied while keeping the other parameters constant.

| Capacity | Access Time |
| :--- | :--- |
| 256 kB | 2.41714 ns |
| 512 kB | 2.48451 ns |
| 1 MB | 2.63376 ns |
| 2 MB | 2.90184 ns |
| 4 MB | 3.53084 ns |
| 8 MB | 4.47269 ns |
| 16 MB | 6.36235 ns |

The results show that access latency increases with cache capacity. This occurs because a larger cache requires larger arrays and longer wordlines and bitlines, increasing the delay through the memory array and its peripheral circuitry. The increase becomes more significant at larger capacities. For example, increasing the cache from 2 MB to 16 MB increases the access time from 2.90 ns to 6.36 ns.

![size_sweep.png](figs/size_sweep.png)  
*Figure 4: SRAM access time versus cache capacity.*

---

### Task 3 — Optimization Objective Comparison
CACTI was evaluated using different optimization objectives.

| Objective | $N_{dwl}$ | $N_{dbl}$ | $N_{spd}$ |
| :--- | :--- | :--- | :--- |
| **Pure Delay** | 4 | 2 | 1 |
| **Pure Area** | 2 | 2 | 1 |
| **$\text{ED}^2$** | 4 | 2 | 1 |

The $\text{ED}^2$ configuration selects an architecture that balances delay and energy rather than optimizing a single metric independently. For the remainder of the analysis, the $\text{ED}^2$ configuration is used as the baseline because it provides a reasonable compromise between performance, energy, and physical cost.

---

### Task 4 — CACTI Bitline Delay Versus Hand Calculation
The detailed CACTI timing breakdown for the 2 MB cache is:
* **H-tree input:** 0.850357 ns
* **Decoder + wordline:** 0.540766 ns
* **Bitline:** 0.406901 ns
* **Sense amplifier:** 0.00336627 ns
* **H-tree output:** 0.505086 ns
* **Total:** 2.90184 ns

The bitline contribution is therefore:
$$t_{\text{bitline,CACTI}} = 0.406901\text{ ns}$$

#### Hand Calculation
The lecture wire-delay relation used for the sanity check is:
$$t_{\text{wire}} = 0.38 R' C' L^2$$

The relevant CACTI geometry is:
* **Subarray height:** 0.336384 mm
* **Subarray length:** 0.5427 mm

For the bitline estimate, the subarray height is used as the approximate interconnect length:
$$L = 0.336384\text{ mm} = 336.384\ \mu\text{m}$$

Assuming 512 cells along the bitline, the approximate cell pitch is:
$$\text{Pitch} = \frac{336.384}{512} \approx 0.657\ \mu\text{m}$$

Using a lecture-scale cell capacitance assumption of approximately:
$$C_{\text{cell}} \approx 0.5\text{ fF}$$

Gives an approximate capacitance per unit length of:
$$C' \approx \frac{0.5\text{ fF}}{0.657\ \mu\text{m}} \approx 0.761\text{ fF}/\mu\text{m}$$

For a representative 45 nm copper interconnect, assume:
* Width = 45 nm
* Thickness = 90 nm
* Resistivity = $1.7 \times 10^{-8}\ \Omega\text{m}$

The cross-sectional area is:
$$A = w t = (45\text{ nm})(90\text{ nm})$$

The corresponding resistance per unit length is approximately:
$$R' \approx 4.20\ \Omega/\mu\text{m}$$

Substituting these values gives an estimated distributed-wire delay of approximately:
$$t_{\text{wire}} \approx 0.137\text{ ns}$$

#### Comparison

| Method | Bitline Delay |
| :--- | :--- |
| **Hand calculation** | $\approx 0.137\text{ ns}$ |
| **CACTI** | $0.406901\text{ ns}$ |

The hand estimate is approximately 66% lower than the CACTI value. Equivalently:
$$\frac{0.406901}{0.137} \approx 2.96$$

Thus, the CACTI bitline delay is approximately three times the simple wire-only estimate. This difference is expected because the hand calculation is intentionally simplified. It does not include the complete transistor and circuit loading present in CACTI, such as access-transistor capacitance, driver resistance, contacts, vias, distributed peripheral loading, sense circuitry, and other parasitic effects. Therefore, the hand calculation should be interpreted as a sanity check, rather than an exact reproduction of CACTI.

---

### Part B Summary
The CACTI analysis demonstrates that increasing cache capacity significantly increases access latency and physical area. The 2 MB SRAM cache provides an access time of 2.90184 ns with an area of approximately 11.47 $\text{mm}^2$.

The wire-delay hand calculation gives approximately 0.137 ns for the assumed bitline, compared with 0.406901 ns from CACTI. The difference illustrates why a complete cache model must account for circuit and parasitic effects beyond the ideal distributed-wire delay.

---

## Part C — SRAM Versus STT-MRAM Using NVSim

### Objective
The objective of this part is to compare SRAM and STT-MRAM as cache technologies and to study how STT-MRAM parameters such as TMR and reset current affect performance, energy, and area.

The baseline cache configuration is:
* **Capacity:** 2 MB
* **Technology:** 45 nm
* **Associativity:** 8-way
* **Temperature:** 350 K

---

### Task 1 — SRAM Versus STT-MRAM
The baseline results are:

| Metric | SRAM | STT-MRAM |
| :--- | :--- | :--- |
| **Read latency** | 2.902 ns | 2.530 ns |
| **Write latency** | 2.902 ns | 10.526 ns |
| **Read energy** | 0.793 nJ | 0.559 nJ |
| **Write energy** | 0.851 nJ | 1.901 nJ |
| **Leakage power** | 562.632 mW | 433.932 mW |
| **Area** | 11.474 $\text{mm}^2$ | 2.888 $\text{mm}^2$ |

#### Read Performance
STT-MRAM has a lower read latency:
$$2.530\text{ ns} < 2.902\text{ ns}$$

The reduction is approximately:
$$\frac{2.902 - 2.530}{2.902} \times 100 \approx 12.8\%$$

#### Write Performance
The major disadvantage of STT-MRAM is write latency:
$$10.526\text{ ns} > 2.902\text{ ns}$$

The write operation is approximately 3.6 times slower than the SRAM write operation.

#### Energy
STT-MRAM requires less read energy:
$$0.559\text{ nJ} < 0.793\text{ nJ}$$

However, its write energy is significantly higher:
$$1.901\text{ nJ} > 0.851\text{ nJ}$$

This reflects the fundamentally different write mechanism of STT-MRAM.

#### Area
The STT-MRAM cache occupies only $2.888\text{ mm}^2$ compared with $11.474\text{ mm}^2$ for SRAM. The area ratio is:
$$\frac{11.474}{2.888} \approx 3.97$$

Thus, the STT-MRAM implementation is approximately four times smaller in area, or about 74.8% smaller.

#### Leakage
The reported cache-level leakage is:
* **SRAM:** 562.632 mW
* **STT-MRAM:** 433.932 mW

Although the magnetic storage cell itself does not suffer from the same static storage leakage mechanism as SRAM, the reported cache-level leakage still includes peripheral circuitry. Therefore, the result should not be interpreted as zero total standby leakage for STT-MRAM.

---

### Task 2 — Effect of TMR
The baseline resistance ratio was:
$$\frac{R_{\text{off}}}{R_{\text{on}}} = \frac{6\text{ k}\Omega}{3\text{ k}\Omega} = 2$$

The modified configuration uses:
* $R_{\text{on}} = 4\text{ k}\Omega$
* $R_{\text{off}} = 12\text{ k}\Omega$

Therefore:
$$\frac{R_{\text{off}}}{R_{\text{on}}} = \frac{12}{4} = 3$$

The resulting comparison is:

| Metric | Baseline TMR | Modified TMR | Change |
| :--- | :--- | :--- | :--- |
| **Read latency** | 2.530 ns | 2.537 ns | +0.27% |
| **Write latency** | 10.526 ns | 10.543 ns | +0.16% |
| **Read energy** | 0.559 nJ | 0.558 nJ | −0.17% |
| **Write energy** | 1.901 nJ | 1.900 nJ | −0.05% |
| **Leakage** | 433.932 mW | 433.932 mW | $\approx 0\%$ |
| **Area** | 2.888 $\text{mm}^2$ | 2.884 $\text{mm}^2$ | −0.13% |
| **Internal bitline latency** | 90.828 ps | 96.019 ps | +5.7% |

Increasing TMR improves the resistance contrast between the two stored states, which improves sensing margin and robustness. However, the overall cache latency changes only slightly. The increase in internal bitline latency is consistent with the fact that the increased resistance can slightly worsen the RC characteristics of the read path. Therefore, increasing TMR primarily provides a reliability and sensing-margin benefit, rather than a proportional improvement in cache-level performance.

---

### Task 3 — Effect of Reset Current
The reset current was reduced from $200\ \mu\text{A} \rightarrow 100\ \mu\text{A}$. The resulting cache area remained essentially unchanged ($A_{\text{cache}} = 2.884\text{ mm}^2$). The internal write energy, however, changed from $67.863\text{ pJ} \rightarrow 35.863\text{ pJ}$, which is a substantial reduction in the energy associated with the write operation.

The result illustrates the distinction between electrical and physical optimization. Reducing the required switching current can potentially allow the access transistor to be reduced in size. A smaller transistor can then reduce the memory-cell footprint and increase array density. The physical relationship can therefore be summarized as:
$$\text{Write current} \rightarrow \text{Access transistor sizing} \rightarrow \text{Cell area} \rightarrow \text{Array density}$$

However, NVSim does not automatically perform this transistor-sizing optimization from the reset-current value alone. In the configuration used here, parameters such as access CMOS width and cell area are independently specified. Therefore, the observed simulation result shows a reduction in write energy but not an automatic reduction in physical cell area.

---

### Task 4 — Overall STT-MRAM Trade-off

#### Advantages
* Lower read latency.
* Lower read energy.
* Much smaller area.
* Lower reported cache-level leakage.
* Higher density.
* Potentially better suitability for large read-dominated caches.

#### Disadvantages
* Significantly higher write latency.
* Higher write energy.
* Write-current requirements can constrain transistor sizing.
* Higher TMR does not automatically translate into lower system-level latency.

The most important observation is that STT-MRAM is particularly attractive when the workload is read-intensive and capacity-sensitive, while SRAM remains attractive when extremely fast and frequent writes are important.

---

## Part D — DRAM Analysis Using Ramulator 2.1

### Objective
The objective of this part is to evaluate DDR4 behaviour using Ramulator 2.1 and investigate the effects of scheduling policy, address mapping, and channel-level parallelism.

The baseline configuration uses:
* **DRAM type:** DDR4
* **Device:** DDR4-8Gb x8
* **Speed:** DDR4-3200AA
* **Channels:** 1
* **Ranks:** 2
* **Scheduling policy:** FRFCFS
* **Row policy:** Open-row
* **Address mapping:** RoBaRaCoCh
* **Interleaving:** Cache-line interleaving

The input trace was generated from the gem5 L2 miss trace. The original trace contained read/write operations in the form of R/W and an address. It was mechanically converted to the Ramulator 2.1 format using LD/ST and the same address. The addresses and ordering of requests were preserved.

---

### Task 1 — Baseline DDR4 Results
The baseline simulation generated $N_{\text{read}} = 5,538$ read requests and $N_{\text{write}} = 0$ write requests. The measured controller completion time was $T_{\text{completion}} = 35,314\text{ cycles}$. The average read latency was $L_{\text{read,avg}} = 232.54\text{ cycles}$.

The row statistics were:
* **Read requests:** 5,538
* **Writes:** 0
* **Completion cycles:** 35,314
* **Average read latency:** 232.54 cycles
* **Row hits:** 5,227
* **Row misses:** 119
* **Row conflicts:** 160

The row-buffer hit rate is:
$$\text{Row Hit Rate} = \frac{5227}{5538} \times 100 \approx 94.38\%$$

The high row-hit rate indicates that the access pattern has strong locality under the selected address mapping.

---

### Task 2 — FCFS Versus FRFCFS
The scheduling policy was changed from FRFCFS to FCFS.

| Metric | FRFCFS | FCFS | Change |
| :--- | :--- | :--- | :--- |
| **Completion cycles** | 35,314 | 51,058 | +44.6% |
| **Average read latency** | 232.54 | 322.86 | +38.8% |
| **Row hits** | 5,227 | 5,231 | +4 |
| **Row misses** | 119 | 97 | −22 |
| **Row conflicts** | 160 | 178 | +18 |
| **Row-hit rate** | 94.38% | 94.46% | +0.08 pp |

An important observation is that FCFS does not significantly reduce the aggregate row-hit rate in this experiment. In fact, the measured row-hit rate increases slightly from 94.38% to 94.46%. Nevertheless, FCFS performs much worse in terms of latency and total completion time. This occurs because FRFCFS prioritizes requests that are already ready and can exploit currently open rows. Such scheduling reduces the need to perform expensive row-precharge and row-activation operations before servicing a request. FCFS instead gives priority based primarily on arrival order. A request that is older but not immediately serviceable may prevent the controller from exploiting a younger row-hit request. Therefore, aggregate row-hit rate alone is not sufficient to predict performance.

---

### Task 3 — Address Mapping: ChRaBaRoCo
The address mapping was changed from RoBaRaCoCh to ChRaBaRoCo. The resulting statistics were:

| Metric | RoBaRaCoCh | ChRaBaRoCo | Change |
| :--- | :--- | :--- | :--- |
| **Completion cycles** | 35,314 | 65,503 | +85.5% |
| **Average read latency** | 232.54 | 406.99 | +75.0% |
| **Row hits** | 5,227 | 5,157 | −70 |
| **Row misses** | 119 | 6 | −113 |
| **Row conflicts** | 160 | 343 | +183 |
| **Row-hit rate** | 94.38% | 93.12% | −1.26 pp |

The aggregate row-hit rate decreases by only approximately 1.26 percentage points. However, row conflicts more than double ($160 \rightarrow 343$). This has a much stronger effect on performance. The result demonstrates that address mapping influences more than row locality. It determines how consecutive cache-line addresses are distributed across channels, ranks, banks, rows, and columns. A mapping can therefore have a similar overall row-hit rate while producing substantially different bank-level parallelism and conflict behaviour. The ChRaBaRoCo mapping in this workload produces significantly more row conflicts and therefore substantially higher latency.

---

### Task 4 — Two-Channel Configuration
The number of DRAM channels was increased from one to two. The resulting completion time was $T_{\text{2-channel}} = 17,444\text{ cycles}$ compared with $T_{\text{1-channel}} = 35,314\text{ cycles}$ for the single-channel configuration. This represents approximately a:
$$\frac{35314 - 17444}{35314} \times 100 \approx 50.6\%$$
reduction in total completion time.

The requests were distributed almost evenly:
* **Channel 0:** 2,762 requests
* **Channel 1:** 2,776 requests

The row statistics were:
* **Row hits:** 5,187
* **Row misses:** 138
* **Row conflicts:** 151

The average read latency was approximately $L_{\text{read,avg}} \approx 220.23\text{ cycles}$. This is only about 5.3% lower than the single-channel value of 232.54 cycles. This difference highlights the distinction between throughput and individual request latency. Two channels provide additional parallelism, allowing multiple requests to be serviced concurrently. This greatly reduces the total time required to process the trace. However, the latency of an individual DRAM request is still dominated by DRAM timing constraints such as activation, column access, precharge, and queueing. Therefore:
* Completion time improves dramatically.
* Aggregate throughput improves substantially.
* Individual read latency improves only modestly.

---

### Part D Summary
The Ramulator experiments demonstrate that DRAM performance depends strongly on controller scheduling, address mapping, and available channel parallelism. FRFCFS outperforms FCFS despite nearly identical aggregate row-hit rates because it is better at exploiting currently open rows and timing-ready requests. The ChRaBaRoCo mapping substantially increases row conflicts and therefore produces much higher latency. Adding a second channel approximately halves total completion time by increasing memory-level parallelism, while only modestly improving individual request latency.

---

## Part E — System-Level Evaluation Using gem5 and GAPBS

### Objective
The final part evaluates the effect of SRAM and STT-MRAM cache technologies on complete applications using gem5. The workloads are taken from the Graph Algorithm Benchmark and Benchmark Suite (GAPBS):
* Breadth-First Search (BFS)
* Single-Source Shortest Path (SSSP)

The graph scale is $2^{18} = 262,144$ vertices. The simulations use:
* gem5 SE mode
* O3CPU
* 2 MB SRAM L2 cache
* 8 MB STT-MRAM L2 cache
* SRAM L2 hit latency: 7 cycles
* STT-MRAM L2 hit latency: 14 cycles

The 7-cycle and 14-cycle cache hit latencies were derived from the earlier memory-system analysis. The 8 MB STT-MRAM cache is considered to occupy an approximately comparable physical area to the 2 MB SRAM cache under linear area scaling. The area comparison should be treated as an approximation because an explicit 8 MB NVSim area result was not used.

---

### Task 1 — BFS With O3CPU
The BFS results are:

| Metric | 2 MB SRAM | 8 MB STT-MRAM |
| :--- | :--- | :--- |
| **IPC** | 0.9743 | 1.0485 |
| **L2 miss rate** | 33.75% | 16.58% |
| **Execution time** | 2.4595 s | 2.2855 s |
| **Speedup** | $1.000\times$ | $1.076\times$ |

The STT-MRAM configuration reduces the L2 miss rate substantially ($33.75\% \rightarrow 16.58\%$). This is primarily a capacity effect because the STT-MRAM configuration provides four times the L2 capacity. Although the STT-MRAM cache has a longer hit latency ($14\text{ cycles} > 7\text{ cycles}$), the reduction in DRAM accesses compensates for the increased L2 hit time. The execution time decreases from $2.4595\text{ s} \rightarrow 2.2855\text{ s}$, giving a speedup of approximately:
$$S_{\text{BFS}} = \frac{2.4595}{2.2855} \approx 1.076\times \text{ (or } \approx 7.61\% \text{)}$$

Therefore, for BFS, the larger STT-MRAM cache provides a measurable system-level performance benefit.

---

### Task 2 — SSSP With O3CPU
The SSSP results are:

| Metric | 2 MB SRAM | 8 MB STT-MRAM |
| :--- | :--- | :--- |
| **IPC** | 0.8525 | 0.8677 |
| **L2 miss rate** | 20.93% | 15.14% |
| **Execution time** | 4.2078 s | 4.1341 s |
| **Speedup** | $1.000\times$ | $\approx 1.018\times$ |

The L2 miss rate decreases from $20.93\% \rightarrow 15.14\%$. The execution time decreases from $4.2078\text{ s} \rightarrow 4.1341\text{ s}$. The speedup calculated from the measured execution times is:
$$S_{\text{SSSP}} = \frac{4.2078}{4.1341} \approx 1.0178\times \text{ (or approximately } 1.78\% \text{)}$$

The performance benefit is therefore considerably smaller than for BFS. This suggests that SSSP is less sensitive to the additional cache capacity, or that other components of the workload limit the achievable performance improvement.

---

### Task 3 — TimingSimpleCPU Comparison
To evaluate the effect of CPU microarchitecture, BFS was also simulated using TimingSimpleCPU. The results are:

| Metric | SRAM | STT-MRAM |
| :--- | :--- | :--- |
| **IPC** | 0.2770 | 0.2892 |
| **L2 miss rate** | 33.45% | 15.97% |
| **Execution time** | 8.6496 s | 8.2862 s |
| **Speedup** | $1.000\times$ | $1.044\times$ |

The STT-MRAM cache again approximately halves the L2 miss rate. Execution time decreases from $8.6496\text{ s} \rightarrow 8.2862\text{ s}$, giving:
$$S_{\text{TimingSimpleCPU}} = \frac{8.6496}{8.2862} \approx 1.044\times \text{ (or approximately } 4.39\% \text{ speedup)}$$

The improvement is smaller than with O3CPU. This illustrates the importance of processor microarchitecture when evaluating memory-system improvements. O3CPU can exploit instruction-level parallelism and can overlap independent operations and outstanding cache misses more effectively than a simple in-order timing model. The exact amount of overlap depends on the gem5 configuration, including structures such as the cache hierarchy, queues, and outstanding-miss capacity.

---

### Task 4 — Analytical AMAT Comparison
A simplified analytical AMAT model can be used to understand the observed results:
$$AMAT = t_{L2,hit} + MR_{L2} \times t_{DRAM}$$

For illustration, assume $t_{\text{DRAM}} = 150\text{ cycles}$. This DRAM latency is an analytical assumption rather than a directly measured value from the gem5 experiments.

#### BFS
* **For SRAM:**
  $$\text{AMAT}_{\text{SRAM}} = 7 + 0.3375 \times 150 = 57.63\text{ cycles}$$
* **For STT-MRAM:**
  $$\text{AMAT}_{\text{MRAM}} = 14 + 0.1658 \times 150 = 38.87\text{ cycles}$$

Therefore, despite its slower L2 hit time, STT-MRAM produces a substantially lower estimated AMAT because the larger cache reduces the miss rate.

#### SSSP
* **For SRAM:**
  $$\text{AMAT}_{\text{SRAM}} = 7 + 0.2093 \times 150 = 38.40\text{ cycles}$$
* **For STT-MRAM:**
  $$\text{AMAT}_{\text{MRAM}} = 14 + 0.1514 \times 150 = 36.71\text{ cycles}$$

The improvement is much smaller for SSSP, which is consistent with the smaller reduction in measured execution time.
#### AMAT Summary

| Workload | SRAM AMAT | STT-MRAM AMAT |
| :--- | :--- | :--- |
| **BFS** | 57.63 cycles | 38.87 cycles |
| **SSSP** | 38.40 cycles | 36.71 cycles |

This simplified model demonstrates the fundamental trade-off:
$$\text{Higher cache hit latency} + \text{Lower miss rate}$$
can outperform:
$$\text{Lower cache hit latency} + \text{Higher miss rate}$$
when the cost of going to DRAM is sufficiently large.

---

## Overall System-Level Discussion
The complete set of experiments illustrates the relationship between memory design decisions at different abstraction levels:
* **At the device level**, the 6T SRAM simulation shows that transistor sizing, supply voltage, and temperature influence sensing margin and stability.
* **At the circuit level**, CACTI demonstrates that cache capacity affects access time, area, and energy. Larger caches improve capacity but increase physical distances and therefore delay.
* **At the memory-technology level**, NVSim shows that STT-MRAM can provide substantially higher density and lower read energy than SRAM, at the cost of slower and more energy-intensive writes.
* **At the DRAM level**, Ramulator demonstrates that scheduling policy, address mapping, and channel parallelism strongly affect memory-system performance.
* **Finally**, gem5 shows that these lower-level differences do not automatically translate into identical application-level performance. The workload, processor architecture, cache capacity, miss rate, and ability to overlap memory operations all determine the final system-level result.

### Architectural Decision
For the workloads evaluated in this assignment, the 8 MB STT-MRAM L2 cache is an attractive choice for read-intensive and memory-bound sparse graph workloads. The main reasons are:
1. **Higher cache capacity:** $\frac{8\text{ MB}}{2\text{ MB}} = 4\times$. The larger cache significantly reduces L2 miss rates.
2. **Lower read energy:** STT-MRAM requires 0.559 nJ per read compared with 0.793 nJ for SRAM.
3. **Much smaller memory-cell area:** The 2 MB STT-MRAM cache occupies approximately $2.888\text{ mm}^2$ compared with $11.474\text{ mm}^2$ for SRAM.
4. **Improved read performance:** STT-MRAM read latency is approximately 2.530 ns compared with 2.902 ns for SRAM in the NVSim configuration.
5. **Improved application performance:** BFS achieves approximately 7.61% speedup and SSSP approximately 1.78% speedup under the evaluated O3CPU configuration.

However, STT-MRAM is not universally superior. Its write latency is $10.526\text{ ns}$ compared with $2.902\text{ ns}$ for SRAM, and its write energy is also substantially higher. Therefore, SRAM remains attractive for workloads with heavy write traffic or applications where extremely low write latency is critical. The architectural decision is therefore workload-dependent. For the read-dominated sparse graph workloads studied here, the larger STT-MRAM cache provides a favourable capacity-versus-latency trade-off.

---

## Assumptions and Limitations
1. **Uniform L2 Hit Latency in gem5:** The gem5 experiments model the SRAM cache using a 7-cycle L2 hit latency and STT-MRAM using a 14-cycle L2 hit latency. The much longer STT-MRAM write latency measured by NVSim is not explicitly modeled as a detailed write-buffer or cache-controller timing effect. Therefore, the gem5 model does not capture all possible consequences of STT-MRAM write latency, including write-buffer congestion, read/write turnaround effects, write queue occupancy, detailed write timing, and interaction between read and write traffic.
2. **No Dynamic Thermal or Electrical Feedback:** The simulations at different abstraction levels were performed independently. For example, the temperature dependence observed in ngspice was not dynamically fed back into the NVSim or gem5 simulations. Similarly, the current requirements observed in NVSim were not dynamically used to modify transistor sizing in the gem5 model.
3. **gem5 SE-Mode Simplification:** The gem5 experiments use syscall-emulation mode and a single-core configuration. Consequently, the experiments do not fully model operating-system effects, TLB/page-walk overheads, multi-core coherence traffic, DMA activity, OS scheduling, or shared-memory contention.
4. **DRAM Analytical Assumption:** The AMAT calculations use $t_{\text{DRAM}} = 150\text{ cycles}$. This value is an analytical assumption used to demonstrate the effect of miss-rate reduction and is not claimed to be the exact average DRAM latency measured by Ramulator.
5. **STT-MRAM Area Scaling:** The gem5 comparison assumes that an 8 MB STT-MRAM cache can occupy approximately the same physical area as the 2 MB SRAM cache. A simple linear scaling gives $A_{\text{8MB,MRAM}} \approx 2.888 \times 4 = 11.552\text{ mm}^2$, which is close to the 2 MB SRAM area ($11.474\text{ mm}^2$), but not exactly identical.

---

## Final Conclusions
The assignment demonstrates the progression from transistor-level memory behaviour to complete application-level performance. At the device level, the ngspice simulations show that a 6T SRAM cell can maintain a strong read signal across the required supply-voltage range. Increasing transistor width increases read disturb, while elevated temperature reduces the sensing differential. 

At the cache level, CACTI demonstrates that increasing cache capacity improves storage capacity at the expense of access latency and physical area. At the memory-technology level, NVSim shows that STT-MRAM provides substantially better density and lower read energy than SRAM, while suffering from higher write latency and write energy. At the DRAM-system level, Ramulator demonstrates that controller scheduling and address mapping are critical. Finally, gem5 shows that these lower-level differences do not automatically translate into identical application-level performance. 

The overall conclusion is that memory-system design is a multi-level optimization problem. No single metric such as latency, energy, area, or capacity is sufficient to determine the best architecture. The appropriate memory technology depends on the workload's read/write characteristics, locality, capacity requirements, and the ability of the processor to tolerate or overlap memory latency.