import os
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import redirect_stdout

from data import INSTRUCTORS, ROOMS, build_courses
from display import print_timetable
from ga import GAConfig, run_ga
from main import OUT_DIR, plot_single_run, print_soft_breakdown
import experiments as exp


# this is only used so the normal print() output appear inside the window
class GuiOutput:
    def __init__(self, box):
        self.box = box

    def write(self, text):
        self.box.insert(tk.END, text)
        self.box.see(tk.END)
        self.box.update_idletasks()
        return len(text)

    def flush(self):
        pass


class SchedulingMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("University Course Scheduling")
        self.root.geometry("1100x720")
        self.root.minsize(900, 600)

        self.graph_files = []
        self.graph_photo = None

        self.make_window()

    def make_window(self):
        title = tk.Label(
            self.root,
            text="Genetic Algorithm Course Scheduling",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=(12, 5))

        main = tk.Frame(self.root)
        main.pack(fill="both", expand=True, padx=12, pady=8)

        # buttons on the left
        menu = tk.LabelFrame(main, text="Main Menu", padx=10, pady=10)
        menu.pack(side="left", fill="y", padx=(0, 10))

        tk.Button(menu, text="1) Run Genetic Algorithm", width=27,
                  height=2, command=self.open_single_ga).pack(pady=5)

        tk.Button(menu, text="2) Run Full Experiment Suite", width=27,
                  height=2, command=self.open_full_experiments).pack(pady=5)

        tk.Button(menu, text="3) Run One Specific Experiment", width=27,
                  height=2, command=self.open_one_experiment).pack(pady=5)

        tk.Button(menu, text="4) Exit", width=27, height=2,
                  command=self.root.destroy).pack(pady=5)

        tk.Button(menu, text="Clear Output", width=27,
                  command=self.clear_output).pack(pady=(20, 5))

        tk.Label(menu, text="The results will appear\non the right side.",
                 fg="gray30").pack(pady=8)

        right = tk.LabelFrame(main, text="Results", padx=7, pady=7)
        right.pack(side="left", fill="both", expand=True)

        self.tabs = ttk.Notebook(right)
        self.tabs.pack(fill="both", expand=True)

        self.make_output_tab()
        self.make_graph_tab()

        self.write_output(
            "University Course Scheduling - Genetic Algorithm\n"
            "Choose an option from the menu on the left.\n"
        )

    def make_output_tab(self):
        tab = tk.Frame(self.tabs)
        self.tabs.add(tab, text="Output")

        self.output = tk.Text(tab, wrap="none", font=("Consolas", 10))
        ybar = tk.Scrollbar(tab, command=self.output.yview)
        xbar = tk.Scrollbar(tab, orient="horizontal", command=self.output.xview)

        self.output.config(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")
        self.output.pack(fill="both", expand=True)

    def make_graph_tab(self):
        self.graph_tab = tk.Frame(self.tabs)
        self.tabs.add(self.graph_tab, text="Graphs")

        top = tk.Frame(self.graph_tab)
        top.pack(fill="x", padx=7, pady=7)

        tk.Label(top, text="Graph:").pack(side="left")

        self.graph_choice = ttk.Combobox(top, state="readonly", width=45)
        self.graph_choice.pack(side="left", fill="x", expand=True, padx=6)
        self.graph_choice.bind("<<ComboboxSelected>>", self.change_graph)

        tk.Button(top, text="Previous", command=self.previous_graph).pack(side="left", padx=3)
        tk.Button(top, text="Next", command=self.next_graph).pack(side="left", padx=3)

        self.graph_label = tk.Label(
            self.graph_tab,
            text="Run the GA or an experiment to display its graph here.",
            bg="white",
            relief="sunken" )
        self.graph_label.pack(fill="both", expand=True, padx=7, pady=(0, 7))

    def write_output(self, text):
        self.output.insert(tk.END, text)
        self.output.see(tk.END)

    def clear_output(self):
        self.output.delete("1.0", tk.END)

    def clear_graphs(self):
        self.graph_files = []
        self.graph_photo = None
        self.graph_choice["values"] = []
        self.graph_choice.set("")
        self.graph_label.config(
            image="",
            text="Run the GA or an experiment to display its graph here."
        )

    def run_job(self, job, graphs=None):
        # experiments.py prints everything normally, so redirect it to the Text widget
        self.clear_output()
        self.clear_graphs()
        self.tabs.select(0)

        try:
            with redirect_stdout(GuiOutput(self.output)):
                job()

            if graphs:
                self.load_graphs(graphs)

        except Exception as error:
            messagebox.showerror("Program Error", str(error))
            self.write_output("\nERROR: " + str(error) + "\n")

    def load_graphs(self, names):
        # graphs are already saved by main.py/experiments.py. We just show them here.
        self.graph_files = []

        for name in names:
            path = os.path.join(OUT_DIR, name)
            if os.path.exists(path):
                self.graph_files.append((name, path))

        if len(self.graph_files) == 0:
            self.graph_label.config(image="", text="No graph was generated for this run.")
            return

        self.graph_choice["values"] = [item[0] for item in self.graph_files]
        self.graph_choice.current(0)
        self.show_graph(0)
        self.tabs.select(self.graph_tab)

    def show_graph(self, index):
        if not self.graph_files:
            return

        name, path = self.graph_files[index]

        try:
            picture = tk.PhotoImage(file=path)

            self.graph_photo = picture
            self.graph_label.config(image=self.graph_photo, text="")
            self.graph_choice.current(index)

        except tk.TclError as error:
          self.graph_photo = None
          self.graph_label.config(
            image="",
            text="Could not display " + name + "\n" + str(error))

    def change_graph(self, event=None):
        number = self.graph_choice.current()
        if number >= 0:
            self.show_graph(number)

    def previous_graph(self):
        if not self.graph_files:
            return

        number = self.graph_choice.current() - 1

        # if at the first pic, prev. would transform you to the last
        if number < 0:
            number = len(self.graph_files) - 1

        self.show_graph(number)

    def next_graph(self):
        if not self.graph_files:
            return

        number = self.graph_choice.current() + 1

        # if at the last pic, next would transform you to the first
        if number >= len(self.graph_files):
            number = 0

        self.show_graph(number)

    # small input helpers. They are basically the same checks used in main.py
    def read_int(self, entry, name, minimum=None, maximum=None):
        try:
            value = int(entry.get())
        except ValueError:
            raise ValueError(name + " must be a whole number.")

        if minimum is not None and value < minimum:
            raise ValueError(name + " must be at least " + str(minimum) + ".")
        if maximum is not None and value > maximum:
            raise ValueError(name + " must be at most " + str(maximum) + ".")
        return value

    def read_float(self, entry, name, minimum=None, maximum=None):
        try:
            value = float(entry.get())
        except ValueError:
            raise ValueError(name + " must be a number.")

        if minimum is not None and value < minimum:
            raise ValueError(name + " must be at least " + str(minimum) + ".")
        if maximum is not None and value > maximum:
            raise ValueError(name + " must be at most " + str(maximum) + ".")
        return value

    def add_entry(self, frame, row, label, default):
        tk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=4)
        box = tk.Entry(frame, width=20)
        box.insert(0, str(default))
        box.grid(row=row,column=1,sticky="ew",padx=5, pady=4)
        return box

    def open_single_ga(self):
        window = tk.Toplevel(self.root)
        window.title("Run Genetic Algorithm")
        window.geometry("600x610")

        tk.Label(window, text="Run the Genetic Algorithm",
                 font=("Arial",15,"bold")).pack(pady=10)

        use_defaults = tk.BooleanVar(value=True)
        tk.Checkbutton(
            window,
            text="Use default settings (20 courses, population 100, 500 generations)",
            variable=use_defaults
        ).pack(anchor="w",padx=18,pady=(0, 7))

        form = tk.LabelFrame(window, text="Custom GA Settings", padx=10, pady=8)
        form.pack(fill="both", expand=True, padx=15, pady=5)
        form.columnconfigure(1, weight=1)

        boxes = {}
        boxes["courses"] = self.add_entry(form,0,"Number of courses (10-50)", 20)
        boxes["population"] = self.add_entry(form,1,"Population size", 100)
        boxes["generations"] = self.add_entry(form,2,"Max generations", 500)
        boxes["crossover_rate"] = self.add_entry(form,3,"Crossover rate (0.0-1.0)", 0.80)
        boxes["mutation_rate"] = self.add_entry(form,4,"Mutation rate (0.0-1.0)", 0.05)
        boxes["elitism"] = self.add_entry(form,5,"Elitism fraction (0.0-1.0)", 0.05)
        boxes["tournament"] = self.add_entry(form,6,"Tournament size", 4)
        boxes["acceptable_soft"] = self.add_entry(form,7,"Acceptable soft violations (H=0)", 5)
        boxes["no_improve"] = self.add_entry(form,8,"No-improvement generation limit", 50)
        boxes["seed"] = self.add_entry(form,9,"Random seed", 42)

        tk.Label(form, text="Selection strategy").grid(row=10, column=0, sticky="w", padx=5, pady=4)
        selection = ttk.Combobox(form, values=["tournament", "roulette"], state="readonly")
        selection.set("tournament")
        selection.grid(row=10, column=1, sticky="ew", padx=5, pady=4)

        tk.Label(form, text="Crossover strategy").grid(row=11, column=0, sticky="w", padx=5, pady=4)
        crossover = ttk.Combobox(form, values=["one_point", "two_point"], state="readonly")
        crossover.set("two_point")
        crossover.grid(row=11, column=1, sticky="ew", padx=5, pady=4)

        tk.Label(form, text="Mutation strategy").grid(row=12, column=0, sticky="w", padx=5, pady=4)
        mutation = ttk.Combobox(form, values=["random", "swap"], state="readonly")
        mutation.set("random")
        mutation.grid(row=12, column=1, sticky="ew", padx=5, pady=4)


        # boxes and comboboxes are disabled if the checkbox of defaults is true
        def change_state(*args):
            if use_defaults.get():
                entry_state = "disabled"
                combo_state = "disabled"
            else:
                entry_state = "normal"
                combo_state = "readonly"

            for box in boxes.values():
                box.config(state=entry_state)
            selection.config(state=combo_state)
            crossover.config(state=combo_state)
            mutation.config(state=combo_state)

        use_defaults.trace_add("write", change_state)
        change_state()

        def run():
            try:
                if use_defaults.get():
                    number_courses = 20
                    cfg = GAConfig(seed=42, verbose=True)
                else:
                    number_courses = self.read_int(boxes["courses"], "Number of courses", 10, 50)
                    cfg = GAConfig()
                    cfg.population_size = self.read_int(boxes["population"], "Population size", 1)
                    cfg.generations = self.read_int(boxes["generations"], "Max generations", 1)
                    cfg.crossover_rate = self.read_float(boxes["crossover_rate"], "Crossover rate", 0.0, 1.0)
                    cfg.mutation_rate = self.read_float(boxes["mutation_rate"], "Mutation rate", 0.0, 1.0)
                    cfg.elitism_fraction = self.read_float(boxes["elitism"], "Elitism fraction", 0.0, 1.0)
                    cfg.tournament_size = self.read_int(boxes["tournament"], "Tournament size", 1)
                    cfg.acceptable_soft = self.read_int(boxes["acceptable_soft"], "Acceptable soft violations", 0)
                    cfg.no_improve_limit = self.read_int(boxes["no_improve"], "No-improvement generation limit", 1)
                    cfg.seed = self.read_int(boxes["seed"], "Random seed")
                    cfg.selection = selection.get()
                    cfg.crossover = crossover.get()
                    cfg.mutation = mutation.get()
                    cfg.verbose = True

            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))
                return

            window.destroy()

            def job():
                print("=" * 70)
                print("Run the Genetic Algorithm")
                print("=" * 70)

                courses = build_courses(number_courses)
                print("\nRunning the GA on", len(courses), "courses ...\n")
                result = run_ga(courses, ROOMS, INSTRUCTORS, cfg)

                print("\nTermination reason:", result.termination_reason)
                print("Generations run   :", result.generations_run, "\n")
                print("=" * 70)
                print("FINAL TIMETABLE")
                print("=" * 70)
                print_timetable(result.best, courses, INSTRUCTORS, ROOMS)
                print_soft_breakdown(result.best, courses)

                path = os.path.join(OUT_DIR, "main_convergence.png")
                plot_single_run(result.history, path)
                print("\nDone.")

            self.run_job(job, ["main_convergence.png"])

        tk.Button(window, text="Run GA", width=18, height=2,
                  command=run).pack(pady=10)

    def open_full_experiments(self):
        window = tk.Toplevel(self.root)
        window.title("Full Experiment Suite")
        window.geometry("470x300")

        tk.Label(window, text="Run Full Experiment Suite",
                 font=("Arial", 15, "bold")).pack(pady=12)

        form = tk.Frame(window)
        form.pack(fill="x", padx=25, pady=10)
        form.columnconfigure(1, weight=1)

        generations = self.add_entry(form,0,"Generations per configuration", 150)
        seed = self.add_entry(form,1,"Random seed", 1)
        courses = self.add_entry(form,2,"Base dataset size (10-50)", 20)

        tk.Label(
            window,
            text="Experiment 4 always tests 10, 20, 30, 40 and 50 courses.\n"
                 "The base size is used for Experiments 1, 2, 3, 5 and 6.",
            fg="gray30"
        ).pack(pady=7)

        def run():
            try:
                gen = self.read_int(generations,"Generations per configuration", 1)
                seed_value = self.read_int(seed,"Random seed")
                course_count = self.read_int(courses, "Base dataset size", 10, 50)
            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))
                return

            window.destroy()

            def job():
                print("="*70)
                print("Run the full experiment suite")
                print("="*70)
                print("Experiment 4 always tests 10, 20, 30, 40 and 50 courses.")
                print("The selected base size is used for experiments 1, 2, 3, 5 and 6.\n")

                exp.run_all_experiments(gen, seed_value, course_count)
                print("\nAll experiments finished.")
                print("CSV files and plots are in output/.")

            graphs = [
                "exp1_convergence.png",
                "exp2_convergence.png",
                "exp3_convergence.png",
                "exp4_convergence.png",
                "exp4_convergence_log.png",
                "exp5a_selection_convergence.png",
                "exp5b_crossover_convergence.png",
                "exp5c_mutation_convergence.png",
                "exp6_convergence.png",
                "exp6_convergence_evaluations.png"]
            self.run_job(job, graphs)

        tk.Button(window, text="Run All Experiments", width=22,
                  height=2, command=run).pack(pady=12)

    def open_one_experiment(self):
        window = tk.Toplevel(self.root)
        window.title("Run One Experiment")
        window.geometry("600x380")

        tk.Label(window, text="Run One Specific Experiment",
                 font=("Arial", 15, "bold")).pack(pady=12)

        form = tk.Frame(window)
        form.pack(fill="x", padx=25, pady=8)
        form.columnconfigure(1, weight=1)

        labels = [
            "Experiment 1 - Population Size",
            "Experiment 2 - Mutation Rate",
            "Experiment 3 - Crossover Rate",
            "Experiment 4 - Dataset Size",
            "Advanced A/B/C - Strategy Comparison",
            "Advanced D - GA vs Hill Climbing" ]

        tk.Label(form, text="Experiment").grid(row=0,column=0,sticky="w",padx=5,pady=5)
        choice_box = ttk.Combobox(form, values=labels, state="readonly", width=42)
        choice_box.current(0)
        choice_box.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        generations = self.add_entry(form, 1, "Generations per configuration", 150)
        seed = self.add_entry(form, 2, "Random seed", 1)
        courses = self.add_entry(form, 3, "Base dataset size (10-50)", 20)

        tk.Label(
            window,
            text="Experiment 4 always uses 10, 20, 30, 40 and 50 courses, so the base size is ignored.",
            fg="gray30",
            wraplength=530
        ).pack(pady=8)

        def update_course_box(event=None):
            if choice_box.current() == 3:
                courses.config(state="disabled")
            else:
                courses.config(state="normal")

        choice_box.bind("<<ComboboxSelected>>", update_course_box)
        update_course_box()
    
        def run():
            course_count=20
            try:
                choice = choice_box.current() + 1
                gen = self.read_int(generations,"Generations per configuration", 1)
                seed_value = self.read_int(seed,"Random seed")

                if choice != 4:
                     course_count = self.read_int(courses, "Base dataset size", 10, 50)

            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))
                return

            selected = labels[choice - 1]
            window.destroy()

            def job():
                print("=" * 70)
                print("Run one experiment")
                print("=" * 70)
                print("Selected:", selected, "\n")

                if choice == 4:
                    exp.experiment_dataset_size(gen,seed_value)
                else:
                    base = build_courses(course_count)

                    if choice == 1:
                        exp.experiment_population_size(base, gen, seed_value)
                    elif choice == 2:
                        exp.experiment_mutation_rate(base, gen, seed_value)
                    elif choice == 3:
                        exp.experiment_crossover_rate(base, gen, seed_value)
                    elif choice == 5:
                        exp.experiment_strategy_comparisons(base, gen, seed_value)
                    else:
                        exp.experiment_ga_vs_hill_climbing(base, gen, seed_value)

                print("\nDone. Check output/ for the generated results.")

            if choice == 1:
                graphs = ["exp1_convergence.png"]
            elif choice == 2:
                graphs = ["exp2_convergence.png"]
            elif choice == 3:
                graphs = ["exp3_convergence.png"]
            elif choice == 4:
                graphs = ["exp4_convergence.png", "exp4_convergence_log.png"]
            elif choice == 5:
                graphs = [
                    "exp5a_selection_convergence.png",
                    "exp5b_crossover_convergence.png",
                    "exp5c_mutation_convergence.png"
                ]
            else:
                graphs = ["exp6_convergence.png", "exp6_convergence_evaluations.png"]

            self.run_job(job, graphs)

        tk.Button(window, text="Run Experiment", width=20,
                  height=2, command=run).pack(pady=14)


if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulingMenu(root)
    root.mainloop()
