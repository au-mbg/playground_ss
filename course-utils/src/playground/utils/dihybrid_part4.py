
import matplotlib.pyplot as plt
import ipywidgets as widgets

from .dihybrid_common import (
    draw_punnett_square_fixed,
    draw_branch_diagram,
)


def complex_query(query_type):
    """
    Pre-defined complex queries that require both product and sum rules.
    """
    contributing_genotypes = []

    if query_type == "At least one dominant (A_ or B_)":
        print("Question: What is the probability of showing at least one dominant trait?\n")
        print("--- Solution ---")
        print("This includes phenotypes: A_B_, A_bb, aaB_")
        print("(Everything EXCEPT aabb)\n")
        print("Method 1 - Direct sum:")
        print("P(A_B_) = 3/4 × 3/4 = 9/16")
        print("P(A_bb) = 3/4 × 1/4 = 3/16")
        print("P(aaB_) = 1/4 × 3/4 = 3/16")
        print("Sum = 9/16 + 3/16 + 3/16 = 15/16\n")
        print("Method 2 - Complement:")
        print("P(at least one dominant) = 1 - P(aabb)")
        print("                         = 1 - (1/4 × 1/4)")
        print("                         = 1 - 1/16")
        print("                         = 15/16")
        print(f"\nAnswer: 15/16 = {15/16:.4f} = 93.75%\n")

        for gA in ["AA", "Aa", "aa"]:
            for gB in ["BB", "Bb", "bb"]:
                genotype = gA + gB
                if genotype != "aabb":
                    contributing_genotypes.append(genotype)

    elif query_type == "Exactly one dominant trait":
        print("Question: What is the probability of exactly one dominant trait?\n")
        print("--- Solution ---")
        print("This includes: A_bb OR aaB_ (but NOT A_B_ or aabb)\n")
        print("P(A_bb) = P(A_) × P(bb) = 3/4 × 1/4 = 3/16")
        print("P(aaB_) = P(aa) × P(B_) = 1/4 × 3/4 = 3/16")
        print("\nUsing SUM RULE (mutually exclusive):")
        print("P(exactly one dominant) = P(A_bb) + P(aaB_)")
        print("                        = 3/16 + 3/16")
        print("                        = 6/16 = 3/8")
        print(f"\nAnswer: 3/8 = {3/8:.4f} = 37.5%\n")

        for gA in ["AA", "Aa"]:
            contributing_genotypes.append(gA + "bb")
        for gB in ["BB", "Bb"]:
            contributing_genotypes.append("aa" + gB)

    elif query_type == "Both recessive (aabb)":
        print("Question: What is the probability of both traits showing recessive?\n")
        print("--- Solution ---")
        print("This is phenotype aabb only.\n")
        print("Using PRODUCT RULE:")
        print("P(aabb) = P(aa) × P(bb)")
        print("        = 1/4 × 1/4")
        print("        = 1/16")
        print(f"\nAnswer: 1/16 = {1/16:.4f} = 6.25%\n")

        contributing_genotypes = ["aabb"]

    elif query_type == "Heterozygous at both loci (AaBb)":
        print("Question: What is the probability of genotype AaBb?\n")
        print("--- Solution ---")
        print("Using PRODUCT RULE:")
        print("P(AaBb) = P(Aa) × P(Bb)")
        print("        = 1/2 × 1/2")
        print("        = 1/4 = 4/16")
        print(f"\nAnswer: 1/4 = {1/4:.4f} = 25%\n")

        contributing_genotypes = ["AaBb"]

    elif query_type == "Homozygous at least one locus":
        print("Question: Probability of being homozygous at one or both loci?\n")
        print("--- Solution ---")
        print("Easier to use complement: 1 - P(heterozygous at both)\n")
        print("P(Aa) = 1/2, P(Bb) = 1/2")
        print("P(AaBb) = 1/2 × 1/2 = 1/4 = 4/16")
        print("\nP(homozygous at ≥1 locus) = 1 - P(AaBb)")
        print("                           = 1 - 4/16")
        print("                           = 12/16 = 3/4")
        print(f"\nAnswer: 3/4 = {3/4:.4f} = 75%\n")

        for gA in ["AA", "Aa", "aa"]:
            for gB in ["BB", "Bb", "bb"]:
                genotype = gA + gB
                if genotype != "AaBb":
                    contributing_genotypes.append(genotype)

    # Draw visualizations
    if contributing_genotypes:
        fig_punnett, actual_count = draw_punnett_square_fixed(
            highlight_cells=contributing_genotypes
        )
        print(f"Punnett Square: {actual_count}/16 cells highlighted")
        plt.show()

        fig_branch = draw_branch_diagram(
            highlight_genotypes=contributing_genotypes
        )
        print("\nBranch Diagram: Yellow boxes show all genotypes for this query")
        plt.show()


def widget():
    """Create the interactive controls for Part 4."""
    return widgets.interactive(
        complex_query,
        query_type=widgets.Dropdown(
            options=[
                "At least one dominant (A_ or B_)",
                "Exactly one dominant trait",
                "Both recessive (aabb)",
                "Heterozygous at both loci (AaBb)",
                "Homozygous at least one locus",
            ],
            value="At least one dominant (A_ or B_)",
            description="Query:",
            style={"description_width": "150px"},
            layout=widgets.Layout(width="500px"),
        ),
    )
