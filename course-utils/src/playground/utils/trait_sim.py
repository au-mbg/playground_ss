import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import ipywidgets as widgets
from IPython.display import display


def quantitative_trait_widget():

    # 1. Simulate quantitative traits
    def simulate_polygenic_trait(n_loci, N, p, env_sd, rng):
        geno = rng.binomial(2, p, size=(N, n_loci))

        per_locus_effect = 1.0 / np.sqrt(n_loci)
        genetic_value = per_locus_effect * geno.sum(axis=1)

        env_noise = rng.normal(0, env_sd, size=N)
        phenotype = genetic_value + env_noise

        stim_traits_df = pd.DataFrame(
            geno,
            columns=[f"locus_{i+1}" for i in range(n_loci)]
        )

        stim_traits_df["genetic_value"] = genetic_value
        stim_traits_df["env_noise"] = env_noise
        stim_traits_df["phenotype"] = phenotype

        return stim_traits_df

    # 2. Create the function that updates the plots
    def update_plots(N, p, env_sd):

        # Use the same seed each time
        rng = np.random.default_rng(42)

        # Simulate 1, 2 and 3 loci
        one_loci = simulate_polygenic_trait(1, N, p, env_sd, rng)
        two_loci = simulate_polygenic_trait(2, N, p, env_sd, rng)
        three_loci = simulate_polygenic_trait(3, N, p, env_sd, rng)

        datasets = [one_loci, two_loci, three_loci]
        colors = ["tab:blue", "tab:orange", "tab:green"]

        # Calculate total '+' allele counts
        geno_sums = [
            df.filter(regex=r"^locus_").sum(axis=1)
            for df in datasets
        ]

        # 3. Plot phenotype histograms
        fig1, axes1 = plt.subplots(1, 3, figsize=(15, 4))

        for i, (df, color) in enumerate(zip(datasets, colors)):
            sns.histplot(
                df["phenotype"],
                bins=20,
                color=color,
                ax=axes1[i]
            )

            axes1[i].set_title(
                f"Quantitative trait ({i+1} {'locus' if i == 0 else 'loci'})"
            )
            axes1[i].set_xlabel("Trait value")
            axes1[i].set_ylabel("Count")

        fig1.suptitle(
            f"Phenotype distributions "
            f"(N={N}, p={p:.2f}, environmental SD={env_sd:.2f})"
        )

        fig1.tight_layout()
        plt.show()
        plt.close(fig1)

        # 4. Plot genotype–phenotype scatter plots
        fig2, axes2 = plt.subplots(1, 3, figsize=(15, 4))

        for i, (df, geno_sum, color) in enumerate(
            zip(datasets, geno_sums, colors)
        ):
            axes2[i].scatter(
                geno_sum,
                df["phenotype"],
                alpha=0.6,
                color=color
            )

            axes2[i].set_title(
                f"{i+1} {'locus' if i == 0 else 'loci'}"
            )
            axes2[i].set_xlabel("Total '+' alleles")
            axes2[i].set_ylabel("Trait value")

        fig2.suptitle("Genotype–phenotype relationships")
        fig2.tight_layout()
        plt.show()
        plt.close(fig2)

    # 5. Create interactive controls
    N_slider = widgets.IntSlider(
        value=500,
        min=100,
        max=2000,
        step=100,
        description="Population N:",
        continuous_update=False,
        style={"description_width": "initial"}
    )

    p_slider = widgets.FloatSlider(
        value=0.5,
        min=0,
        max=1,
        step=0.05,
        description="Allele freq p:",
        readout_format=".2f",
        continuous_update=False,
        style={"description_width": "initial"}
    )

    env_slider = widgets.FloatSlider(
        value=0.2,
        min=0,
        max=2,
        step=0.05,
        description="Environmental SD:",
        readout_format=".2f",
        continuous_update=False,
        style={"description_width": "initial"}
    )

    # 6. Connect controls to the plotting function
    output = widgets.interactive_output(
        update_plots,
        {
            "N": N_slider,
            "p": p_slider,
            "env_sd": env_slider
        }
    )

    # 7. Return the complete widget
    return widgets.VBox([
        N_slider,
        p_slider,
        env_slider,
        output
    ])