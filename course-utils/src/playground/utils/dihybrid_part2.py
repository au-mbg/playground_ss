import matplotlib.pyplot as plt
import ipywidgets as widgets

from .dihybrid_common import (
    locus_A_probs,
    locus_B_probs,
    draw_punnett_square_fixed,
    draw_branch_diagram,
)


def multiple_genotypes_widget():

    def calculate_multiple_genotypes(**selected):

        selected_genotypes = [
            genotype
            for genotype, checked in selected.items()
            if checked
        ]

        if not selected_genotypes:
            print("Select at least one genotype.")
            return

        # Calculate the probability of each selected genotype.
        probabilities = {}

        for genotype in selected_genotypes:

            geno_A = genotype[:2]
            geno_B = genotype[2:]

            probabilities[genotype] = (
                locus_A_probs[geno_A] *
                locus_B_probs[geno_B]
            )

        # Sum rule: add probabilities of mutually exclusive outcomes.
        total_probability = sum(probabilities.values())

        print("Selected genotypes:", ", ".join(selected_genotypes))
        print("\nIndividual probabilities:")

        for genotype, probability in probabilities.items():
            print(f"P({genotype}) = {probability}")

        print("\nUsing the sum rule:")

        print(
            "Total probability = "
            + " + ".join(str(p) for p in probabilities.values())
            + f" = {total_probability}"
        )

        print(f"Percentage: {float(total_probability) * 100:.2f}%")

        # Show selected genotypes in the Punnett square.
        fig, count = draw_punnett_square_fixed(
            highlight_cells=selected_genotypes
        )

        plt.show()
        plt.close(fig)

        # Highlight selected genotypes in the branch diagram.
        fig = draw_branch_diagram(
            highlight_genotypes=selected_genotypes
        )

        plt.show()
        plt.close(fig)

    # Generate all possible genotype combinations.
    all_genotype_options = [
        geno_A + geno_B
        for geno_A in locus_A_probs
        for geno_B in locus_B_probs
    ]

    # Create genotype selection checkboxes.
    checkboxes = {
        genotype: widgets.Checkbox(
            value=genotype in ("AABB", "AaBb"),
            description=genotype,
            indent=False,
            layout=widgets.Layout(width="100px")
        )
        for genotype in all_genotype_options
    }

    # Arrange checkboxes in a 3 × 3 grid.
    grid = widgets.GridBox(
        children=list(checkboxes.values()),
        layout=widgets.Layout(
            grid_template_columns="repeat(3, 110px)",
            grid_gap="5px 10px"
        )
    )

    # Connect checkboxes to the calculation function.
    output = widgets.interactive_output(
        calculate_multiple_genotypes,
        checkboxes
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        widgets.HTML(
            "<b>Select the genotypes you want to combine:</b>"
        ),
        grid,
        output
    ])

    return widget