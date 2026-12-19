import matplotlib.pyplot as plt
import ipywidgets as widgets
import pandas as pd

from matplotlib.patches import Rectangle
from IPython.display import display, clear_output


def gene_duplication_widget():

    gene_color = "#4477AA"

    # ==========================================
    # Reference genome
    # ==========================================

    reference_chromosomes = [
        ["A", "B", "X", "D", "E"],
        ["F", "G", "H", "I"],
        ["J", "K", "L"]
    ]

    original_region = [
        ("A", 120000, 123000, 1),
        ("B", 128000, 131000, -1),
        ("X", 136000, 138000, 1),
        ("D", 143000, 146000, 1),
        ("E", 152000, 155000, -1)
    ]

    original_exons = [
        (0, 250),
        (800, 1100),
        (1750, 2000)
    ]

    # ==========================================
    # Simulated genomic data
    # ==========================================

    data = {

        "Species A": {

            "chromosomes": [
                ["A", "B", "X", "D", "E"],
                ["F", "G", "H", "I"],
                ["J", "K", "L"],
                ["A′", "B′", "X′", "D′", "E′"],
                ["F′", "G′", "H′", "I′"],
                ["J′", "K′", "L′"]
            ],

            "size": 480000000,
            "genes": 24800,
            "chrom": 4,

            "region": [
                (gene + "′", start, end, strand)
                for gene, start, end, strand
                in original_region
            ],

            "exons": original_exons
        },

        "Species B": {

            "chromosomes": [
                ["A", "B", "X", "D", "E"],
                ["F", "G", "H", "I"],
                ["J", "K", "B′", "X′", "D′", "L"]
            ],

            "size": 240018000,
            "genes": 12403,
            "chrom": 3,

            "region": [
                ("K", 340000, 343000, 1),
                ("B′", 348000, 351000, -1),
                ("X′", 356000, 358000, 1),
                ("D′", 363000, 366000, 1),
                ("L", 372000, 375000, -1)
            ],

            "exons": original_exons
        },

        "Species C": {

            "chromosomes": [
                ["A", "B", "X", "D", "E"],
                ["F", "G", "X′", "H", "I"],
                ["J", "K", "L"]
            ],

            "size": 240000800,
            "genes": 12401,
            "chrom": 2,

            "region": [
                ("F", 580000, 583000, -1),
                ("G", 588000, 591000, 1),
                ("X′", 596000, 596800, 1),
                ("H", 603000, 606000, -1),
                ("I", 612000, 615000, 1)
            ],

            "exons": [
                (0, 800)
            ]
        }
    }

    # ==========================================
    # Widget controls
    # ==========================================

    selector = widgets.ToggleButtons(
        options=list(data.keys()),
        description="Species:",
        style={"description_width": "initial"}
    )

    genome_button = widgets.Button(
        description="1. Comparative genome analysis",
        layout=widgets.Layout(width="100%"),
        icon="search"
    )

    region_button = widgets.Button(
        description="2. Genomic region comparison",
        layout=widgets.Layout(width="100%"),
        icon="search"
    )

    structure_button = widgets.Button(
        description="3. Gene structure analysis",
        layout=widgets.Layout(width="100%"),
        icon="search"
    )

    clear_button = widgets.Button(
        description="Clear results",
        layout=widgets.Layout(width="100%"),
        icon="refresh"
    )

    genome_output = widgets.Output()
    region_output = widgets.Output()
    structure_output = widgets.Output()

    # ==========================================
    # Helper: draw chromosome maps
    # ==========================================

    def draw_genome(ax, chromosomes, title):

        for i, genes in enumerate(chromosomes):

            y = -i

            # Chromosome backbone

            ax.plot(
                [0, len(genes)],
                [y, y],
                color="#CCCCCC",
                linewidth=14,
                solid_capstyle="round",
                zorder=1
            )

            # Annotated genes

            for j, gene in enumerate(genes):

                rect = Rectangle(
                    (j + 0.1, y - 0.22),
                    0.8,
                    0.44,
                    facecolor=gene_color,
                    edgecolor="white",
                    linewidth=1,
                    zorder=2
                )

                ax.add_patch(rect)

                ax.text(
                    j + 0.5,
                    y,
                    gene,
                    ha="center",
                    va="center",
                    color="white",
                    fontsize=12,
                    zorder=3
                )

            # Chromosome label

            ax.text(
                -0.3,
                y,
                f"Chr. {i + 1}",
                ha="right",
                va="center",
                fontsize=11
            )

        ax.set_xlim(-1.5, 6.7)

        ax.set_ylim(
            -len(chromosomes) + 0.4,
            0.6
        )

        ax.set_title(
            title,
            loc="left",
            fontsize=14
        )

        ax.axis("off")

    # ==========================================
    # Analysis 1: Comparative genome analysis
    # ==========================================

    def compare_genomes(button=None):

        species = selector.value
        d = data[species]

        chromosomes = d["chromosomes"]

        with genome_output:

            clear_output(wait=True)

            display(widgets.HTML(
                f"<h3>Comparative genome analysis — "
                f"{species}</h3>"
            ))

            # Draw reference and investigated genomes

            fig, axes = plt.subplots(
                2, 1,
                figsize=(
                    10,
                    0.65 * (
                        len(reference_chromosomes)
                        + len(chromosomes)
                    ) + 1.5
                ),
                gridspec_kw={
                    "height_ratios": [
                        len(reference_chromosomes),
                        len(chromosomes)
                    ]
                },
                layout="constrained"
            )

            draw_genome(
                axes[0],
                reference_chromosomes,
                "Reference species"
            )

            draw_genome(
                axes[1],
                chromosomes,
                species
            )

            display(fig)
            plt.close(fig)

            # General genome characteristics

            genome_stats = pd.DataFrame({

                "Reference species": [
                    3,
                    "240",
                    12400
                ],

                species: [
                    len(chromosomes),
                    "480" if species == "Species A"
                    else "≈ 240",
                    d["genes"]
                ]

            }, index=[
                "Chromosomes per gametic complement",
                "Genome size (Mb, 1C)",
                "Annotated gene loci (1C)"
            ])

            display(genome_stats)

            display(widgets.HTML(
                "<small>"
                "Only a selection of annotated genes is shown. "
                "Chromosome and gene lengths are schematic."
                "</small>"
            ))

    # ==========================================
    # Helper: draw genomic annotation tracks
    # ==========================================

    def draw_region(ax, region, title):

        lo = min(
            start for _, start, _, _ in region
        ) / 1000 - 2

        hi = lo + 39

        # Genomic DNA backbone

        ax.hlines(
            0,
            lo,
            hi,
            color="#888888",
            linewidth=1
        )

        # Annotated genes

        for gene, start, end, strand in region:

            start = start / 1000
            end = end / 1000

            if strand == 1:

                tail = start
                head = end

            else:

                tail = end
                head = start

            ax.arrow(
                tail,
                0,
                head - tail,
                0,
                width=0.13,
                head_width=0.30,
                head_length=min(
                    0.55,
                    (end - start) * 0.35
                ),
                length_includes_head=True,
                facecolor=gene_color,
                edgecolor=gene_color
            )

            ax.text(
                (start + end) / 2,
                0.25,
                f"Gene {gene}",
                ha="center",
                va="bottom",
                fontsize=11
            )

        ax.set_xlim(lo, hi)
        ax.set_ylim(-0.4, 0.7)

        ax.set_yticks([])

        ax.set_xlabel(
            "Genomic coordinate (kb)"
        )

        ax.set_title(
            title,
            loc="left",
            fontsize=12
        )

        for spine in ["top", "right", "left"]:

            ax.spines[spine].set_visible(False)

    # ==========================================
    # Analysis 2: Genomic region comparison
    # ==========================================

    def compare_regions(button=None):

        species = selector.value
        d = data[species]

        with region_output:

            clear_output(wait=True)

            display(widgets.HTML(
                f"<h3>Genomic region comparison — "
                f"{species}</h3>"
            ))

            fig, axes = plt.subplots(
                2, 1,
                figsize=(10, 4.5),
                layout="constrained"
            )

            draw_region(
                axes[0],
                original_region,
                "Gene X — Chromosome 1"
            )

            draw_region(
                axes[1],
                d["region"],
                f"Gene X′ — Chromosome {d['chrom']}"
            )

            display(fig)
            plt.close(fig)

    # ==========================================
    # Helper: draw exon-intron structures
    # ==========================================

    def draw_structure(ax, exons, label):

        genomic_length = exons[-1][1]

        # Genomic DNA backbone

        ax.hlines(
            0,
            0,
            genomic_length,
            color="#555555",
            linewidth=1.5
        )

        # Draw exons

        for i, (start, end) in enumerate(exons, 1):

            rect = Rectangle(
                (start, -0.15),
                end - start,
                0.30,
                facecolor=gene_color,
                edgecolor=gene_color
            )

            ax.add_patch(rect)

            ax.text(
                (start + end) / 2,
                0.25,
                f"Exon {i}",
                ha="center",
                fontsize=10
            )

        # Label introns

        for i in range(len(exons) - 1):

            intron_start = exons[i][1]
            intron_end = exons[i + 1][0]

            ax.text(
                (intron_start + intron_end) / 2,
                -0.28,
                f"Intron {i + 1}",
                ha="center",
                va="top",
                fontsize=10
            )

        ax.set_xlim(-30, 2030)
        ax.set_ylim(-0.65, 0.65)

        ax.set_yticks([])

        ax.set_xticks([
            0, 500, 1000, 1500, 2000
        ])

        ax.set_xlabel(
            "Position relative to gene start (bp)"
        )

        ax.set_title(
            label,
            loc="left",
            fontsize=12
        )

        for spine in ["top", "right", "left"]:

            ax.spines[spine].set_visible(False)

    # ==========================================
    # Helper: calculate gene structure statistics
    # ==========================================

    def gene_statistics(exons):

        genomic_length = (
            exons[-1][1] - exons[0][0]
        )

        number_of_exons = len(exons)

        number_of_introns = len(exons) - 1

        transcript_length = sum(
            end - start
            for start, end in exons
        )

        return [
            genomic_length,
            number_of_exons,
            number_of_introns,
            transcript_length
        ]

    # ==========================================
    # Analysis 3: Gene structure analysis
    # ==========================================

    def compare_structures(button=None):

        species = selector.value
        d = data[species]

        with structure_output:

            clear_output(wait=True)

            display(widgets.HTML(
                f"<h3>Gene structure analysis — "
                f"{species}</h3>"
            ))

            fig, axes = plt.subplots(
                2, 1,
                figsize=(10, 4.5),
                layout="constrained"
            )

            draw_structure(
                axes[0],
                original_exons,
                "Gene X"
            )

            draw_structure(
                axes[1],
                d["exons"],
                "Gene X′"
            )

            display(fig)
            plt.close(fig)

            # Gene structure statistics

            structure_stats = pd.DataFrame({

                "Gene X": gene_statistics(
                    original_exons
                ),

                "Gene X′": gene_statistics(
                    d["exons"]
                )

            }, index=[
                "Genomic length (bp)",
                "Number of exons",
                "Number of introns",
                "Spliced transcript length (nt)"
            ])

            display(structure_stats)

    # ==========================================
    # Clear results
    # ==========================================

    def reset_results(change=None):

        genome_output.clear_output()
        region_output.clear_output()
        structure_output.clear_output()

    # ==========================================
    # Connect widget controls
    # ==========================================

    genome_button.on_click(compare_genomes)

    region_button.on_click(compare_regions)

    structure_button.on_click(compare_structures)

    clear_button.on_click(reset_results)

    selector.observe(
        reset_results,
        names="value"
    )

    # ==========================================
    # Assemble widget
    # ==========================================

    return widgets.VBox([

        widgets.HTML(
            "<h3>Investigating gene duplication</h3>"
        ),

        selector,

        genome_button,
        genome_output,

        region_button,
        region_output,

        structure_button,
        structure_output,

        clear_button,

        widgets.HTML(
            "<small>All genomic data are simulated.</small>"
        )

    ], layout=widgets.Layout(width="100%"))