import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle
from math import comb
import ipywidgets as widgets
from IPython.display import display


def polygenic_inheritance_widget():

    def flower(ax, x, y, color, size=.34):
        for a in np.linspace(0, 2*np.pi, 6, endpoint=False):
            ax.add_patch(
                Ellipse(
                    (x + size*.65*np.cos(a),
                     y + size*.65*np.sin(a)),
                    size,
                    size*.65,
                    angle=np.degrees(a),
                    facecolor=color,
                    edgecolor='#69445b',
                    lw=.6
                )
            )

        ax.add_patch(
            Circle((x, y), size*.19, color='#e8bd68')
        )

    def garden(loci=3, offspring=100, trial=0):

        rng = np.random.default_rng()

        # Each heterozygous parent transmits one allele per locus.
        maternal = rng.integers(0, 2, size=(offspring, loci))
        paternal = rng.integers(0, 2, size=(offspring, loci))

        genotypes = maternal + paternal  # 0 = aa, 1 = Aa, 2 = AA
        scores = genotypes.sum(axis=1)

        classes = np.arange(2*loci + 1)

        observed = np.bincount(
            scores, minlength=len(classes)
        )

        expected = offspring * np.array([
            comb(2*loci, int(k)) / 2**(2*loci)
            for k in classes
        ])

        colors = plt.cm.RdPu(.12 + .82*classes/(2*loci))

        # Random sequential placement of flowers.
        width = np.sqrt(offspring * 1.65 * 1.35)
        height = width / 1.35

        positions = []

        while len(positions) < offspring:
            candidate = rng.uniform([0, 0], [width, height])

            if not positions or np.all(
                np.sum(
                    (np.asarray(positions) - candidate)**2,
                    axis=1
                ) >= .85**2
            ):
                positions.append(candidate)

        # Create figure.
        fig, (ax, hist) = plt.subplots(
            1, 2,
            figsize=(14, 6),
            gridspec_kw={'width_ratios': [1, 1.15]},
            layout='constrained'
        )

        # Draw flowers.
        for (x, y), score in zip(positions, scores):
            flower(ax, x, y, colors[score], size=.48)

        ax.set(
            xlim=(-.65, width+.65),
            ylim=(-.65, height+.65),
            aspect='equal'
        )

        ax.axis('off')
        ax.set_title(f'F₂ garden | {offspring} flowers')

        # Observed phenotype distribution.
        hist.bar(
            classes,
            observed,
            color=colors,
            edgecolor='#69445b',
            label='Observed'
        )

        # Expected phenotype distribution.
        hist.scatter(
            classes,
            expected,
            marker='D',
            color='#333333',
            s=32,
            zorder=3,
            label='Expected'
        )

        hist.set(
            xlabel='Number of pigment-contributing alleles',
            ylabel='Number of flowers',
            xticks=classes,
            title='Pigmentation distribution'
        )

        hist.legend(frameon=False)
        hist.spines[['top', 'right']].set_visible(False)

        plt.show()
        plt.close(fig)

        parent = ''.join(
            chr(65+i) + chr(97+i)
            for i in range(loci)
        )

        print(
            f'Cross: {parent} × {parent} | '
            f'Total flowers: {observed.sum()}'
        )

    # Widget controls.
    loci_slider = widgets.IntSlider(
        value=3,
        min=1,
        max=6,
        description="Loci",
        continuous_update=False
    )

    flower_slider = widgets.IntSlider(
        value=100,
        min=10,
        max=500,
        step=10,
        description="Flowers",
        continuous_update=False
    )

    repeat_button = widgets.Button(
        description="Repeat cross",
        icon="refresh",
        button_style="success"
    )

    # Hidden widget used to trigger a new simulation.
    trial = widgets.IntText(value=0)

    def repeat_cross(button):
        trial.value += 1

    repeat_button.on_click(repeat_cross)

    # Connect controls to the garden function.
    output = widgets.interactive_output(
        garden,
        {
            "loci": loci_slider,
            "offspring": flower_slider,
            "trial": trial
        }
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        loci_slider,
        flower_slider,
        repeat_button,
        output
    ])

    return widget