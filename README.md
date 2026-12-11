# Operating Systems Project

This is our Operating Systems course project. It is a simple GUI program made with Python that simulates:

1. CPU Scheduling (FCFS, SJF Non-Preemptive, SJF Preemptive, Round Robin)
2. Contiguous Memory Allocation (First Fit, Best Fit, Worst Fit)
3. Page Replacement (FIFO, Optimal, LRU)

## How to run

You need Python 3. We also used Matplotlib for the Gantt chart, so install it first:

```
python3 -m pip install matplotlib
```

Then open the project folder in the terminal and run:

```
python3 main.py
```

On Windows, write `py` instead of `python3`. There is nothing to compile.

When the menu opens, choose a topic, fill in the boxes, and click Simulate or Allocate.

## Files

- `main.py` - the GUI (run this one)
- `algorithms.py` - the algorithms
- `screenshots` - pictures of all the outputs

## Sample outputs

### CPU Scheduling

Round Robin with time quantum = 2:

```
Gantt chart:
| P1 | P2 | P1 | P3 | P2 | P4 | P1 | P4 | P1 |
0    2    4    6    7    9    11   13   15   16

Process   Arrival   Burst   Waiting   Turnaround
P1        0         7       9         16
P2        2         4       3         7
P3        4         1       2         3
P4        5         4       6         10

Average Waiting Time = 5.00
Average Turnaround Time = 9.00
```

Same processes with the other algorithms:

```
Algorithm            Avg Waiting   Avg Turnaround
FCFS                 4.75          8.75
SJF Non-Preemptive   4.00          8.00
SJF Preemptive       3.00          7.00
```

### Memory Allocation

Blocks: 100, 500, 200, 300, 600

```
Process   Size   First Fit       Best Fit   Worst Fit
P1        212    B2              B4         B5
P2        417    B5              B2         B2
P3        112    B3              B3         B4
P4        426    Not Allocated   B5         Not Allocated
```

### Page Replacement

3 frames, reference string: 7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1

```
Algorithm   Page Faults   Hit Ratio   Miss Ratio
FIFO        15            0.25        0.75
Optimal     9             0.55        0.45
LRU         12            0.40        0.60
```
