# Operating Systems Simulator

A GUI simulator for three core Operating Systems topics, written in Python with Tkinter and Matplotlib.

| Topic | Algorithms |
|---|---|
| CPU Scheduling | FCFS, SJF (Non-Preemptive), SJF (Preemptive), Round Robin |
| Contiguous Memory Allocation | First Fit, Best Fit, Worst Fit |
| Page Replacement | FIFO, Optimal, LRU |

![Main menu](screenshots/01_main_menu.jpg)

## How to Run

**Requirements:** [Python 3](https://www.python.org/downloads/) (includes Tkinter) and Matplotlib.

1. Download this repository (**Code → Download ZIP**) and unzip it, or clone it.
2. Open a terminal in the project folder.
3. Install Matplotlib (one time only):

   ```bash
   python3 -m pip install matplotlib
   ```

4. Start the program:

   ```bash
   python3 main.py
   ```

On Windows, use `py` instead of `python3`. Python is interpreted, so no compile step is needed.

> **macOS:** use Python from python.org. The version built into macOS has an outdated Tk that may not open windows.

## How to Use

### CPU Scheduling

1. Choose an algorithm.
2. Enter the number of processes (1–10) and click **Create Fields**.
3. Enter each Process ID, Arrival Time and Burst Time. An empty Arrival Time counts as 0.
4. For Round Robin, enter the Time Quantum.
5. Click **Simulate**.

### Contiguous Memory Allocation

1. Choose a strategy.
2. Enter the number of memory blocks and processes (1–10 each) and click **Create Fields**.
3. Enter the block sizes, process IDs and process sizes.
4. Click **Allocate**.

Each block holds at most one process.

### Page Replacement

1. Enter the number of frames (1–10).
2. Enter the reference string, separated by spaces or commas (up to 40 pages).
3. Click **Simulate**. All three algorithms run together.

## Sample Outputs

### CPU Scheduling

Input: P1 (arrival 0, burst 7), P2 (2, 4), P3 (4, 1), P4 (5, 4)

| Algorithm | Average Waiting Time | Average Turnaround Time |
|---|---|---|
| FCFS | 4.75 | 8.75 |
| SJF Non-Preemptive | 4.00 | 8.00 |
| SJF Preemptive | 3.00 | 7.00 |
| Round Robin (quantum = 2) | 5.00 | 9.00 |

**FCFS**

![FCFS](screenshots/02_cpu_fcfs.jpg)

**SJF Non-Preemptive**

![SJF Non-Preemptive](screenshots/03_cpu_sjf_non_preemptive.jpg)

**SJF Preemptive**

![SJF Preemptive](screenshots/04_cpu_sjf_preemptive.jpg)

**Round Robin**

![Round Robin](screenshots/05_cpu_round_robin.jpg)

**CPU idle periods**, using P1 (1, 6), P2 (2, 2), P3 (9, 3), P4 (20, 1)

![CPU idle periods](screenshots/06_cpu_idle_and_preemption.jpg)

### Contiguous Memory Allocation

Input: blocks 100, 500, 200, 300, 600 and processes P1 = 212, P2 = 417, P3 = 112, P4 = 426

| Process | First Fit | Best Fit | Worst Fit |
|---|---|---|---|
| P1 (212) | B2 | B4 | B5 |
| P2 (417) | B5 | B2 | B2 |
| P3 (112) | B3 | B3 | B4 |
| P4 (426) | Not Allocated | B5 | Not Allocated |

**First Fit**

![First Fit](screenshots/08_memory_first_fit.jpg)

**Best Fit**

![Best Fit](screenshots/09_memory_best_fit.jpg)

**Worst Fit**

![Worst Fit](screenshots/10_memory_worst_fit.jpg)

### Page Replacement

Input: 3 frames, reference string `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`

| Algorithm | Page Faults | Hit Ratio | Miss Ratio |
|---|---|---|---|
| FIFO | 15 | 0.25 | 0.75 |
| Optimal | 9 | 0.55 | 0.45 |
| LRU | 12 | 0.40 | 0.60 |

![Page replacement](screenshots/11_page_replacement.jpg)

### Invalid Input

![Error message](screenshots/07_invalid_input_message.jpg)

## Project Files

| File | Description |
|---|---|
| `main.py` | The GUI; run this file |
| `algorithms.py` | All the calculations |
| `screenshots/` | Program screenshots |
