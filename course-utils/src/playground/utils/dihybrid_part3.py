import matplotlib.pyplot as plt
import ipywidgets as widgets

from .dihybrid_common import (
    locus_A_probs,
    locus_B_probs,
    draw_punnett_square_fixed,
    draw_branch_diagram,
)


def phenotype_probability_widget():

    # Map each phenotype to its contributing genotypes.
    PHENOTYPE_GENOTYPES = {
        "A-B- (both dominant)": [
            "AABB", "AABb", "AaBB", "AaBb"
        ],
        "A-bb (A dominant, B recessive)": [
            "AAbb", "Aabb"
        ],
        "aaB- (A recessive, B dominant)": [
            "aaBB", "aaBb"
        ],
        "aabb (both recessive)": [
            "aabb"
        ],
    }

    # Calculate the probability of a two-locus genotype.
    def genotype_probability(genotype):

        geno_A = genotype[:2]
        geno_B = genotype[2:]

        return locus_A_probs[geno_A] * locus_B_probs[geno_B]

    # Calculate and visualise the probability of a phenotype.
    def calculate_phenotype_probability(phenotype):

        selected_genotypes = PHENOTYPE_GENOTYPES[phenotype]

        # Calculate individual genotype probabilities.
        genotype_probs = {
            genotype: genotype_probability(genotype)
            for genotype in selected_genotypes
        }

        # Sum the probabilities of contributing genotypes.
        total_probability = sum(genotype_probs.values())

        print(f"Selected phenotype: {phenotype}")
        print("\nGenotypes contributing to this phenotype:")

        for genotype, probability in genotype_probs.items():
            print(f"P({genotype}) = {probability}")

        print("\nUsing the sum rule:")

        print(
            "Total probability = "
            + " + ".join(str(p) for p in genotype_probs.values())
            + f" = {total_probability}"
        )

        print(f"Percentage: {float(total_probability) * 100:.2f}%")

        # Show contributing genotypes in the Punnett square.
        fig, count = draw_punnett_square_fixed(
            highlight_cells=selected_genotypes
        )

        plt.show()
        plt.close(fig)

        # Show contributing genotypes in the branch diagram.
        fig = draw_branch_diagram(
            highlight_genotypes=selected_genotypes
        )

        plt.show()
        plt.close(fig)

    # Widget controls.
    phenotype_dropdown = widgets.Dropdown(
        options=list(PHENOTYPE_GENOTYPES.keys()),
        value="A-B- (both dominant)",
        description="Phenotype:",
        layout=widgets.Layout(width="400px"),
        style={"description_width": "initial"}
    )

    # Connect controls to the calculation function.
    output = widgets.interactive_output(
        calculate_phenotype_probability,
        {
            "phenotype": phenotype_dropdown
        }
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        phenotype_dropdown,
        output
    ])

    return widget