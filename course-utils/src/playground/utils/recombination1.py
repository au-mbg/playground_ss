import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.collections import LineCollection
import ipywidgets as widgets
from IPython.display import display, Markdown


def crossing_over_widget():

    # --------------------------------------------------
    # Configuration
    # --------------------------------------------------

    parental = ['ABC', 'ABC', 'abc', 'abc']

    colors = {
        'upper': '#628fbe',
        'lower': '#d99b60'
    }

    class_colors = {
        'Parental': '#7296bc',
        'SCO A–B': '#d4a25f',
        'SCO B–C': '#76a18a',
        'DCO': '#ad83b7'
    }

    loci = [1, 3, 5]
    boundaries = [0, 2, 4, 6]
    y_positions = [3.6, 2.8, 1.6, 0.8]

    # --------------------------------------------------
    # Identify recombinant class
    # --------------------------------------------------

    def classify(g):

        if g in ['ABC', 'abc']:
            return 'Parental'

        if g in ['Abc', 'aBC']:
            return 'SCO A–B'

        if g in ['ABc', 'abC']:
            return 'SCO B–C'

        return 'DCO'

    def allele_color(allele):

        return (
            colors['upper']
            if allele.isupper()
            else colors['lower']
        )

    # --------------------------------------------------
    # Define crossover events
    # --------------------------------------------------

    def get_events():

        if crossover_type.value == 'none':
            return []

        if crossover_type.value == 'AB':
            return [(1, 2, 1)]

        if crossover_type.value == 'BC':
            return [(1, 2, 2)]

        return [(1, 2, 1), (1, 2, 2)]

    # --------------------------------------------------
    # Exchange chromosome segments
    # --------------------------------------------------

    def exchange(chromatids, event):

        i, j, position = event

        segment_i = chromatids[i][position:]
        segment_j = chromatids[j][position:]

        chromatids[i][position:] = segment_j
        chromatids[j][position:] = segment_i

        return chromatids

    def get_chromatids(events, completed):

        chromatids = [list(g) for g in parental]

        for event in events[:completed]:
            chromatids = exchange(chromatids, event)

        return [''.join(g) for g in chromatids]

    # --------------------------------------------------
    # Draw a straight chromatid
    # --------------------------------------------------

    def draw_chromatid(ax, genotype, y):

        for j, allele in enumerate(genotype):

            ax.plot(
                boundaries[j:j+2],
                [y, y],
                color=allele_color(allele),
                linewidth=13,
                solid_capstyle='butt'
            )

            ax.plot(
                loci[j],
                y,
                'o',
                color='white',
                markersize=5,
                zorder=5
            )

            ax.text(
                loci[j],
                y + 0.23,
                allele,
                ha='center',
                va='bottom',
                fontsize=14,
                fontweight='bold'
            )

    # --------------------------------------------------
    # Draw chromatids during crossing over
    # --------------------------------------------------

    def draw_crossing_chromatids(
        ax, chromatids, event
    ):

        i, j, position = event

        crossover_x = boundaries[position]

        y1 = y_positions[i]
        y2 = y_positions[j]

        # Width of the curved crossover region
        transition = 0.65

        x = np.sort(np.unique(np.concatenate([
            np.linspace(0, 6, 601),
            boundaries
        ])))

        t = np.clip(
            (
                x - (crossover_x - transition)
            ) / (2 * transition),
            0,
            1
        )

        # Smooth transition between the chromatids
        smooth = t**2 * (3 - 2*t)

        # Draw the two participating chromatids
        for start, end in [(i, j), (j, i)]:

            y_start = y_positions[start]
            y_end = y_positions[end]

            y = (
                y_start
                + (y_end - y_start) * smooth
            )

            points = np.column_stack([x, y])

            segments = np.stack(
                [points[:-1], points[1:]],
                axis=1
            )

            segment_colors = []

            for x_mid in (x[:-1] + x[1:]) / 2:

                locus_index = min(
                    int(x_mid // 2),
                    2
                )

                # The path follows one chromatid
                # before the crossover and the
                # other chromatid afterwards.
                source = (
                    start
                    if x_mid < crossover_x
                    else end
                )

                allele = chromatids[source][
                    locus_index
                ]

                segment_colors.append(
                    allele_color(allele)
                )

            collection = LineCollection(
                segments,
                colors=segment_colors,
                linewidths=13,
                capstyle='butt',
                zorder=3
            )

            ax.add_collection(collection)

            # Draw allele markers along the path
            for k, locus_x in enumerate(loci):

                locus_y = np.interp(
                    locus_x,
                    x,
                    y
                )

                source = (
                    start
                    if locus_x < crossover_x
                    else end
                )

                allele = chromatids[source][k]

                ax.plot(
                    locus_x,
                    locus_y,
                    'o',
                    color='white',
                    markersize=5,
                    zorder=5
                )

                ax.text(
                    locus_x,
                    locus_y + 0.23,
                    allele,
                    ha='center',
                    va='bottom',
                    fontsize=14,
                    fontweight='bold',
                    zorder=6
                )

        # Highlight the crossover position
        ax.scatter(
            crossover_x,
            (y1 + y2) / 2,
            s=280,
            facecolors='none',
            edgecolors='#b94d62',
            linewidths=2,
            zorder=7
        )

        ax.annotate(
            'Crossover site',
            xy=(
                crossover_x,
                (y1 + y2) / 2
            ),
            xytext=(crossover_x, 4.65),
            ha='center',
            fontsize=12,
            color='#b94d62',
            fontweight='bold',
            arrowprops={
                'arrowstyle': '->',
                'color': '#b94d62',
                'linewidth': 1.5
            }
        )

    # --------------------------------------------------
    # Highlight exchanged segments
    # --------------------------------------------------

    def highlight_segment(ax, event):

        i, j, position = event

        x_start = boundaries[position]

        for index in [i, j]:

            y = y_positions[index]

            ax.plot(
                [x_start, 6],
                [y - 0.22, y - 0.22],
                color='#b94d62',
                linewidth=1.5
            )

            ax.plot(
                [x_start, x_start],
                [y - 0.22, y - 0.12],
                color='#b94d62',
                linewidth=1.5
            )

            ax.plot(
                [6, 6],
                [y - 0.22, y - 0.12],
                color='#b94d62',
                linewidth=1.5
            )

            ax.text(
                (x_start + 6) / 2,
                y - 0.31,
                'Exchanged segment',
                ha='center',
                va='top',
                fontsize=9,
                color='#b94d62'
            )

    # --------------------------------------------------
    # Scenario-specific explanations
    # --------------------------------------------------

    def final_explanation():

        scenario = crossover_type.value

        if scenario == 'none':

            return (
                "**No crossing over:** All four "
                "chromatids retain their original "
                "parental allele combinations."
            )

        if scenario == 'AB':

            return (
                "**Single crossover between A and B:** "
                "The segment containing genes B and C "
                "is exchanged between two non-sister "
                "chromatids. This produces the recombinant "
                "allele combinations **Abc** and **aBC**. "
                "The other two chromatids remain parental."
            )

        if scenario == 'BC':

            return (
                "**Single crossover between B and C:** "
                "The segment containing gene C is exchanged "
                "between two non-sister chromatids. "
                "This produces the recombinant allele "
                "combinations **ABc** and **abC**. "
                "The other two chromatids remain parental."
            )

        return (
            "**Double crossover:** The first crossover "
            "exchanges the segment containing B and C. "
            "The second crossover exchanges the segment "
            "containing C again.\n\n"
            "The original association between the two "
            "outer alleles is therefore restored, while "
            "the middle allele differs from the "
            "corresponding parental combination.\n\n"
            "- ABC → A**b**C\n"
            "- abc → a**B**c\n\n"
            "*In this illustration, both crossover events "
            "involve the same two non-sister chromatids.*"
        )

    # --------------------------------------------------
    # Render the current stage
    # --------------------------------------------------

    def render(*args):

        events = get_events()
        current_step = stage.value

        # Each crossover has two stages:
        # 1. During crossing over
        # 2. After crossing over

        completed = current_step // 2

        crossing = current_step % 2 == 1

        final_stage = (
            current_step == 2 * len(events)
        )

        chromatids = get_chromatids(
            events,
            completed
        )

        with output:

            output.clear_output(wait=True)

            fig, ax = plt.subplots(
                figsize=(10, 5.5),
                layout='constrained'
            )

            # ------------------------------------------
            # Figure title
            # ------------------------------------------

            if crossing:

                title = (
                    f'During crossover {completed + 1}'
                )

            elif final_stage:

                title = 'Resulting chromatids'

            elif current_step == 0:

                title = 'Before crossing over'

            else:

                title = (
                    f'After crossover {completed}'
                )

            ax.set_title(
                title,
                fontsize=16,
                fontweight='bold',
                pad=15
            )

            # ------------------------------------------
            # Draw the chromatids
            # ------------------------------------------

            if crossing:

                event = events[completed]

                participating = event[:2]

                for i, genotype in enumerate(chromatids):

                    if i not in participating:

                        draw_chromatid(
                            ax,
                            genotype,
                            y_positions[i]
                        )

                draw_crossing_chromatids(
                    ax,
                    chromatids,
                    event
                )

            else:

                for i, genotype in enumerate(chromatids):

                    draw_chromatid(
                        ax,
                        genotype,
                        y_positions[i]
                    )

                if completed > 0:

                    highlight_segment(
                        ax,
                        events[completed - 1]
                    )

            # ------------------------------------------
            # Chromatid numbers and classifications
            # ------------------------------------------

            for i, genotype in enumerate(chromatids):

                y = y_positions[i]

                ax.text(
                    -0.25,
                    y,
                    str(i + 1),
                    ha='right',
                    va='center',
                    fontsize=11
                )

                if final_stage:

                    recombinant_class = classify(
                        genotype
                    )

                    ax.text(
                        6.35,
                        y + 0.09,
                        genotype,
                        va='center',
                        fontsize=14,
                        fontweight='bold'
                    )

                    ax.text(
                        6.35,
                        y - 0.15,
                        recombinant_class,
                        va='center',
                        fontsize=11,
                        color=class_colors[
                            recombinant_class
                        ],
                        fontweight='bold'
                    )

            # ------------------------------------------
            # Sister chromatid brackets
            # ------------------------------------------

            for y1, y2 in [
                (y_positions[0], y_positions[1]),
                (y_positions[2], y_positions[3])
            ]:

                ax.plot(
                    [-0.65, -0.85, -0.85, -0.65],
                    [y1, y1, y2, y2],
                    color='gray',
                    linewidth=1.5
                )

            ax.text(
                -1.0,
                3.2,
                'Sister\nchromatids',
                ha='right',
                va='center',
                fontsize=10
            )

            ax.text(
                -1.0,
                1.2,
                'Sister\nchromatids',
                ha='right',
                va='center',
                fontsize=10
            )

            # ------------------------------------------
            # Chromosome origin legend
            # ------------------------------------------

            handles = [
                Patch(
                    color=colors['upper'],
                    label='Original ABC homolog'
                ),
                Patch(
                    color=colors['lower'],
                    label='Original abc homolog'
                )
            ]

            ax.legend(
                handles=handles,
                loc='lower center',
                bbox_to_anchor=(0.5, -0.02),
                ncol=2,
                frameon=False
            )

            ax.set_xlim(-2.2, 8.0)
            ax.set_ylim(-0.3, 5.0)
            ax.axis('off')

            display(fig)
            plt.close(fig)

            # ------------------------------------------
            # Explanation of the current stage
            # ------------------------------------------

            if final_stage:

                display(Markdown(
                    final_explanation()
                ))

            elif current_step == 0:

                display(Markdown(
                    "The homologous chromosomes have "
                    "replicated and paired during prophase I "
                    "of meiosis. Each homolog consists of "
                    "two sister chromatids carrying the "
                    "same parental allele combination.\n\n"
                    "Click **Next** to initiate crossing over."
                ))

            elif crossing:

                event = events[completed]

                region = (
                    'A and B'
                    if event[2] == 1
                    else 'B and C'
                )

                display(Markdown(
                    f"A reciprocal exchange of chromosome "
                    f"segments occurs between non-sister "
                    f"chromatids 2 and 3, between genes "
                    f"**{region}**.\n\n"
                    f"Follow the blue and orange chromosome "
                    f"segments to see how new allele "
                    f"combinations are formed."
                ))

            else:

                display(Markdown(
                    f"Crossover {completed} is complete. "
                    f"The exchanged chromosome segments "
                    f"are highlighted in the illustration.\n\n"
                    f"Click **Next** to initiate the "
                    f"second crossover."
                ))

        # Update navigation
        previous_button.disabled = (
            current_step == 0
        )

        next_button.disabled = final_stage

        progress.value = (
            f'Step {current_step + 1} '
            f'of {2 * len(events) + 1}'
        )

    # --------------------------------------------------
    # Widget controls
    # --------------------------------------------------

    crossover_type = widgets.RadioButtons(
        options=[
            ('No crossover', 'none'),
            ('Single crossover between A and B', 'AB'),
            ('Single crossover between B and C', 'BC'),
            ('Double crossover', 'double')
        ],
        value='AB',
        description='Crossover:',
        style={
            'description_width': 'initial'
        },
        layout=widgets.Layout(width='auto')
    )

    stage = widgets.IntText(value=0)

    previous_button = widgets.Button(
        description='Previous',
        icon='arrow-left'
    )

    next_button = widgets.Button(
        description='Next',
        icon='arrow-right'
    )

    reset_button = widgets.Button(
        description='Reset',
        icon='refresh'
    )

    progress = widgets.Label()

    output = widgets.Output()

    # --------------------------------------------------
    # Button callbacks
    # --------------------------------------------------

    def next_step(button):

        if stage.value < 2 * len(get_events()):

            stage.value += 1

    def previous_step(button):

        if stage.value > 0:

            stage.value -= 1

    def reset(button):

        if stage.value != 0:
            stage.value = 0
        else:
            render()

    def change_configuration(*args):

        if stage.value != 0:
            stage.value = 0
        else:
            render()

    next_button.on_click(next_step)
    previous_button.on_click(previous_step)
    reset_button.on_click(reset)

    stage.observe(
        render,
        names='value'
    )

    crossover_type.observe(
        change_configuration,
        names='value'
    )

    render()

    return widgets.VBox([
        widgets.HTML(
            '<h3>Crossing over during meiosis I</h3>'
            '<p>Starting genotype: ABC/abc</p>'
        ),
        crossover_type,
        widgets.HBox([
            reset_button,
            previous_button,
            next_button,
            progress
        ]),
        output
    ])


display(crossing_over_widget())