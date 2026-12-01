import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display

from .dihybrid_common import (
    locus_A_probs,
    locus_B_probs,
    draw_punnett_square_fixed,
    draw_branch_diagram,
)


def single_genotype_widget():

    def calculate_single_genotype(geno_A="Aa", geno_B="Bb"):

        # Calculate genotype probabilities.
        prob_A = locus_A_probs[geno_A]
        prob_B = locus_B_probs[geno_B]
        combined_prob = prob_A * prob_B

        # Display probability calculations.
        print(f"Selected genotype: {geno_A}{geno_B}")
        print(f"P({geno_A}) = {prob_A:.2f}")
        print(f"P({geno_B}) = {prob_B:.2f}")

        print("\nUsing the product rule:")

        print(
            f"P({geno_A}{geno_B}) = "
            f"{prob_A} × {prob_B} = {combined_prob}"
        )

        print(f"Percentage: {float(combined_prob) * 100:.2f}%")

        # Show the Punnett square.
        fig, count = draw_punnett_square_fixed(
            highlight_cells=[geno_A + geno_B]
        )

        display(fig)
        plt.close(fig)

        # Show the branch diagram.
        fig = draw_branch_diagram(
            highlight_genotypes=[geno_A + geno_B]
        )

        display(fig)
        plt.close(fig)

    # Widget controls.
    locus_A_dropdown = widgets.Dropdown(
        options=list(locus_A_probs.keys()),
        value="Aa",
        description="Locus A:"
    )

    locus_B_dropdown = widgets.Dropdown(
        options=list(locus_B_probs.keys()),
        value="Bb",
        description="Locus B:"
    )

    # Connect controls to the calculation function.
    output = widgets.interactive_output(
        calculate_single_genotype,
        {
            "geno_A": locus_A_dropdown,
            "geno_B": locus_B_dropdown
        }
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        locus_A_dropdown,
        locus_B_dropdown,
        output
    ])

    return widget
