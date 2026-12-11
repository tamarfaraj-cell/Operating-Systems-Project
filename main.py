# ============================================================
#  main.py  -  Operating Systems Simulator (GUI)
#  Run with:  python3 main.py
#
#  The calculations are in algorithms.py. This file only builds the
#  screens, reads the user's input and shows the results.
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import algorithms

# one color per process in the Gantt chart (Idle is always light gray)
COLORS = ['#8ab4f8', '#f6ae6b', '#81c995', '#f28b82', '#c58af9',
          '#fdd663', '#78d9ec', '#ff8bcb', '#b5c99a', '#d7a86e']


def read_number(text, minimum):
    # Returns the text as a whole number, or None if it is not a whole number >= minimum.
    try:
        value = int(text)
    except ValueError:
        return None
    if value < minimum:
        return None
    return value


def format_average(value):
    # Round to 2 decimals the way we do by hand (1.125 -> 1.13).
    return f"{int(value * 100 + 0.5) / 100:.2f}"


class SimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Operating Systems Simulator")
        self.root.geometry("1150x720")
        # The "clam" theme looks the same on every computer.
        ttk.Style().theme_use("clam")

        # Every screen is built inside this frame. The frame is created once;
        # only what is inside it is removed when the screen changes.
        self.screen = ttk.Frame(self.root)
        self.screen.pack(fill="both", expand=True)
        self.main_menu()

    def clear_screen(self):
        # remove everything from the screen before showing a new one
        for widget in self.screen.winfo_children():
            widget.destroy()

    def screen_header(self, title):
        # Title and "Back to Main Menu" button at the top of every screen.
        top = ttk.Frame(self.screen)
        top.pack(fill="x", padx=15, pady=10)
        ttk.Label(top, text=title, font=("Helvetica", 18, "bold")).pack(side="left")
        ttk.Button(top, text="Back to Main Menu", command=self.main_menu).pack(side="right")

        # left side for the inputs, right side for the results
        self.input_frame = ttk.Frame(self.screen)
        self.input_frame.pack(side="left", fill="y", padx=15, pady=5)
        self.result_frame = ttk.Frame(self.screen)
        self.result_frame.pack(side="left", fill="both", expand=True, padx=15, pady=5)

    def label(self, parent, text):
        # a small helper: a left-aligned label
        ttk.Label(parent, text=text).pack(anchor="w", pady=(8, 0))

    # ========================================================
    #  MAIN MENU
    # ========================================================
    def main_menu(self):
        self.clear_screen()
        ttk.Label(self.screen, text="Operating Systems Simulator",
                  font=("Helvetica", 24, "bold")).pack(pady=(120, 10))
        ttk.Label(self.screen, text="Choose an option:", font=("Helvetica", 14)).pack(pady=10)

        ttk.Button(self.screen, text="1. CPU Scheduling Algorithms", width=35,
                   command=self.cpu_screen).pack(pady=6, ipady=6)
        ttk.Button(self.screen, text="2. Contiguous Memory Allocation", width=35,
                   command=self.memory_screen).pack(pady=6, ipady=6)
        ttk.Button(self.screen, text="3. Page Replacement Algorithms", width=35,
                   command=self.page_screen).pack(pady=6, ipady=6)
        ttk.Button(self.screen, text="4. Exit", width=35,
                   command=self.root.destroy).pack(pady=6, ipady=6)

    # ========================================================
    #  1. CPU SCHEDULING
    # ========================================================
    def cpu_screen(self):
        self.clear_screen()
        self.screen_header("CPU Scheduling Algorithms")
        frame = self.input_frame

        self.label(frame, "Algorithm:")
        self.cpu_algorithm = ttk.Combobox(frame, state="readonly", width=38, values=[
            "First Come First Serve (FCFS)",
            "Shortest Job First (SJF) - Non-Preemptive",
            "Shortest Job First (SJF) - Preemptive",
            "Round Robin (RR)"])
        self.cpu_algorithm.current(0)
        self.cpu_algorithm.pack(anchor="w")

        self.label(frame, "Number of processes (1-10):")
        row = ttk.Frame(frame)
        row.pack(anchor="w")
        self.num_entry = ttk.Entry(row, width=8)
        self.num_entry.pack(side="left")
        ttk.Button(row, text="Create Fields", command=self.create_process_fields).pack(side="left", padx=10)

        self.label(frame, "Time Quantum (Round Robin only):")
        self.quantum_entry = ttk.Entry(frame, width=8)
        self.quantum_entry.pack(anchor="w")

        # the process input fields are created inside this frame
        self.fields_frame = ttk.Frame(frame)
        self.fields_frame.pack(anchor="w", pady=15)
        self.process_entries = []

        ttk.Button(frame, text="Simulate", width=20, command=self.run_cpu).pack(anchor="w")

    def create_process_fields(self):
        num = read_number(self.num_entry.get(), 1)
        if num is None or num > 10:
            messagebox.showerror("Error", "Number of processes must be a whole number from 1 to 10.")
            return

        for widget in self.fields_frame.winfo_children():
            widget.destroy()

        # column titles
        titles = ttk.Frame(self.fields_frame)
        titles.pack(anchor="w")
        for text in ["Process ID", "Arrival Time", "Burst Time"]:
            ttk.Label(titles, text=text, width=12).pack(side="left", padx=2)

        # one row of three input boxes for every process
        self.process_entries = []
        for i in range(num):
            row = ttk.Frame(self.fields_frame)
            row.pack(anchor="w", pady=2)
            pid = ttk.Entry(row, width=10)
            arrival = ttk.Entry(row, width=10)
            burst = ttk.Entry(row, width=10)
            pid.pack(side="left", padx=2)
            arrival.pack(side="left", padx=2)
            burst.pack(side="left", padx=2)
            self.process_entries.append([pid, arrival, burst])

        ttk.Label(self.fields_frame, text="(empty Arrival Time = 0)").pack(anchor="w")

    def run_cpu(self):
        if len(self.process_entries) == 0:
            messagebox.showerror("Error", "Enter the number of processes and click 'Create Fields' first.")
            return

        # read and check every process
        processes = []
        used_ids = []
        for i in range(len(self.process_entries)):
            row = i + 1
            pid = self.process_entries[i][0].get().strip()
            arrival_text = self.process_entries[i][1].get().strip()
            burst_text = self.process_entries[i][2].get().strip()

            if pid == "":
                messagebox.showerror("Error", f"Row {row}: please enter a Process ID.")
                return
            if pid in used_ids:
                messagebox.showerror("Error", f"Row {row}: Process ID '{pid}' is used more than once.")
                return
            used_ids.append(pid)

            if arrival_text == "":
                arrival = 0                    # arrival time not given -> 0
            else:
                arrival = read_number(arrival_text, 0)
            if arrival is None:
                messagebox.showerror("Error", f"Row {row}: Arrival Time must be a whole number (0 or more).")
                return

            burst = read_number(burst_text, 1)
            if burst is None:
                messagebox.showerror("Error", f"Row {row}: Burst Time must be a whole number greater than 0.")
                return

            processes.append({'pid': pid, 'arrival': arrival, 'burst': burst})

        # run the selected algorithm
        algorithm = self.cpu_algorithm.get()
        if "FCFS" in algorithm:
            gantt, results = algorithms.fcfs(processes)
        elif "Non-Preemptive" in algorithm:
            gantt, results = algorithms.sjf_non_preemptive(processes)
        elif "Preemptive" in algorithm:
            gantt, results = algorithms.sjf_preemptive(processes)
        else:
            quantum = read_number(self.quantum_entry.get(), 1)
            if quantum is None:
                messagebox.showerror("Error", "Time Quantum must be a whole number greater than 0.")
                return
            gantt, results = algorithms.round_robin(processes, quantum)
            algorithm = algorithm + f"  (Time Quantum = {quantum})"

        self.show_cpu_results(algorithm, gantt, results)

    def show_cpu_results(self, title, gantt, results):
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        ttk.Label(self.result_frame, text=title, font=("Helvetica", 14, "bold")).pack(anchor="w")

        # 1. Gantt chart
        ttk.Label(self.result_frame, text="Gantt Chart", font=("Helvetica", 12, "bold")).pack(anchor="w", pady=(10, 0))
        self.draw_gantt_chart(gantt, results)

        # 2. results table
        ttk.Label(self.result_frame, text="Results Table", font=("Helvetica", 12, "bold")).pack(anchor="w", pady=(10, 0))
        columns = ("Process ID", "Arrival Time", "Burst Time", "Waiting Time", "Turnaround Time")
        table = ttk.Treeview(self.result_frame, columns=columns, show="headings", height=10)
        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=120, anchor="center")
        for r in results:
            table.insert("", "end", values=(r['pid'], r['arrival'], r['burst'], r['waiting'], r['turnaround']))
        table.pack(anchor="w")

        # 3. and 4. averages
        total_wt = 0
        total_tat = 0
        for r in results:
            total_wt = total_wt + r['waiting']
            total_tat = total_tat + r['turnaround']
        n = len(results)
        ttk.Label(self.result_frame, font=("Helvetica", 13),
                  text=f"Average Waiting Time = {total_wt} / {n} = {format_average(total_wt / n)}").pack(anchor="w", pady=(10, 0))
        ttk.Label(self.result_frame, font=("Helvetica", 13),
                  text=f"Average Turnaround Time = {total_tat} / {n} = {format_average(total_tat / n)}").pack(anchor="w")

    def draw_gantt_chart(self, gantt, results):
        # each process keeps the same color (in the order the user entered them)
        colors = {}
        for i in range(len(results)):
            colors[results[i]['pid']] = COLORS[i % len(COLORS)]
        colors['Idle'] = 'lightgray'

        fig = Figure(figsize=(7.5, 1.6))
        ax = fig.add_subplot(111)
        times = [0]
        for (name, start, end) in gantt:
            ax.broken_barh([(start, end - start)], (0, 1),
                           facecolors=colors[name], edgecolor='black')
            ax.text((start + end) / 2, 0.5, name, ha='center', va='center', fontsize=9)
            times.append(end)

        ax.set_xlim(0, gantt[-1][2])
        ax.set_ylim(0, 1)
        ax.set_yticks([])
        ax.set_xticks(times)              # show the time under every block boundary
        ax.tick_params(axis='x', labelsize=8)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.result_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(anchor="w")

    # ========================================================
    #  2. CONTIGUOUS MEMORY ALLOCATION
    # ========================================================
    def memory_screen(self):
        self.clear_screen()
        self.screen_header("Contiguous Memory Allocation")
        frame = self.input_frame

        self.label(frame, "Allocation strategy:")
        self.strategy = ttk.Combobox(frame, state="readonly", width=20,
                                     values=["First Fit", "Best Fit", "Worst Fit"])
        self.strategy.current(0)
        self.strategy.pack(anchor="w")

        self.label(frame, "Number of memory blocks (1-10):")
        self.num_blocks_entry = ttk.Entry(frame, width=8)
        self.num_blocks_entry.pack(anchor="w")

        self.label(frame, "Number of processes (1-10):")
        row = ttk.Frame(frame)
        row.pack(anchor="w")
        self.num_mem_processes_entry = ttk.Entry(row, width=8)
        self.num_mem_processes_entry.pack(side="left")
        ttk.Button(row, text="Create Fields", command=self.create_memory_fields).pack(side="left", padx=10)

        self.memory_fields_frame = ttk.Frame(frame)
        self.memory_fields_frame.pack(anchor="w", pady=15)
        self.block_entries = []
        self.memory_process_entries = []

        ttk.Button(frame, text="Allocate", width=20, command=self.run_memory).pack(anchor="w")

    def create_memory_fields(self):
        num_blocks = read_number(self.num_blocks_entry.get(), 1)
        num_processes = read_number(self.num_mem_processes_entry.get(), 1)
        if num_blocks is None or num_blocks > 10:
            messagebox.showerror("Error", "Number of memory blocks must be a whole number from 1 to 10.")
            return
        if num_processes is None or num_processes > 10:
            messagebox.showerror("Error", "Number of processes must be a whole number from 1 to 10.")
            return

        for widget in self.memory_fields_frame.winfo_children():
            widget.destroy()

        # left column: one size box for every block (named B1, B2, ...)
        block_column = ttk.Frame(self.memory_fields_frame)
        block_column.pack(side="left", anchor="n")
        ttk.Label(block_column, text="Block Size").pack(anchor="w")
        self.block_entries = []
        for i in range(num_blocks):
            row = ttk.Frame(block_column)
            row.pack(anchor="w", pady=2)
            ttk.Label(row, text=f"B{i + 1}", width=4).pack(side="left")
            size = ttk.Entry(row, width=8)
            size.pack(side="left")
            self.block_entries.append(size)

        # right column: Process ID and size for every process
        process_column = ttk.Frame(self.memory_fields_frame)
        process_column.pack(side="left", anchor="n", padx=(25, 0))
        ttk.Label(process_column, text="Process ID      Process Size").pack(anchor="w")
        self.memory_process_entries = []
        for i in range(num_processes):
            row = ttk.Frame(process_column)
            row.pack(anchor="w", pady=2)
            pid = ttk.Entry(row, width=8)
            size = ttk.Entry(row, width=8)
            pid.pack(side="left", padx=2)
            size.pack(side="left", padx=2)
            self.memory_process_entries.append([pid, size])

    def run_memory(self):
        if len(self.block_entries) == 0:
            messagebox.showerror("Error", "Enter the numbers of blocks and processes and click 'Create Fields' first.")
            return

        blocks = []
        for i in range(len(self.block_entries)):
            size = read_number(self.block_entries[i].get(), 1)
            if size is None:
                messagebox.showerror("Error", f"Block B{i + 1}: size must be a whole number greater than 0.")
                return
            blocks.append(size)

        processes = []
        used_ids = []
        for i in range(len(self.memory_process_entries)):
            pid = self.memory_process_entries[i][0].get().strip()
            size = read_number(self.memory_process_entries[i][1].get(), 1)
            if pid == "":
                messagebox.showerror("Error", f"Process row {i + 1}: please enter a Process ID.")
                return
            if pid in used_ids:
                messagebox.showerror("Error", f"Process row {i + 1}: Process ID '{pid}' is used more than once.")
                return
            used_ids.append(pid)
            if size is None:
                messagebox.showerror("Error", f"Process row {i + 1}: size must be a whole number greater than 0.")
                return
            processes.append({'pid': pid, 'size': size})

        strategy = self.strategy.get()
        results = algorithms.allocate_memory(blocks, processes, strategy)
        self.show_memory_results(strategy, blocks, results)

    def show_memory_results(self, strategy, blocks, results):
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        ttk.Label(self.result_frame, text=strategy + " - Allocation Results",
                  font=("Helvetica", 14, "bold")).pack(anchor="w")

        columns = ("Process ID", "Process Size", "Allocated Block", "Block Size", "Unused Space")
        table = ttk.Treeview(self.result_frame, columns=columns, show="headings", height=10)
        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=120, anchor="center")
        for r in results:
            if r['block'] is None:
                table.insert("", "end", values=(r['pid'], r['size'], "Not Allocated", "-", "-"))
            else:
                block_size = blocks[r['block']]
                table.insert("", "end", values=(r['pid'], r['size'], f"B{r['block'] + 1}",
                                                block_size, block_size - r['size']))
        table.pack(anchor="w", pady=10)

    # ========================================================
    #  3. PAGE REPLACEMENT
    # ========================================================
    def page_screen(self):
        self.clear_screen()
        self.screen_header("Page Replacement Algorithms")
        frame = self.input_frame

        self.label(frame, "Number of frames (1-10):")
        self.frames_entry = ttk.Entry(frame, width=8)
        self.frames_entry.pack(anchor="w")

        self.label(frame, "Page reference string:")
        self.reference_entry = ttk.Entry(frame, width=35)
        self.reference_entry.pack(anchor="w")
        ttk.Label(frame, text="(numbers separated by spaces or commas,\n e.g. 7 0 1 2 0 3 0 4)").pack(anchor="w", pady=(0, 15))

        ttk.Button(frame, text="Simulate", width=20, command=self.run_page).pack(anchor="w")

    def run_page(self):
        num_frames = read_number(self.frames_entry.get(), 1)
        if num_frames is None or num_frames > 10:
            messagebox.showerror("Error", "Number of frames must be a whole number from 1 to 10.")
            return

        # split the reference string into numbers
        text = self.reference_entry.get().replace(",", " ")
        pages = []
        for item in text.split():
            page = read_number(item, 0)
            if page is None:
                messagebox.showerror("Error", f"'{item}' is not a valid page number. Use whole numbers (0 or more).")
                return
            pages.append(page)
        if len(pages) == 0:
            messagebox.showerror("Error", "Please enter the page reference string.")
            return
        if len(pages) > 40:
            messagebox.showerror("Error", "The reference string can have at most 40 pages.")
            return

        # run all three algorithms on the same input
        fifo_history, fifo_result = algorithms.fifo(pages, num_frames)
        opt_history, opt_result = algorithms.optimal(pages, num_frames)
        lru_history, lru_result = algorithms.lru(pages, num_frames)

        all_results = [("FIFO", fifo_history, fifo_result),
                       ("Optimal", opt_history, opt_result),
                       ("LRU", lru_history, lru_result)]
        self.show_page_results(pages, num_frames, all_results)

    def show_page_results(self, pages, num_frames, all_results):
        for widget in self.result_frame.winfo_children():
            widget.destroy()
        total = len(pages)
        ttk.Label(self.result_frame, text=f"Frames: {num_frames}     References: {total}",
                  font=("Helvetica", 14, "bold")).pack(anchor="w")

        # summary table: page faults, hit ratio, miss ratio
        columns = ("Algorithm", "Page Faults", "Hit Ratio", "Miss Ratio")
        table = ttk.Treeview(self.result_frame, columns=columns, show="headings", height=3)
        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=150, anchor="center")
        for (name, history, result) in all_results:
            faults = result.count('F')
            hits = result.count('H')
            table.insert("", "end", values=(name, faults,
                                            f"{hits}/{total} = {format_average(hits / total)}",
                                            f"{faults}/{total} = {format_average(faults / total)}"))
        table.pack(anchor="w", pady=10)

        # frame contents of each algorithm, written as text tables
        ttk.Label(self.result_frame, text="Frame Contents  (F = page fault, H = hit)",
                  font=("Helvetica", 12, "bold")).pack(anchor="w")
        box = ttk.Frame(self.result_frame)
        box.pack(fill="both", expand=True)
        text = tk.Text(box, wrap="none", font=("Courier", 12), height=18, bg="white", fg="black")
        y_scroll = ttk.Scrollbar(box, orient="vertical", command=text.yview)
        x_scroll = ttk.Scrollbar(box, orient="horizontal", command=text.xview)
        text.config(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        text.pack(side="left", fill="both", expand=True)

        width = len(str(max(pages))) + 2       # width of one column
        for (name, history, result) in all_results:
            text.insert("end", f"{name}  -  {result.count('F')} page faults\n")
            line = "Reference "
            for page in pages:
                line = line + str(page).rjust(width)
            text.insert("end", line + "\n")
            for f in range(num_frames):
                line = f"Frame {f + 1}".ljust(10)
                for frames in history:
                    if frames[f] is None:
                        line = line + "-".rjust(width)
                    else:
                        line = line + str(frames[f]).rjust(width)
                text.insert("end", line + "\n")
            line = "Result    "
            for r in result:
                line = line + r.rjust(width)
            text.insert("end", line + "\n\n")
        text.config(state="disabled")         # read only


if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatorApp(root)
    root.mainloop()
