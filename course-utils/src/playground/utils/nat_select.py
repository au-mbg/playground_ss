import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output


def natural_selection_widget():

    def simulate(p_initial, w_AA, w_Aa, w_aa, generations):

        # Calculate allele frequencies across generations
        p = np.zeros(generations + 1)
        p[0] = p_initial

        for t in range(generations):

            q = 1 - p[t]

            # Mean fitness of the population
            w_mean = (
                p[t]**2 * w_AA
                + 2 * p[t] * q * w_Aa
                + q**2 * w_aa
            )

            # Handle populations without surviving individuals
            if w_mean == 0:
                p[t + 1:] = np.nan
                break

            # Allele frequency in the next generation
            p[t + 1] = (
                p[t]**2 * w_AA
                + p[t] * q * w_Aa
            ) / w_mean

            p[t + 1] = np.clip(p[t + 1], 0, 1)

        q = 1 - p
        time = np.arange(generations + 1)

        # Plot allele frequencies
        fig, ax = plt.subplots(
            figsize=(10, 5),
            layout="constrained"
        )

        ax.plot(
            time, p,
            color="#4477AA",
            linewidth=2.5,
            label="Allele A (p)"
        )

        ax.plot(
            time, q,
            color="#CC6677",
            linewidth=2.5,
            linestyle="--",
            label="Allele a (q)"
        )

        ax.set(
            title="Allele frequencies across generations",
            xlabel="Generation",
            ylabel="Allele frequency",
            xlim=(0, generations),
            ylim=(-0.02, 1.02)
        )

        ax.legend()
        ax.grid(alpha=0.2)

        plt.show()
        plt.close(fig)

        # Display selected allele frequencies
        selected_generations = [0, 1, generations]
        selected_generations = list(dict.fromkeys(selected_generations))

        results = pd.DataFrame({
            "Generation": selected_generations,
            "Allele A (p)": p[selected_generations],
            "Allele a (q)": q[selected_generations]
        })

        display(results.round(4).set_index("Generation"))

        if np.isnan(p).any():
            print(
                "No individuals survive selection. "
                "Subsequent allele frequencies are undefined."
            )

    # Widget controls
    style = {"description_width": "initial"}

    p_slider = widgets.FloatSlider(
        value=0.5,
        min=0,
        max=1,
        step=0.01,
        description="Initial allele frequency (p):",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="65%")
    )

    w_AA_slider = widgets.FloatSlider(
        value=1,
        min=0,
        max=1,
        step=0.05,
        description="A/A:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="32%")
    )

    w_Aa_slider = widgets.FloatSlider(
        value=1,
        min=0,
        max=1,
        step=0.05,
        description="A/a:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="32%")
    )

    w_aa_slider = widgets.FloatSlider(
        value=0.7,
        min=0,
        max=1,
        step=0.05,
        description="a/a:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="32%")
    )

    generation_slider = widgets.IntSlider(
        value=50,
        min=1,
        max=500,
        step=1,
        description="Generations:",
        continuous_update=False,
        style=style,
        layout=widgets.Layout(width="65%")
    )

    fitness_label = widgets.HTML(
        "<b>Relative fitness of each genotype</b>"
    )

    fitness_controls = widgets.HBox([
        w_AA_slider,
        w_Aa_slider,
        w_aa_slider
    ])

    reset_button = widgets.Button(
        description="Reset parameters",
        icon="refresh",
        layout=widgets.Layout(width="180px")
    )

    output = widgets.Output()

    controls = [
        p_slider,
        w_AA_slider,
        w_Aa_slider,
        w_aa_slider,
        generation_slider
    ]

    # Update simulation
    def update(*args):

        with output:
            clear_output(wait=True)

            simulate(
                p_slider.value,
                w_AA_slider.value,
                w_Aa_slider.value,
                w_aa_slider.value,
                generation_slider.value
            )

    # Reset to the conditions from Exercise 14
    def reset(button):

        for control in controls:
            control.unobserve(update, names="value")

        p_slider.value = 0.5
        w_AA_slider.value = 1
        w_Aa_slider.value = 1
        w_aa_slider.value = 0.7
        generation_slider.value = 50

        for control in controls:
            control.observe(update, names="value")

        update()

    for control in controls:
        control.observe(update, names="value")

    reset_button.on_click(reset)

    # Display widget
    display(widgets.VBox([
        p_slider,
        fitness_label,
        fitness_controls,
        generation_slider,
        reset_button,
        output
    ]))

    update()