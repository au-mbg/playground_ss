import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, PathPatch
from matplotlib.path import Path
import ipywidgets as widgets
from IPython.display import display, Math, Markdown


def mouse_recombination_widget():

    gametes = [
        'ABC', 'abc',
        'Abc', 'aBC',
        'ABc', 'abC',
        'AbC', 'aBc'
    ]

    classes = [
        'Parental',
        'SCO A–B',
        'SCO B–C',
        'DCO'
    ]

    colors = ['#7296bc', '#d4a25f', '#76a18a', '#ad83b7']
    origins = ['#628fbe', '#d99b60']

    # --------------------------------------------------
    # Draw mouse phenotype
    # --------------------------------------------------

    def draw_mouse(ax, g, title=''):

        fur = '#41434b' if g[0] == 'A' else '#f5f2eb'
        large = g[1] == 'B'
        long = g[2] == 'C'

        if long:
            tail = [
                (-.55, -.1), (-1.35, -.5),
                (-1.5, .65), (-1.0, .6)
            ]
        else:
            tail = [
                (-.55, -.1), (-.8, -.3),
                (-.95, -.1), (-.9, .05)
            ]

        ax.add_patch(
            PathPatch(
                Path(tail, [Path.MOVETO] + [Path.CURVE4]*3),
                facecolor='none',
                edgecolor='#cf969b',
                lw=2.5
            )
        )

        # Body and head
        ax.add_patch(
            Ellipse((0, 0), 1.35, .85,
                    fc=fur, ec='#929298')
        )

        ax.add_patch(
            Circle((.65, .18), .39,
                   fc=fur, ec='#929298')
        )

        # Ears
        for x, y, r in [
            (.86, .5, .21 if large else .11),
            (.43, .53, .28 if large else .14)
        ]:

            ax.add_patch(
                Circle((x, y), r, fc=fur, ec='#929298')
            )

            ax.add_patch(
                Circle((x, y), r*.62, fc='#d9a1a9', ec='none')
            )

        # Eye
        ax.add_patch(
            Circle(
                (.78, .23), .045,
                fc='white' if g[0] == 'A' else '#333333'
            )
        )

        # Nose
        ax.add_patch(
            Circle((1.02, .08), .065, fc='#d895a2')
        )

        # Feet
        for x in [-.3, .55]:

            ax.add_patch(
                Ellipse((x, -.4), .35, .13, fc='#d895a2')
            )

        ax.set(
            xlim=(-1.6, 1.2),
            ylim=(-.6, .95),
            aspect='equal',
            title=title
        )

        ax.axis('off')

    # --------------------------------------------------
    # Draw chromosome
    # --------------------------------------------------

    def chromosome(ax, g, y, x, bounds, tester=False):

        for j, allele in enumerate(g):

            color = (
                '#999999' if tester
                else origins[int(allele.islower())]
            )

            ax.plot(
                bounds[j:j+2], [y, y],
                color=color,
                lw=9,
                solid_capstyle='butt'
            )

            ax.plot(x[j], y, 'o', color='white', ms=4)

            ax.text(
                x[j], y+.18, allele,
                ha='center',
                va='bottom',
                weight='bold'
            )

    # --------------------------------------------------
    # Calculate theoretical probabilities
    # --------------------------------------------------

    def probabilities(d1, d2):

        # Inverse Haldane mapping function
        r1, r2 = (
            1 - np.exp(-2 * np.array([d1, d2]) / 100)
        ) / 2

        # Combined probabilities of recombinant classes
        parental = (1-r1) * (1-r2)
        sco_ab = r1 * (1-r2)
        sco_bc = (1-r1) * r2
        dco = r1 * r2

        class_probs = np.array([
            parental,
            sco_ab,
            sco_bc,
            dco
        ])

        # Each class contains two reciprocal gametes
        p = np.repeat(class_probs, 2) / 2

        return p

    # --------------------------------------------------
    # Render widget output
    # --------------------------------------------------

    def render(*args):

        p = probabilities(
            distance1.value,
            distance2.value
        )

        percentages = 100 * p


        with output:

            output.clear_output(wait=True)

            # ------------------------------------------
            # Testcross and theoretical distribution
            # ------------------------------------------

            fig = plt.figure(
                figsize=(11, 7),
                layout='constrained'
            )

            gs = fig.add_gridspec(
                3, 8,
                height_ratios=[1.2, 1.15, 2.4]
            )

            # Testcross mice
            draw_mouse(
                fig.add_subplot(gs[0, :4]),
                'ABC',
                'F1: ABC/abc'
            )

            draw_mouse(
                fig.add_subplot(gs[0, 4:]),
                'abc',
                'Tester: abc/abc'
            )

            # Homologous chromosomes
            ax = fig.add_subplot(gs[1, :])

            x = np.array([
                0,
                max(distance1.value, 5),
                max(distance1.value, 5)
                + max(distance2.value, 5)
            ], dtype=float)

            x = .1 + .8*x/200

            bounds = [
                .02,
                (x[0]+x[1])/2,
                (x[1]+x[2])/2,
                .98
            ]

            chromosome(ax, 'ABC', .65, x, bounds)
            chromosome(ax, 'abc', 0, x, bounds)

            ax.set(
                xlim=(0, 1),
                ylim=(-.25, 1.05),
                title=(
                    f'F1 homologs (schematic) | '
                    f'A–B: {distance1.value} cM | '
                    f'B–C: {distance2.value} cM'
                )
            )

            ax.axis('off')

            # ------------------------------------------
            # Theoretical bar plot
            # ------------------------------------------

            ax = fig.add_subplot(gs[2, :])

            bar_colors = [
                colors[j//2] if show_classes.value
                else colors[0]
                for j in range(8)
            ]

            bars = ax.bar(
                gametes,
                percentages,
                color=bar_colors
            )

            ax.bar_label(
                bars,
                labels=[f"{v:.2f}%" for v in percentages],
                padding=3,
                fontsize=9
            )

            ax.set_ylim(0, 58)

            ax.set(
                ylabel="Expected offspring (%)",
                xlabel="Gametic contribution from F1"
            )

            # Legend
            if show_classes.value:

                from matplotlib.patches import Patch

                handles = [
                    Patch(color=c, label=label)
                    for c, label in zip(colors, classes)
                ]

                ax.legend(
                    handles=handles,
                    loc='upper right',
                    frameon=False
                )

            display(fig)
            plt.close(fig)

            # ------------------------------------------
            # Table of offspring phenotypes
            # ------------------------------------------

            rows = [
                '| Offspring genotype | Phenotype | '
                'Expected frequency |'
                + (' Class |' if show_classes.value else ''),

                '|---|---|---:|'
                + ('---|' if show_classes.value else '')
            ]

            for j, h in enumerate(gametes):

                phenotype = ', '.join([
                    'Black fur' if h[0] == 'A' else 'White fur',
                    'large ears' if h[1] == 'B' else 'small ears',
                    'long tail' if h[2] == 'C' else 'short tail'
                ])

                rows.append(
                    f'| {h}/abc | {phenotype} | '
                    f'{percentages[j]:.2f}% |'
                    + (
                        f' {classes[j//2]} |'
                        if show_classes.value else ''
                    )
                )

            display(Markdown('\n'.join(rows)))



        # --------------------------------------------------
    # Widget controls
    # --------------------------------------------------

    style = {'description_width': 'initial'}

    distance1 = widgets.IntSlider(
        value=15,
        min=0,
        max=100,
        description='A–B (cM)',
        continuous_update=False,
        style=style
    )

    distance2 = widgets.IntSlider(
        value=8,
        min=0,
        max=100,
        description='B–C (cM)',
        continuous_update=False,
        style=style
    )

    show_classes = widgets.Checkbox(
        value=True,
        description='Show recombinant classes'
    )

    output = widgets.Output()

    for w in [
        distance1,
        distance2,
        show_classes
    ]:
        w.observe(render, names='value')

    render()

    return widgets.VBox([
        distance1,
        distance2,
        show_classes,
        output
    ])