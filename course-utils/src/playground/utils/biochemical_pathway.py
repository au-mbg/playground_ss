import numpy as np
import matplotlib.pyplot as plt
import ipywidgets as widgets

from matplotlib.patches import Circle, FancyBboxPatch
from IPython.display import display, clear_output


def biochemical_pathway_widget():

    compounds = ["X", "Y", "Z", "P"]

    # Determine which compounds are available
    def get_available_compounds(enzymes, supplement):

        available = [True, False, False, False]

        if supplement != "None":
            available[compounds.index(supplement)] = True

        for i in range(3):

            if available[i] and enzymes[i]:
                available[i + 1] = True

        return available

    # Draw Petri dish
    def draw_plate(ax, growth):

        ax.set_aspect("equal")
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.25, 1.15)
        ax.axis("off")

        ax.add_patch(
            Circle(
                (0, 0), 1.02,
                facecolor="#d6d3ca",
                edgecolor="#999999",
                linewidth=2
            )
        )

        ax.add_patch(
            Circle(
                (0, 0), 0.94,
                facecolor="#e8d8ae",
                edgecolor="#c5b58d",
                linewidth=1.5
            )
        )

        if growth:

            rng = np.random.default_rng(42)

            angles = rng.uniform(0, 2 * np.pi, 65)
            radii = 0.85 * np.sqrt(rng.uniform(0, 1, 65))

            x = radii * np.cos(angles)
            y = radii * np.sin(angles)

            sizes = rng.uniform(0.025, 0.055, 65)

            for xi, yi, size in zip(x, y, sizes):

                ax.add_patch(
                    Circle(
                        (xi, yi), size,
                        facecolor="#fff5db",
                        edgecolor="#bca77c",
                        linewidth=0.6
                    )
                )

        ax.text(
            0, -1.13,
            "Growth (+)" if growth else "No growth (−)",
            ha="center",
            va="center",
            fontsize=12,
            color="seagreen" if growth else "firebrick",
            weight="bold"
        )

    # Widget controls
    enzyme_controls = [
        widgets.Checkbox(
            value=True,
            description=f"Enzyme {i + 1} functional",
            indent=False,
            layout=widgets.Layout(width="auto")
        )
        for i in range(3)
    ]

    supplement_selector = widgets.Dropdown(
        options=["None", "Y", "Z", "P"],
        value="None",
        description="Supplement:",
        style={"description_width": "initial"}
    )

    reset_button = widgets.Button(
        description="Reset pathway",
        icon="refresh",
        layout=widgets.Layout(width="150px")
    )

    output = widgets.Output()

    # Draw biochemical pathway
    def render(*args):

        enzymes = [
            control.value
            for control in enzyme_controls
        ]

        supplement = supplement_selector.value

        available = get_available_compounds(
            enzymes,
            supplement
        )

        growth = available[-1]

        with output:

            clear_output(wait=True)

            fig = plt.figure(
                figsize=(10, 5),
                constrained_layout=True
            )

            gs = fig.add_gridspec(
                2, 3,
                height_ratios=[1.2, 1]
            )

            ax_pathway = fig.add_subplot(gs[0, :])
            ax_plate = fig.add_subplot(gs[1, 0])
            ax_info = fig.add_subplot(gs[1, 1:])

            # Pathway coordinates
            positions = [0, 3, 6, 9]

            ax_pathway.set_xlim(-1.2, 10.2)
            ax_pathway.set_ylim(-1.5, 2.2)
            ax_pathway.axis("off")

            # Draw compounds
            for i, compound in enumerate(compounds):

                x = positions[i]

                facecolor = (
                    "#b6d6b8"
                    if available[i]
                    else "#eeeeee"
                )

                edgecolor = (
                    "#6a9c70"
                    if available[i]
                    else "#aaaaaa"
                )

                ax_pathway.add_patch(
                    FancyBboxPatch(
                        (x - 0.55, -0.4),
                        1.1, 0.8,
                        boxstyle="round,pad=0.05",
                        facecolor=facecolor,
                        edgecolor=edgecolor,
                        linewidth=1.8
                    )
                )

                ax_pathway.text(
                    x, 0, compound,
                    ha="center",
                    va="center",
                    fontsize=18,
                    weight="bold"
                )

                ax_pathway.text(
                    x, -0.7,
                    "Available"
                    if available[i]
                    else "Unavailable",
                    ha="center",
                    fontsize=10,
                    color=(
                        "seagreen"
                        if available[i]
                        else "gray"
                    )
                )

            # Draw enzyme-catalyzed reactions
            for i in range(3):

                start = positions[i] + 0.65
                end = positions[i + 1] - 0.65
                midpoint = (start + end) / 2

                if not enzymes[i]:

                    # Defective enzyme
                    ax_pathway.plot(
                        [start, end],
                        [0, 0],
                        color="#bbbbbb",
                        linestyle="--",
                        linewidth=2
                    )

                    ax_pathway.plot(
                        [midpoint - 0.15,
                         midpoint + 0.15],
                        [-0.18, 0.18],
                        color="firebrick",
                        linewidth=3
                    )

                    ax_pathway.plot(
                        [midpoint - 0.15,
                         midpoint + 0.15],
                        [0.18, -0.18],
                        color="firebrick",
                        linewidth=3
                    )

                    enzyme_color = "firebrick"
                    enzyme_status = "Defective"

                else:

                    # Functional enzyme
                    reaction_color = (
                        "seagreen"
                        if available[i]
                        else "#aaaaaa"
                    )

                    ax_pathway.annotate(
                        "",
                        xy=(end, 0),
                        xytext=(start, 0),
                        arrowprops=dict(
                            arrowstyle="->",
                            color=reaction_color,
                            linewidth=2.5
                        )
                    )

                    enzyme_color = "#444444"
                    enzyme_status = "Functional"

                ax_pathway.text(
                    midpoint, 0.55,
                    f"Enzyme {i + 1}",
                    ha="center",
                    fontsize=11,
                    weight="bold",
                    color=enzyme_color
                )

                ax_pathway.text(
                    midpoint, -0.45,
                    enzyme_status,
                    ha="center",
                    fontsize=10,
                    color=enzyme_color
                )

            # Draw supplementation arrow
            if supplement != "None":

                x = positions[
                    compounds.index(supplement)
                ]

                ax_pathway.annotate(
                    "",
                    xy=(x, 0.48),
                    xytext=(x, 1.45),
                    arrowprops=dict(
                        arrowstyle="->",
                        color="#508bc8",
                        linewidth=2.5
                    )
                )

                ax_pathway.text(
                    x, 1.65,
                    f"Supplied {supplement}",
                    ha="center",
                    fontsize=11,
                    color="#508bc8",
                    weight="bold"
                )

            ax_pathway.text(
                positions[0], -1.15,
                "Precursor",
                ha="center",
                fontsize=11
            )

            ax_pathway.text(
                positions[-1], -1.15,
                "Essential end product",
                ha="center",
                fontsize=11
            )

            ax_pathway.set_title(
                "Biosynthetic pathway",
                fontsize=15,
                weight="bold"
            )

            # Draw growth result
            draw_plate(ax_plate, growth)

            ax_info.axis("off")

            ax_info.text(
                0.05, 0.8,
                "Essential end product P",
                fontsize=13,
                weight="bold",
                transform=ax_info.transAxes
            )

            ax_info.text(
                0.05, 0.55,
                "Available" if growth else "Unavailable",
                fontsize=17,
                weight="bold",
                color=(
                    "seagreen"
                    if growth
                    else "firebrick"
                ),
                transform=ax_info.transAxes
            )

            explanation = (
                "The essential end product is available.\n"
                "The organism can grow."
                if growth else
                "The essential end product is unavailable.\n"
                "The organism cannot grow."
            )

            ax_info.text(
                0.05, 0.2,
                explanation,
                fontsize=12,
                linespacing=1.6,
                transform=ax_info.transAxes
            )

            display(fig)
            plt.close(fig)

    # Reset widget
    def reset_pathway(button):

        for control in enzyme_controls:
            control.value = True

        supplement_selector.value = "None"

    # Connect controls
    for control in enzyme_controls:
        control.observe(render, names="value")

    supplement_selector.observe(
        render,
        names="value"
    )

    reset_button.on_click(reset_pathway)

    # Initial display
    render()

    return widgets.VBox([

        widgets.HTML(
            "<h3>Investigate a biosynthetic pathway</h3>"
            "<p>Select which enzymes are functional and "
            "which compound is supplied in the growth medium.</p>"
        ),

        widgets.HBox(
            enzyme_controls,
            layout=widgets.Layout(flex_flow="row wrap")
        ),

        widgets.HBox([
            supplement_selector,
            reset_button
        ]),

        output,

        widgets.HTML(
            '<span style="color:seagreen;">■</span> '
            'Available compound &nbsp;&nbsp;'
            '<span style="color:gray;">■</span> '
            'Unavailable compound &nbsp;&nbsp;'
            '<span style="color:firebrick;">✕</span> '
            'Defective enzyme &nbsp;&nbsp;'
            '<span style="color:#508bc8;">↓</span> '
            'Supplementation'
        )

    ])


display(biochemical_pathway_widget())