import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output


def genetic_drift_widget():

    rng = np.random.default_rng()

    # Simulate genetic drift across generations
    def simulate_population(N, p_initial, generations, replicates):

        n_alleles = 2 * N

        frequencies = np.zeros((replicates, generations + 1))

        # Ensure an integer number of allele copies
        frequencies[:, 0] = (
            round(p_initial * n_alleles) / n_alleles
        )

        for t in range(generations):

            frequencies[:, t + 1] = rng.binomial(
                n_alleles,
                frequencies[:, t]
            ) / n_alleles

        return frequencies

    # Simulate until fixation or loss
    def simulate_until_fixation(N, p_initial, replicates=10000):

        n_alleles = 2 * N

        allele_counts = np.full(
            replicates,
            round(p_initial * n_alleles),
            dtype=int
        )

        active = (allele_counts > 0) & (allele_counts < n_alleles)

        while np.any(active):

            allele_counts[active] = rng.binomial(
                n_alleles,
                allele_counts[active] / n_alleles
            )

            active = (
                (allele_counts > 0)
                & (allele_counts < n_alleles)
            )

        fixed = np.sum(allele_counts == n_alleles)
        lost = np.sum(allele_counts == 0)

        return fixed, lost

    # Plot allele frequency trajectories
    def plot_population(ax, frequencies, N):

        generations = frequencies.shape[1] - 1
        time = np.arange(generations + 1)

        colors = plt.get_cmap("tab20")

        for i, trajectory in enumerate(frequencies):

            ax.plot(
                time,
                trajectory,
                color=colors(i % 20),
                linewidth=1.5,
                alpha=0.75
            )

        ax.axhline(
            frequencies[0, 0],
            color="black",
            linestyle="--",
            linewidth=1,
            alpha=0.5,
            label="Initial allele frequency"
        )

        ax.set(
            title=f"Population size: {N} individuals",
            xlabel="Generation",
            ylabel="Allele frequency (p)",
            xlim=(0, generations),
            ylim=(-0.02, 1.02)
        )

        ax.grid(alpha=0.2)
        ax.legend(loc="upper right")

    # Widget controls
    style = {"description_width": "initial"}

    population_1 = widgets.IntSlider(
        value=10,
        min=5,
        max=1000,
        step=5,
        description="Population 1:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="48%")
    )

    population_2 = widgets.IntSlider(
        value=100,
        min=5,
        max=1000,
        step=5,
        description="Population 2:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="48%")
    )

    p_slider = widgets.FloatSlider(
        value=0.5,
        min=0.01,
        max=0.99,
        step=0.01,
        description="Initial allele frequency (p):",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="65%")
    )

    generation_slider = widgets.IntSlider(
        value=100,
        min=10,
        max=500,
        step=10,
        description="Generations:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="65%")
    )

    replicate_slider = widgets.IntSlider(
        value=20,
        min=5,
        max=100,
        step=5,
        description="Independent populations:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="65%")
    )

    starting_condition = widgets.RadioButtons(
        options=[
            ("Specified initial allele frequency", "frequency"),
            ("Single copy of a new neutral mutation", "mutation")
        ],
        value="frequency",
        description="Starting condition:",
        style=style,
        layout=widgets.Layout(width="100%")
    )

    repeat_button = widgets.Button(
        description="Repeat simulation",
        icon="refresh",
        layout=widgets.Layout(width="180px")
    )

    fixation_button = widgets.Button(
        description="Simulate until fixation or loss",
        icon="play",
        layout=widgets.Layout(width="280px")
    )

    output = widgets.Output()
    fixation_output = widgets.Output()

    # Determine initial allele frequency
    def get_initial_frequency(N):

        if starting_condition.value == "mutation":
            return 1 / (2 * N)

        return round(p_slider.value * 2 * N) / (2 * N)

    # Update trajectory simulation
    def update(*args):

        p_slider.disabled = (
            starting_condition.value == "mutation"
        )

        with fixation_output:
            clear_output()

        with output:

            clear_output(wait=True)

            N1 = population_1.value
            N2 = population_2.value

            p1 = get_initial_frequency(N1)
            p2 = get_initial_frequency(N2)

            generations = generation_slider.value
            replicates = replicate_slider.value

            frequencies_1 = simulate_population(
                N1, p1, generations, replicates
            )

            frequencies_2 = simulate_population(
                N2, p2, generations, replicates
            )

            # Create graphs
            fig, axes = plt.subplots(
                2, 1,
                figsize=(10, 9),
                sharex=True,
                layout="constrained"
            )

            plot_population(axes[0], frequencies_1, N1)
            plot_population(axes[1], frequencies_2, N2)

            plt.show()
            plt.close(fig)

            # Summarize simulation outcomes
            results = []

            for label, N, frequencies in [
                ("Population 1", N1, frequencies_1),
                ("Population 2", N2, frequencies_2)
            ]:

                final = frequencies[:, -1]

                fixed = np.sum(final == 1)
                lost = np.sum(final == 0)
                segregating = np.sum(
                    (final > 0) & (final < 1)
                )

                results.append({
                    "Population": label,
                    "Population size": N,
                    "Initial p": frequencies[0, 0],
                    "Mean final p": np.mean(final),
                    "Fixed": fixed,
                    "Lost": lost,
                    "Still segregating": segregating
                })

            results = pd.DataFrame(results)

            display(
                results.round(4).set_index("Population")
            )

    # Large-scale fixation simulation
    def fixation_analysis(button):

        fixation_button.disabled = True

        try:

            with fixation_output:

                clear_output(wait=True)

                replicates = 10000

                print(
                    f"Simulating {replicates:,} independent "
                    "populations for each population size..."
                )

                results = []

                for label, N in [
                    ("Population 1", population_1.value),
                    ("Population 2", population_2.value)
                ]:

                    p_initial = get_initial_frequency(N)

                    fixed, lost = simulate_until_fixation(
                        N,
                        p_initial,
                        replicates
                    )

                    results.append({
                        "Population": label,
                        "Population size": N,
                        "Initial p": p_initial,
                        "Fixed": fixed,
                        "Lost": lost,
                        "Fixation (%)": 100 * fixed / replicates,
                        "Loss (%)": 100 * lost / replicates
                    })

                clear_output(wait=True)

                print(
                    f"Results from {replicates:,} independent "
                    "simulations per population size:"
                )

                display(
                    pd.DataFrame(results)
                    .round(4)
                    .set_index("Population")
                )

        finally:

            fixation_button.disabled = False

    # Connect controls
    controls = [
        population_1,
        population_2,
        p_slider,
        generation_slider,
        replicate_slider,
        starting_condition
    ]

    for control in controls:
        control.observe(update, names="value")

    repeat_button.on_click(update)
    fixation_button.on_click(fixation_analysis)

    # Display widget
    display(widgets.VBox([

        widgets.HTML("<b>Population sizes</b>"),

        widgets.HBox([
            population_1,
            population_2
        ]),

        starting_condition,
        p_slider,
        generation_slider,
        replicate_slider,
        repeat_button,
        output,

        widgets.HTML(
            "<hr><b>Probability of eventual fixation</b>"
        ),

        widgets.HTML(
            "Simulate 10,000 independent populations for each "
            "population size until the allele becomes fixed or lost."
        ),

        fixation_button,
        fixation_output

    ]))

    update()