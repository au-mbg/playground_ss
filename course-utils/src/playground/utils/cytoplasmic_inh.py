import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import (
    Ellipse, Circle, FancyBboxPatch, PathPatch, Rectangle
)
from matplotlib.path import Path
from matplotlib.colors import LinearSegmentedColormap
import ipywidgets as widgets


def chloroplast_inheritance_widget():

    cmap = LinearSegmentedColormap.from_list(
        'leaf', ['#f5efd8', '#b6cb83', '#26733d']
    )

    def develop_leaf(functional=50, chloroplasts=8, divisions=8, trial=0):

        rng = np.random.default_rng()

        N = chloroplasts
        initial = int(round(N * functional / 100))

        levels = [np.array([initial])]

        # Replication and random segregation of chloroplasts.
        for _ in range(divisions):
            g = levels[-1]

            a = rng.hypergeometric(
                2*g, 2*(N-g), N
            )

            levels.append(
                np.column_stack((a, 2*g-a)).ravel()
            )

        # Create figure.
        fig, (tree, leaf) = plt.subplots(
            1, 2,
            figsize=(14, 7),
            layout='constrained'
        )

        # Draw the early cell lineage.
        depth = min(3, divisions)

        for d in range(depth+1):
            for i, g in enumerate(levels[d]):

                x = (i+.5) / 2**d
                y = 1-d*.25

                # Connect daughter cells to their parent.
                if d:
                    tree.plot(
                        [(i//2+.5)/2**(d-1), x],
                        [y+.25, y],
                        color='#9aa79b',
                        zorder=0
                    )

                # Draw the cell.
                tree.add_patch(
                    FancyBboxPatch(
                        (x-.052, y-.075),
                        .104,
                        .15,
                        boxstyle='round,pad=0.005,rounding_size=0.02',
                        facecolor=cmap(g/N),
                        edgecolor='#62765e',
                        lw=1
                    )
                )

                # Draw the nucleus.
                tree.add_patch(
                    Circle((x, y), .013, color='#a99ac5')
                )

                # Draw individual chloroplasts.
                for j in range(N):

                    theta = 2*np.pi*j/N

                    tree.add_patch(
                        Ellipse(
                            (x+.036*np.cos(theta),
                             y+.052*np.sin(theta)),
                            .012,
                            .008,
                            angle=np.degrees(theta),
                            facecolor='#236b38' if j < g else '#fff8df',
                            edgecolor='#77856a',
                            lw=.3
                        )
                    )

                tree.text(
                    x, y-.09,
                    f'{g}/{N}',
                    ha='center',
                    va='top',
                    fontsize=8
                )

        tree.set(
            xlim=(0, 1),
            ylim=(.08, 1.13),
            title='Early cell lineage | Wild-type chloroplasts / total'
        )

        tree.axis('off')

        # Map each cell lineage to a tissue region.
        regions = [(0., 0., 1., 1.)]

        for d in range(divisions):

            new = []

            for x, y, w, h in regions:

                if d % 2 == 0:
                    new.extend([
                        (x, y, w/2, h),
                        (x+w/2, y, w/2, h)
                    ])

                else:
                    new.extend([
                        (x, y, w, h/2),
                        (x, y+h/2, w, h/2)
                    ])

            regions = new

        # Create the leaf outline.
        path = Path(
            [
                (0.5, .04),
                (.02, .24),
                (.02, .65),
                (.5, .98),
                (.98, .65),
                (.98, .24),
                (.5, .04)
            ],
            [Path.MOVETO] + [Path.CURVE4]*6
        )

        outline = PathPatch(
            path,
            facecolor='none',
            edgecolor='#52734d',
            lw=2,
            zorder=3
        )

        leaf.add_patch(outline)

        # Colour tissue regions according to chloroplast composition.
        for (x, y, w, h), g in zip(regions, levels[-1]):

            r = Rectangle(
                (x, y),
                w+.0001,
                h+.0001,
                facecolor=cmap(g/N),
                edgecolor='none'
            )

            leaf.add_patch(r)
            r.set_clip_path(outline)

        # Draw the central leaf vein.
        leaf.plot(
            [.5, .5],
            [-.04, .96],
            color='#6e9160',
            lw=2,
            alpha=.8
        )

        # Draw the secondary leaf veins.
        for y in np.linspace(.2, .7, 5):

            for side in [-1, 1]:

                line, = leaf.plot(
                    [.5, .5+side*.36],
                    [y, y+.18],
                    color='#b7c99a',
                    lw=1,
                    alpha=.7
                )

                line.set_clip_path(outline)

        leaf.set(
            xlim=(-.02, 1.02),
            ylim=(-.06, 1.02),
            aspect='equal',
            title=f'Developed tissue | {2**divisions} simulated cells'
        )

        leaf.axis('off')

        plt.show()
        plt.close(fig)

        # Calculate the final cell populations.
        g = levels[-1]

        wildtype_homoplasmic = np.mean(g == N)
        heteroplasmic = np.mean((g > 0) & (g < N))
        mutant_homoplasmic = np.mean(g == 0)

        print(
            f'Initial wild-type chloroplasts: '
            f'{initial}/{N} ({initial/N:.0%})'
        )

        print(
            f'Wild-type homoplasmic: {wildtype_homoplasmic:.1%} | '
            f'Heteroplasmic: {heteroplasmic:.1%} | '
            f'Mutant homoplasmic: {mutant_homoplasmic:.1%}'
        )

    # Widget controls.
    functional_slider = widgets.IntSlider(
        value=50,
        min=0,
        max=100,
        step=5,
        description='Wild-type %',
        continuous_update=False,
        style={'description_width': 'initial'}
    )

    chloroplast_slider = widgets.IntSlider(
        value=8,
        min=4,
        max=24,
        step=4,
        description='Chloroplasts',
        continuous_update=False,
        style={'description_width': 'initial'}
    )

    division_slider = widgets.IntSlider(
        value=8,
        min=3,
        max=10,
        description='Divisions',
        continuous_update=False,
        style={'description_width': 'initial'}
    )

    repeat_button = widgets.Button(
        description='Grow another leaf',
        icon='refresh',
        button_style='success'
    )

    # Hidden widget used to trigger a new simulation.
    trial = widgets.IntText(value=0)

    def repeat_development(button):
        trial.value += 1

    repeat_button.on_click(repeat_development)

    # Connect controls to the simulation.
    output = widgets.interactive_output(
        develop_leaf,
        {
            'functional': functional_slider,
            'chloroplasts': chloroplast_slider,
            'divisions': division_slider,
            'trial': trial
        }
    )

    # Combine everything into a single widget.
    widget = widgets.VBox([
        functional_slider,
        chloroplast_slider,
        division_slider,
        repeat_button,
        output
    ])

    return widget