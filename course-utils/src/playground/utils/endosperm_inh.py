import matplotlib.pyplot as plt
import matplotlib.patches as patches
import ipywidgets as widgets
from IPython.display import display


def endosperm_inheritance_widget():

    def draw_nucleus(ax, x, y, allele, color, radius=0.28):

        circle = patches.Circle(
            (x, y),
            radius,
            facecolor=color,
            edgecolor="black",
            linewidth=1.2
        )

        ax.add_patch(circle)

        ax.text(
            x, y, allele,
            ha="center",
            va="center",
            fontsize=14
        )

    def draw_cross(cross):

        maternal_color = "#9ecae1"
        paternal_color = "#fdae6b"

        if cross == "Original cross":
            maternal = "f′"
            paternal = "f″"
        else:
            maternal = "f″"
            paternal = "f′"

        fig, ax = plt.subplots(figsize=(10, 7))

        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.set_aspect("equal")
        ax.axis("off")

        # Parental genotypes
        ax.text(
            3, 7.6,
            f"Female parent: {maternal}/{maternal}",
            ha="center",
            fontsize=14,
            fontweight="bold"
        )

        ax.text(
            8, 7.6,
            f"Male parent: {paternal}/{paternal}",
            ha="center",
            fontsize=14,
            fontweight="bold"
        )

        # Embryo sac
        embryo_sac = patches.Ellipse(
            (3, 5.5),
            width=4.8,
            height=3.3,
            facecolor="#e8f3e5",
            edgecolor="forestgreen",
            linewidth=1.5
        )

        ax.add_patch(embryo_sac)

        ax.text(3, 6.8, "Embryo sac",
                ha="center", fontsize=12)

        # Egg cell
        egg = patches.Circle(
            (3, 4.5),
            0.48,
            facecolor="white",
            edgecolor="forestgreen"
        )

        ax.add_patch(egg)

        draw_nucleus(
            ax, 3, 4.5,
            maternal, maternal_color
        )

        ax.text(1.7, 4.5, "Egg cell",
                ha="center", va="center")

        # Polar nuclei
        draw_nucleus(
            ax, 2.5, 5.8,
            maternal, maternal_color
        )

        draw_nucleus(
            ax, 3.5, 5.8,
            maternal, maternal_color
        )

        ax.text(3, 6.25, "Polar nuclei",
                ha="center")

        # Sperm cells
        draw_nucleus(
            ax, 8, 5.8,
            paternal, paternal_color
        )

        draw_nucleus(
            ax, 8, 4.5,
            paternal, paternal_color
        )

        ax.text(8, 6.5, "Sperm cells",
                ha="center", fontsize=12)

        # Fertilization arrows
        ax.annotate(
            "",
            xy=(4.0, 5.8),
            xytext=(7.6, 5.8),
            arrowprops=dict(
                arrowstyle="->",
                linewidth=1.5
            )
        )

        ax.annotate(
            "",
            xy=(3.55, 4.5),
            xytext=(7.6, 4.5),
            arrowprops=dict(
                arrowstyle="->",
                linewidth=1.5
            )
        )

        # Arrow towards fertilization products
        ax.annotate(
            "",
            xy=(5, 3.1),
            xytext=(5, 4.0),
            arrowprops=dict(
                arrowstyle="->",
                linewidth=2
            )
        )

        # Diploid embryo
        embryo = patches.Ellipse(
            (2.5, 1.8),
            width=3.5,
            height=1.8,
            facecolor="#e8f3e5",
            edgecolor="forestgreen"
        )

        ax.add_patch(embryo)

        draw_nucleus(
            ax, 2.1, 1.8,
            maternal, maternal_color
        )

        draw_nucleus(
            ax, 2.9, 1.8,
            paternal, paternal_color
        )

        ax.text(
            2.5, 0.6,
            "Embryo (2n)",
            ha="center",
            fontsize=13,
            fontweight="bold"
        )

        # Triploid endosperm
        endosperm = patches.Ellipse(
            (7.5, 1.8),
            width=3.8,
            height=1.8,
            facecolor="#fff3d6",
            edgecolor="#b8860b"
        )

        ax.add_patch(endosperm)

        draw_nucleus(
            ax, 6.7, 1.8,
            maternal, maternal_color
        )

        draw_nucleus(
            ax, 7.5, 1.8,
            maternal, maternal_color
        )

        draw_nucleus(
            ax, 8.3, 1.8,
            paternal, paternal_color
        )

        ax.text(
            7.5, 0.6,
            "Endosperm (3n)",
            ha="center",
            fontsize=13,
            fontweight="bold"
        )

        # Legend
        legend = [
            patches.Patch(
                facecolor=maternal_color,
                label="Maternal allele"
            ),
            patches.Patch(
                facecolor=paternal_color,
                label="Paternal allele"
            )
        ]

        ax.legend(
            handles=legend,
            loc="lower center",
            bbox_to_anchor=(0.5, -0.08),
            ncol=2,
            frameon=False
        )

        plt.tight_layout()
        display(fig)
        plt.close(fig)

    cross_selector = widgets.ToggleButtons(
        options=["Original cross", "Reciprocal cross"],
        description="Cross:"
    )

    output = widgets.interactive_output(
        draw_cross,
        {"cross": cross_selector}
    )

    return widgets.VBox([
        cross_selector,
        output
    ])

