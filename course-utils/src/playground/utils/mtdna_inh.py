import numpy as np
import matplotlib.pyplot as plt
import ipywidgets as widgets

from matplotlib.patches import Circle
from IPython.display import display, clear_output


def mitochondrial_bottleneck_widget():

    rng = np.random.default_rng()

    wildtype_color = "#489a79"
    mutant_color = "#d96565"

    def draw_cell(ax, x, y, radius, n_mtDNA, n_mutant):

        cell = Circle(
            (x, y),
            radius,
            facecolor="#f5f5f5",
            edgecolor="black",
            linewidth=1.2
        )

        ax.add_patch(cell)

        # Distribute mtDNA units within the cell
        i = np.arange(n_mtDNA)

        angles = i * np.pi * (3 - np.sqrt(5))
        distances = radius * 0.85 * np.sqrt(
            (i + 0.5) / n_mtDNA
        )

        xs = x + distances * np.cos(angles)
        ys = y + distances * np.sin(angles)

        colors = np.array(
            [mutant_color] * n_mutant
            + [wildtype_color] * (n_mtDNA - n_mutant)
        )

        rng.shuffle(colors)

        ax.scatter(
            xs, ys,
            c=colors,
            s=min(35, 1800 / n_mtDNA),
            edgecolors="none",
            zorder=3
        )

    def simulate(maternal_heteroplasmy, bottleneck_size,
                 n_oocytes):

        # Random sampling during the bottleneck
        mutant_counts = rng.binomial(
            bottleneck_size,
            maternal_heteroplasmy,
            size=n_oocytes
        )

        heteroplasmy = mutant_counts / bottleneck_size

        fig, ax = plt.subplots(figsize=(12, 8))

        spacing = 2.2
        positions = (
            np.arange(n_oocytes) - (n_oocytes - 1) / 2
        ) * spacing

        # -----------------------------------------
        # Stage 1: Maternal mtDNA population
        # -----------------------------------------

        draw_cell(
            ax, 0, 6.5,
            radius=0.85,
            n_mtDNA=100,
            n_mutant=round(maternal_heteroplasmy * 100)
        )

        ax.text(
            0, 7.65,
            "Maternal mtDNA population",
            ha="center",
            fontsize=14,
            fontweight="bold"
        )

        ax.text(
            0, 5.4,
            f"Heteroplasmy: {maternal_heteroplasmy:.0%}",
            ha="center",
            fontsize=12
        )

        # -----------------------------------------
        # Stage 2: Mitochondrial bottleneck
        # -----------------------------------------

        for x, count in zip(positions, mutant_counts):

            ax.annotate(
                "",
                xy=(x, 3.85),
                xytext=(0, 5.1),
                arrowprops=dict(
                    arrowstyle="->",
                    color="gray",
                    lw=1.2
                )
            )

            draw_cell(
                ax, x, 3.3,
                radius=0.5,
                n_mtDNA=bottleneck_size,
                n_mutant=count
            )

            ax.text(
                x, 2.6,
                f"{count}/{bottleneck_size}",
                ha="center",
                fontsize=11
            )

        ax.text(
            0, 4.65,
            "Mitochondrial bottleneck",
            ha="center",
            fontsize=12,
            fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none")
        )

        # -----------------------------------------
        # Stage 3: Amplification
        # -----------------------------------------

        for i, (x, h) in enumerate(
            zip(positions, heteroplasmy)
        ):

            ax.annotate(
                "",
                xy=(x, 1.85),
                xytext=(x, 2.35),
                arrowprops=dict(
                    arrowstyle="->",
                    color="gray",
                    lw=1.5
                )
            )

            draw_cell(
                ax, x, 1,
                radius=0.85,
                n_mtDNA=100,
                n_mutant=round(h * 100)
            )

            ax.text(
                x, -0.05,
                f"Oocyte {i + 1}",
                ha="center",
                fontsize=11
            )

            ax.text(
                x, -0.4,
                f"{h:.1%}",
                ha="center",
                fontsize=12,
                fontweight="bold"
            )

        ax.text(
            0, 2.15,
            "mtDNA amplification",
            ha="center",
            fontsize=12,
            fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none")
        )

        # Legend
        ax.scatter(
            [], [], color=wildtype_color,
            label="Wild-type mtDNA"
        )

        ax.scatter(
            [], [], color=mutant_color,
            label="Mutant mtDNA"
        )

        ax.legend(
            loc="upper center",
            bbox_to_anchor=(0.5, -0.02),
            ncol=2,
            frameon=False
        )

        limit = max(abs(positions)) + 1.2

        ax.set_xlim(-limit, limit)
        ax.set_ylim(-0.7, 8)
        ax.set_aspect("equal")
        ax.axis("off")

        plt.tight_layout()
        plt.show()
        plt.close(fig)

    # -----------------------------------------
    # Interactive controls
    # -----------------------------------------

    maternal_slider = widgets.FloatSlider(
        value=0.3,
        min=0,
        max=1,
        step=0.05,
        description="Maternal heteroplasmy:",
        readout_format=".0%",
        continuous_update=False,
        style={"description_width": "initial"},
        layout=widgets.Layout(width="90%")
    )

    bottleneck_slider = widgets.IntSlider(
        value=10,
        min=5,
        max=50,
        step=5,
        description="Bottleneck size:",
        continuous_update=False,
        style={"description_width": "initial"},
        layout=widgets.Layout(width="90%")
    )

    oocyte_slider = widgets.IntSlider(
        value=4,
        min=2,
        max=6,
        step=1,
        description="Number of oocytes:",
        continuous_update=False,
        style={"description_width": "initial"},
        layout=widgets.Layout(width="90%")
    )

    repeat_button = widgets.Button(
        description="Repeat simulation",
        icon="refresh"
    )

    output = widgets.Output()

    def update(*args):

        with output:
            clear_output(wait=True)

            simulate(
                maternal_slider.value,
                bottleneck_slider.value,
                oocyte_slider.value
            )

    maternal_slider.observe(update, names="value")
    bottleneck_slider.observe(update, names="value")
    oocyte_slider.observe(update, names="value")

    repeat_button.on_click(update)

    display(
        widgets.VBox([
            maternal_slider,
            bottleneck_slider,
            oocyte_slider,
            repeat_button,
            output
        ])
    )

    update()