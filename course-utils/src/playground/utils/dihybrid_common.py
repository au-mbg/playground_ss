import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import ipywidgets as widgets


# ============================================================================
# PROBABILITY DEFINITIONS
# ============================================================================

locus_A_probs = {
    'AA': 1/4,
    'Aa': 2/4,
    'aa': 1/4
}

locus_B_probs = {
    'BB': 1/4,
    'Bb': 2/4,
    'bb': 1/4
}


# ============================================================================
# PUNNETT SQUARE
# ============================================================================

def draw_punnett_square_fixed(highlight_cells=None):
    """Draw a 4x4 Punnett square for AaBb × AaBb."""

    fig, ax = plt.subplots(figsize=(11, 11))

    ax.set_xlim(-1, 5)
    ax.set_ylim(-1, 5)
    ax.axis('off')

    gametes = ['AB', 'Ab', 'aB', 'ab']

    # Create genotype grid.
    genotype_grid = []

    for row_gamete in gametes:

        row = []

        for col_gamete in gametes:

            geno_A = ''.join(sorted([
                row_gamete[0],
                col_gamete[0]
            ]))

            geno_B = ''.join(sorted([
                row_gamete[1],
                col_gamete[1]
            ]))

            genotype = geno_A + geno_B
            row.append(genotype)

        genotype_grid.append(row)

    # Draw borders.
    ax.plot([0, 4], [0, 0], 'k-', linewidth=3)
    ax.plot([0, 4], [4, 4], 'k-', linewidth=3)
    ax.plot([0, 0], [0, 4], 'k-', linewidth=3)
    ax.plot([4, 4], [0, 4], 'k-', linewidth=3)

    for i in range(1, 4):

        ax.plot([i, i], [0, 4], 'k-', linewidth=1)
        ax.plot([0, 4], [i, i], 'k-', linewidth=1)

    # Label gametes.
    for i, g in enumerate(gametes):

        ax.text(
            i + 0.5, 4.3, g,
            ha='center',
            va='center',
            fontsize=16,
            weight='bold',
            color='blue',
            bbox=dict(
                boxstyle='round',
                facecolor='lightblue',
                alpha=0.7
            )
        )

        ax.text(
            -0.3, 3.5-i, g,
            ha='center',
            va='center',
            fontsize=16,
            weight='bold',
            color='blue',
            bbox=dict(
                boxstyle='round',
                facecolor='lightblue',
                alpha=0.7
            )
        )

    highlighted_count = 0

    # Fill genotypes.
    for row in range(4):

        for col in range(4):

            genotype = genotype_grid[row][col]

            should_highlight = (
                highlight_cells
                and genotype in highlight_cells
            )

            x = col
            y = 3-row

            if should_highlight:

                color = 'yellow'
                highlighted_count += 1

            else:

                color = 'white'

            rect = mpatches.Rectangle(
                (x, y),
                1,
                1,
                linewidth=0,
                facecolor=color,
                alpha=0.7
            )

            ax.add_patch(rect)

            ax.text(
                x + 0.5,
                y + 0.5,
                genotype,
                ha='center',
                va='center',
                fontsize=13,
                weight='bold'
            )

    # Figure title.
    title = 'Punnett Square: AaBb × AaBb'

    if highlight_cells:

        title += (
            f'\n{highlighted_count} cells '
            'highlighted (yellow)'
        )

    ax.set_title(
        title,
        fontsize=18,
        weight='bold',
        pad=30
    )

    # Probability information.
    info_text = "Total cells: 16\nEach cell = 1/16"

    if highlight_cells:

        info_text += (
            "\n\nSelected:\n"
            + "\n".join(highlight_cells[:4])
        )

        if len(highlight_cells) > 4:

            info_text += (
                f"\n... +{len(highlight_cells)-4} more"
            )

        info_text += (
            f"\n\nProbability:\n{highlighted_count}/16"
        )

    ax.text(
        4.5, 2,
        info_text,
        fontsize=11,
        va='center',
        bbox=dict(
            boxstyle='round',
            facecolor='lightyellow',
            alpha=0.8
        )
    )

    plt.tight_layout()

    return fig, highlighted_count


# ============================================================================
# BRANCH DIAGRAM
# ============================================================================

def draw_branch_diagram(highlight_genotypes=None):
    """Draw a forked-line diagram for AaBb × AaBb."""

    fig, ax = plt.subplots(figsize=(16, 12))

    ax.set_xlim(0, 13)
    ax.set_ylim(0, 11)
    ax.axis('off')

    # Starting point.
    ax.text(
        0.8, 5.5,
        'AaBb × AaBb',
        fontsize=13,
        weight='bold',
        ha='center',
        bbox=dict(
            boxstyle='round',
            facecolor='lightblue',
            edgecolor='black',
            linewidth=2
        )
    )

    # Locus A probabilities.
    genotypes_A = list(locus_A_probs.keys())
    probs_A = list(locus_A_probs.values())

    y_positions_A = [8.5, 5.5, 2.5]

    # Draw locus A branches.
    for geno_A, prob_A, y_A in zip(
        genotypes_A, probs_A, y_positions_A
    ):

        ax.plot(
            [1.5, 3],
            [5.5, y_A],
            'k-',
            linewidth=2
        )

        num_A, den_A = prob_A.as_integer_ratio()

        ax.text(
            3.5, y_A,
            f'{geno_A}\nP = {num_A}/{den_A}',
            fontsize=11,
            weight='bold',
            ha='center',
            va='center',
            bbox=dict(
                boxstyle='round',
                facecolor='lightyellow',
                edgecolor='black'
            )
        )

    # Locus B probabilities.
    genotypes_B = list(locus_B_probs.keys())
    probs_B = list(locus_B_probs.values())

    for geno_A, prob_A, y_A in zip(
        genotypes_A, probs_A, y_positions_A
    ):

        y_offsets = [0.8, 0, -0.8]

        for geno_B, prob_B, y_offset in zip(
            genotypes_B, probs_B, y_offsets
        ):

            y_B = y_A + y_offset

            # Draw branch from locus A to locus B.
            ax.plot(
                [4.5, 6.5],
                [y_A, y_B],
                'gray',
                linewidth=1.5,
                alpha=0.7
            )

            # Combined genotype and probability.
            combined_geno = geno_A + geno_B
            combined_prob = prob_A * prob_B

            prob_fraction = (
                f'{int(combined_prob * 16)}/16'
            )

            is_highlighted = (
                highlight_genotypes
                and combined_geno in highlight_genotypes
            )

            bgcolor = (
                'yellow' if is_highlighted else 'lightgreen'
            )

            edgecolor = (
                'red' if is_highlighted else 'black'
            )

            linewidth_box = (
                2.5 if is_highlighted else 1
            )

            num_A, den_A = prob_A.as_integer_ratio()
            num_B, den_B = prob_B.as_integer_ratio()

            # Draw locus B outcome.
            ax.text(
                7.5, y_B,
                f'{geno_B}\nP = {num_B}/{den_B}',
                fontsize=10,
                ha='center',
                va='center',
                bbox=dict(
                    boxstyle='round',
                    facecolor='lightcyan',
                    edgecolor='black'
                )
            )

            # Draw branch to final genotype.
            ax.plot(
                [8.5, 9.5],
                [y_B, y_B],
                'gray',
                linewidth=1.5,
                alpha=0.7
            )

            # Product rule calculation.
            prob_calc = (
                f'P = {num_A}/{den_A} × '
                f'{num_B}/{den_B} = {prob_fraction}'
            )

            ax.text(
                11, y_B,
                f'{combined_geno}\n{prob_calc}',
                fontsize=10,
                ha='center',
                va='center',
                weight=(
                    'bold' if is_highlighted else 'normal'
                ),
                bbox=dict(
                    boxstyle='round',
                    facecolor=bgcolor,
                    edgecolor=edgecolor,
                    linewidth=linewidth_box,
                    alpha=0.8
                )
            )

    # Section labels.
    ax.text(
        3.5, 10,
        'Locus A\n(Aa × Aa)',
        fontsize=12,
        ha='center',
        weight='bold',
        bbox=dict(
            boxstyle='round',
            facecolor='lavender',
            edgecolor='blue',
            linewidth=2
        )
    )

    ax.text(
        7.5, 10,
        'Locus B\n(Bb × Bb)',
        fontsize=12,
        ha='center',
        weight='bold',
        bbox=dict(
            boxstyle='round',
            facecolor='lavender',
            edgecolor='blue',
            linewidth=2
        )
    )

    ax.text(
        11, 10,
        'Final Genotype\n(Product Rule)',
        fontsize=12,
        ha='center',
        weight='bold',
        bbox=dict(
            boxstyle='round',
            facecolor='lightcoral',
            edgecolor='red',
            linewidth=2
        )
    )

    ax.set_title(
        'Branch Diagram (Forked-Line Method): AaBb × AaBb\n'
        'Follow branches left → right, multiply probabilities',
        fontsize=16,
        weight='bold',
        pad=20
    )

    plt.tight_layout()

    return fig


# ============================================================================
# INTERACTIVE DIHYBRID INHERITANCE WIDGET
# ============================================================================

def dihybrid_inheritance_widget():

    # Generate all possible genotype combinations.
    genotypes = [
        geno_A + geno_B
        for geno_A in locus_A_probs
        for geno_B in locus_B_probs
    ]

    # Genotype selection.
    genotype_selector = widgets.SelectMultiple(
        options=genotypes,
        value=(),
        description='Genotypes',
        rows=9,
        style={'description_width': 'initial'}
    )

    # Visualisation method.
    diagram_selector = widgets.ToggleButtons(
        options=[
            'Punnett square',
            'Branch diagram',
            'Both'
        ],
        value='Punnett square',
        description='Method',
        style={'description_width': 'initial'}
    )

    # Update visualisations.
    def update(selected_genotypes, method):

        selected_genotypes = list(selected_genotypes)

        if method in ['Punnett square', 'Both']:

            fig, count = draw_punnett_square_fixed(
                highlight_cells=selected_genotypes
            )

            plt.show()
            plt.close(fig)

        if method in ['Branch diagram', 'Both']:

            fig = draw_branch_diagram(
                highlight_genotypes=selected_genotypes
            )

            plt.show()
            plt.close(fig)

        # Calculate combined probability.
        if selected_genotypes:

            probability = sum(
                locus_A_probs[g[:2]] *
                locus_B_probs[g[2:]]
                for g in selected_genotypes
            )

            print(
                'Selected genotypes: '
                + ', '.join(selected_genotypes)
            )

            print(
                f'Combined probability: '
                f'{int(probability * 16)}/16 '
                f'({probability:.2%})'
            )

    # Connect controls to the visualisation.
    output = widgets.interactive_output(
        update,
        {
            'selected_genotypes': genotype_selector,
            'method': diagram_selector
        }
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        genotype_selector,
        diagram_selector,
        output
    ])

    return widget