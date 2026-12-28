import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .duplicate_detector import find_exact_duplicates
from .graph_algorithms import connected_components
from .graph_builder import build_similarity_graph
from .scanner import scan_directory
from .similarity_engine import analyze_text_files
from .statistics import duplicate_statistics, format_bytes, graph_statistics


class TwinScanApp:
    def __init__(self, root):
        self.root = root
        root.title("TwinScan — Duplicate & Similar File Detection")
        root.geometry("1120x760")
        self.records, self.duplicates, self.tokens = [], [], {}
        self.graph, self.components, self.scan_errors, self.text_errors = (
            None,
            [],
            [],
            [],
        )
        self.folder = tk.StringVar()
        self.threshold = tk.DoubleVar(value=0.30)
        self._build()

    def _build(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        top = ttk.Frame(self.root, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="TwinScan", font=("Segoe UI", 18, "bold")).pack(side="left")
        ttk.Entry(top, textvariable=self.folder).pack(
            side="left", fill="x", expand=True, padx=10
        )
        ttk.Button(top, text="Choose folder", command=self.choose_folder).pack(
            side="left"
        )
        ttk.Button(top, text="Scan", command=self.scan).pack(side="left", padx=6)

        self.summary = ttk.Label(
            self.root, text="Choose a folder and start scanning.", padding=(12, 4)
        )
        self.summary.pack(fill="x")
        controls = ttk.Frame(self.root, padding=(12, 4))
        controls.pack(fill="x")
        ttk.Label(controls, text="Similarity threshold:").pack(side="left")
        self.scale = ttk.Scale(
            controls,
            from_=0,
            to=1,
            variable=self.threshold,
            command=self.threshold_changed,
            length=260,
        )
        self.scale.pack(side="left", padx=8)
        self.threshold_label = ttk.Label(controls, text="0.30")
        self.threshold_label.pack(side="left")
        ttk.Label(controls, text="Graph component:").pack(side="left", padx=(18, 4))
        self.component_choice = tk.StringVar(value="All")
        self.component_combo = ttk.Combobox(
            controls,
            textvariable=self.component_choice,
            state="readonly",
            width=18,
            values=["All"],
        )
        self.component_combo.pack(side="left")
        self.component_combo.bind("<<ComboboxSelected>>", self.component_changed)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.dashboard = self._text_tab("Dashboard")
        self.exact = self._text_tab("Exact Duplicates")
        self.similar = self._text_tab("Similar Files")
        self.graph_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.graph_tab, text="Graph")
        self.stats = self._text_tab("Statistics")
        self.graph_canvas_host = ttk.Frame(self.graph_tab)
        self.graph_canvas_host.pack(fill="both", expand=True)
        self.status = ttk.Label(self.root, text="Ready", anchor="w", padding=6)
        self.status.pack(fill="x")

    def _text_tab(self, title):
        frame = ttk.Frame(self.tabs)
        self.tabs.add(frame, text=title)
        text = tk.Text(frame, wrap="word", font=("Consolas", 10))
        scroll = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        text.configure(state="disabled")
        return text

    def _put(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", content)
        widget.configure(state="disabled")

    def choose_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.folder.set(path)

    def scan(self):
        if not self.folder.get():
            messagebox.showwarning("TwinScan", "Select a folder first.")
            return
        self.status.config(text="Scanning…")
        self.root.update_idletasks()
        try:
            result = scan_directory(self.folder.get())
            self.records, self.scan_errors = result.files, result.errors
            self.duplicates = find_exact_duplicates(self.records)
            self.tokens, self.text_errors = analyze_text_files(self.records)
            self.refresh_graph()
            self.refresh_views()
            self.status.config(text=f"Scan complete: {len(self.records)} files")
        except Exception as exc:
            self.status.config(text="Scan failed")
            messagebox.showerror("Scan error", str(exc))

    def threshold_changed(self, _=None):
        self.threshold_label.config(text=f"{self.threshold.get():.2f}")
        if self.tokens:
            self.refresh_graph()
            self.refresh_views()

    def refresh_graph(self):
        self.graph = build_similarity_graph(self.tokens, float(self.threshold.get()))
        self.components = connected_components(self.graph["adjacency"])
        try:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

            from .visualization import draw_similarity_graph

            for child in self.graph_canvas_host.winfo_children():
                child.destroy()
            selected = None
            choice = self.component_choice.get()
            if choice != "All" and choice.startswith("Component "):
                try:
                    index = int(choice.split()[-1]) - 1
                    selected = set(self.components[index])
                except (ValueError, IndexError):
                    selected = None
            figure = draw_similarity_graph(self.graph_canvas_host, self.graph, selected)
            canvas = FigureCanvasTkAgg(figure, master=self.graph_canvas_host)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        except Exception as exc:
            self.status.config(text=f"Graph rendering unavailable: {exc}")

    def component_changed(self, _=None):
        if self.graph:
            self.refresh_graph()

    def refresh_views(self):
        ds = duplicate_statistics(self.duplicates)
        gs = graph_statistics(self.graph, self.components, len(self.graph["scores"]))
        similar_groups = sum(1 for component in self.components if len(component) > 1)
        choices = ["All"] + [
            f"Component {i}" for i, c in enumerate(self.components, 1) if len(c) > 1
        ]
        self.component_combo.configure(values=choices)
        if self.component_choice.get() not in choices:
            self.component_choice.set("All")
        dashboard = (
            f"Files scanned: {len(self.records)}\n"
            f"Exact duplicate files: {ds['duplicate_files']}\n"
            f"Exact duplicate groups: {ds['duplicate_groups']}\n"
            f"Recoverable space: {format_bytes(ds['recoverable_bytes'])}\n"
            f"Text files analyzed: {len(self.tokens)}\n"
            f"Similarity groups (connected components): {len(self.components)}\n"
            f"Threshold: {self.threshold.get():.2f}\n"
        )
        self._put(self.dashboard, dashboard)
        lines = []
        for i, group in enumerate(self.duplicates, 1):
            lines.append(
                f"Group {i} | {format_bytes(group['size'])} | SHA-256 {group['sha256']}"
            )
            lines.extend(f"  {item.path}" for item in group["files"])
        self._put(self.exact, "\n".join(lines) or "No exact duplicates found.")
        lines = []
        for (a, b), score in self.graph["scores"].items():
            if score >= self.threshold.get():
                lines.append(f"{score:.4f}  {a}\n       {b}")
        self._put(
            self.similar, "\n\n".join(lines) or "No pairs meet the current threshold."
        )
        stats = "\n".join(f"{key}: {value}" for key, value in gs.items())
        stats += f"\n\nScan errors: {len(self.scan_errors)}\nText errors: {len(self.text_errors)}"
        if self.scan_errors or self.text_errors:
            stats += "\n\nERROR DETAILS\n" + "\n".join(
                map(str, self.scan_errors + self.text_errors)
            )
        self._put(self.stats, stats)


def launch():
    root = tk.Tk()
    TwinScanApp(root)
    root.mainloop()
