import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets

from matplotlib.patches import Circle
from IPython.display import display, clear_output


def mutant_growth_widget():

    # Internal representation of the biosynthetic pathway
    pathway = ["E", "A", "C", "B", "D", "G"]

    # Position of the first compound downstream of the block
    blocks = {
        "1": 4,
        "2": 3,
        "3": 5,
        "4": 2,
        "5": 1
    }

    strains = ["WT", "1", "2", "3", "4", "5"]

    compounds = [
        "None", "A", "B", "C", "D", "E", "G"
    ]

    results = pd.DataFrame(
        "",
        index=strains,
        columns=compounds
    )

    # Determine whether growth occurs
    def can_grow(strain, compound):

        if strain == "WT":
            return True

        if compound == "None":
            return False

        return pathway.index(compound) >= blocks[strain]

    # Draw an individual Petri dish
    def draw_plate(ax, growth=None, title=""):

        ax.set_aspect("equal")
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.25, 1.15)
        ax.axis("off")

        # Outer edge
        ax.add_patch(
            Circle(
                (0, 0), 1.02,
                facecolor="#d6d3ca",
                edgecolor="#999999",
                linewidth=2
            )
        )

        # Agar
        ax.add_patch(
            Circle(
                (0, 0), 0.94,
                facecolor="#e8d8ae",
                edgecolor="#c5b58d",
                linewidth=1.5
            )
        )

        # Colonies
        if growth:

            rng = np.random.default_rng(42)

            n_colonies = 65

            angles = rng.uniform(
                0, 2 * np.pi, n_colonies
            )

            radii = 0.85 * np.sqrt(
                rng.uniform(0, 1, n_colonies)
            )

            x = radii * np.cos(angles)
            y = radii * np.sin(angles)

            sizes = rng.uniform(
                0.025, 0.055, n_colonies
            )

            for xi, yi, size in zip(x, y, sizes):

                ax.add_patch(
                    Circle(
                        (xi, yi), size,
                        facecolor="#fff5db",
                        edgecolor="#bca77c",
                        linewidth=0.6
                    )
                )

        ax.set_title(title, fontsize=12)

        if growth is None:

            label = "Not inoculated"
            color = "gray"

        elif growth:

            label = "Growth (+)"
            color = "seagreen"

        else:

            label = "No growth (−)"
            color = "firebrick"

        ax.text(
            0, -1.13,
            label,
            ha="center",
            va="center",
            fontsize=12,
            color=color,
            weight="bold"
        )

    # Widget controls
    strain_selector = widgets.Dropdown(
        options=[
            ("Wild type", "WT"),
            ("Mutant 1", "1"),
            ("Mutant 2", "2"),
            ("Mutant 3", "3"),
            ("Mutant 4", "4"),
            ("Mutant 5", "5")
        ],
        value="1",
        description="Strain:"
    )

    compound_selector = widgets.Dropdown(
        options=[
            ("None", "None"),
            ("A", "A"),
            ("B", "B"),
            ("C", "C"),
            ("D", "D"),
            ("E", "E"),
            ("G", "G")
        ],
        value="A",
        description="Supplement:",
        style={"description_width": "initial"}
    )

    experiment_button = widgets.Button(
        description="Perform experiment",
        button_style="primary",
        icon="flask",
        layout=widgets.Layout(width="200px")
    )

    all_experiments_button = widgets.Button(
        description="Perform all experiments",
        button_style="success",
        icon="flask",
        disabled=True,
        layout=widgets.Layout(width="220px")
    )

    reset_button = widgets.Button(
        description="Reset",
        icon="refresh",
        layout=widgets.Layout(width="100px")
    )

    plate_output = widgets.Output()
    table_output = widgets.Output()

    counter = widgets.HTML()

    status = widgets.HTML(
        value=(
            "<i>Perform an individual experiment "
            "to unlock the complete experiment series.</i>"
        )
    )

    # Update the number of tested growth conditions
    def update_counter():

        tested = int((results != "").sum().sum())
        total = results.size

        counter.value = (
            f"<b>Growth conditions tested: "
            f"{tested} / {total}</b>"
        )

    # Display laboratory record
    def update_table():

        with table_output:

            clear_output(wait=True)

            table = results.copy()

            table.index = [
                "Wild type" if s == "WT"
                else f"Mutant {s}"
                for s in table.index
            ]

            table = table.rename(
                columns={"None": "Minimal medium"}
            )

            display(table)

        update_counter()

    # Display Petri dishes
    def update_plates(strain=None, compound=None):

        with plate_output:

            clear_output(wait=True)

            fig, axes = plt.subplots(
                1, 2,
                figsize=(8, 4)
            )

            if strain is None:

                draw_plate(
                    axes[0],
                    title="Minimal medium"
                )

                draw_plate(
                    axes[1],
                    title="Supplemented medium"
                )

            else:

                control_growth = can_grow(
                    strain, "None"
                )

                test_growth = can_grow(
                    strain, compound
                )

                draw_plate(
                    axes[0],
                    growth=control_growth,
                    title="Minimal medium"
                )

                test_title = (
                    "Minimal medium"
                    if compound == "None"
                    else f"Minimal medium + {compound}"
                )

                draw_plate(
                    axes[1],
                    growth=test_growth,
                    title=test_title
                )

                strain_name = (
                    "Wild type"
                    if strain == "WT"
                    else f"Mutant {strain}"
                )

                fig.suptitle(
                    strain_name,
                    fontsize=15,
                    weight="bold"
                )

            plt.tight_layout()

            display(fig)
            plt.close(fig)

    # Perform an individual experiment
    def perform_experiment(button):

        strain = strain_selector.value
        compound = compound_selector.value

        # Record control condition
        results.loc[strain, "None"] = (
            "+" if can_grow(strain, "None")
            else "−"
        )

        # Record supplemented condition
        results.loc[strain, compound] = (
            "+" if can_grow(strain, compound)
            else "−"
        )

        update_plates(strain, compound)
        update_table()

        # Enable batch experiments
        if (results == "").any().any():

            all_experiments_button.disabled = False

            status.value = (
                "<i>You can continue performing individual "
                "experiments or generate the remaining results "
                "using Perform all experiments.</i>"
            )

        else:

            all_experiments_button.disabled = True

            status.value = (
                "<b>All growth conditions have been tested.</b>"
            )

    # Perform all remaining experiments
    def perform_all_experiments(button):

        for strain in strains:

            for compound in compounds:

                # Only test unrecorded conditions
                if results.loc[strain, compound] == "":

                    results.loc[strain, compound] = (
                        "+" if can_grow(strain, compound)
                        else "−"
                    )

        update_table()

        all_experiments_button.disabled = True

        status.value = (
            "<b>All growth conditions have been tested.</b>"
        )

    # Reset laboratory
    def reset_experiment(button):

        results.loc[:, :] = ""

        all_experiments_button.disabled = True

        status.value = (
            "<i>Perform an individual experiment "
            "to unlock the complete experiment series.</i>"
        )

        update_plates()
        update_table()

    # Connect buttons to functions
    experiment_button.on_click(
        perform_experiment
    )

    all_experiments_button.on_click(
        perform_all_experiments
    )

    reset_button.on_click(
        reset_experiment
    )

    # Initial display
    update_plates()
    update_table()

    return widgets.VBox([

        widgets.HTML(
            "<h3>Virtual laboratory – "
            "Mutant characterization</h3>"
        ),

        widgets.HBox([
            strain_selector,
            compound_selector
        ]),

        widgets.HBox(
            [
                experiment_button,
                all_experiments_button,
                reset_button
            ],
            layout=widgets.Layout(
                flex_flow="row wrap"
            )
        ),

        status,

        plate_output,

        widgets.HTML(
            "<h3>Laboratory record</h3>"
        ),

        table_output,

        counter,

        widgets.HTML(
            "<i>+ = growth, − = no growth. "
            "Blank cells represent untested conditions.</i>"
        )

    ])


display(mutant_growth_widget())