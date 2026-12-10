#@title Utility functions
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from ipywidgets import interact, Dropdown, FloatSlider

def haldane_mapping_function(RF):
    """
    Convert recombination frequency to map distance using Haldane's function.
    m = -50 * ln(1 - 2*RF)
    Asymptotes to infinity as RF → 0.5 (genes on opposite chromosome ends).
    """
    if RF >= 0.5:
        return np.inf  # Mathematically correct: map distance → ∞ as RF → 0.5
    return -50 * np.log(1 - 2 * RF)

def inverse_haldane(map_distance):
    """
    Convert map distance back to recombination frequency.
    RF = 0.5 * (1 - e^(-m/50))
    """
    return 0.5 * (1 - np.exp(-map_distance / 50))

def visualize_rf_vs_map_distance(selected_RF):
    # Use values strictly below 0.5 to avoid infinity issues in plotting
    RF_values = np.linspace(0, 0.499, 300)
    map_distances = np.array([-50 * np.log(1 - 2 * rf) for rf in RF_values])
    differences = map_distances - RF_values * 100

    selected_map = haldane_mapping_function(selected_RF)
    expected_linear = selected_RF * 100

    print(f"Selected recombination frequency: {selected_RF:.3f} ({selected_RF*100:.1f}%)")
    print("\nIf there were NO double crossovers:")
    print(f"  Map distance would be: {expected_linear:.2f} cM")
    print("\nUsing Haldane's mapping function (accounts for double crossovers):")
    print(f"  Map distance is: {selected_map:.2f} cM")
    print(f"\nDifference: {selected_map - expected_linear:.2f} cM")
    print("This difference increases as genes get farther apart,")
    print("approaching infinity as RF → 50% (unlinked genes).\n")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Left: RF vs map distance curve
    ax1.plot(RF_values * 100, map_distances, 'b-', linewidth=2, label='Haldane function')
    ax1.plot([0, 50], [0, 50], 'r--', linewidth=2, label='No double crossovers (linear)')
    ax1.scatter([selected_RF * 100], [selected_map], color='red', s=100, zorder=5,
                label='Your selection')
    ax1.axhline(selected_map, color='gray', linestyle=':', alpha=0.5)
    ax1.axvline(selected_RF * 100, color='gray', linestyle=':', alpha=0.5)
    ax1.set_xlabel('Recombination Frequency (%)', fontsize=12)
    ax1.set_ylabel('Map Distance (cM)', fontsize=12)
    ax1.set_title('Recombination Frequency vs Map Distance', fontsize=13, weight='bold')
    ax1.legend()
    ax1.grid(alpha=0.3)
    ax1.set_xlim(0, 50)
    ax1.set_ylim(0, 75)

    # Right: Difference curve — correctly asymptotes as RF → 50%
    ax2.plot(RF_values * 100, differences, 'purple', linewidth=2)
    if selected_RF < 0.499:
        ax2.scatter([selected_RF * 100], [selected_map - expected_linear],
                    color='red', s=100, zorder=5)
    ax2.axhline(0, color='black', linestyle='-', linewidth=0.5)
    ax2.set_xlabel('Recombination Frequency (%)', fontsize=12)
    ax2.set_ylabel('Difference (cM)', fontsize=12)
    ax2.set_title('Extra distance from undetected double crossovers', fontsize=13, weight='bold')
    ax2.grid(alpha=0.3)
    ax2.set_xlim(0, 50)
    ax2.set_ylim(0, max(differences[np.isfinite(differences)]) * 1.1)

    # Add asymptote annotation
    ax2.annotate('→ ∞ as RF → 50%\n(completely unlinked)',
                 xy=(48, max(differences) * 0.85),
                 fontsize=10, color='purple', ha='right')

    plt.tight_layout()
    plt.show()

def simulate_crossovers(num_individuals, crossover_prob):
    """
    Simulate meiotic events with crossovers between two loci.
    """
    # For each individual, determine number of crossovers
    crossover_counts = np.random.poisson(crossover_prob, num_individuals)

    # Odd number of crossovers = recombinant
    # Even number of crossovers = parental
    recombinants = crossover_counts % 2 == 1

    results = {
        'total': num_individuals,
        'no_crossover': np.sum(crossover_counts == 0),
        'single_crossover': np.sum(crossover_counts == 1),
        'double_crossover': np.sum(crossover_counts == 2),
        'triple_plus': np.sum(crossover_counts >= 3),
        'recombinants': np.sum(recombinants),
        'parentals': np.sum(~recombinants),
        'total_crossovers': np.sum(crossover_counts),
        'avg_crossovers_per_meiosis': np.mean(crossover_counts)
    }

    return results

def visualize_crossovers_vs_recombinants(map_distance_input):
    """
    Show how crossovers relate to observed recombinants.
    """
    # Convert map distance to expected crossovers per meiosis
    crossover_rate = map_distance_input / 100

    # Simulate
    np.random.seed(42)
    results = simulate_crossovers(10000, crossover_rate)

    observed_RF = results['recombinants'] / results['total']

    print(f"Map distance: {map_distance_input} cM")
    print(f"Expected crossovers per meiosis: {crossover_rate:.3f}")
    print("\nResults from 10,000 simulated meioses:")
    print(f"  No crossover: {results['no_crossover']:,} ({results['no_crossover']/results['total']*100:.1f}%)")
    print(f"  Single crossover: {results['single_crossover']:,} ({results['single_crossover']/results['total']*100:.1f}%)")
    print(f"  Double crossover: {results['double_crossover']:,} ({results['double_crossover']/results['total']*100:.1f}%)")
    print(f"  Triple+ crossover: {results['triple_plus']:,} ({results['triple_plus']/results['total']*100:.1f}%)")
    print(f"\nTotal crossovers: {results['total_crossovers']:,}")
    print(f"Average crossovers per meiosis: {results['avg_crossovers_per_meiosis']:.3f}")
    print(f"\nRecombinants observed: {results['recombinants']:,} ({observed_RF*100:.2f}%)")
    print(f"Parental types: {results['parentals']:,} ({results['parentals']/results['total']*100:.2f}%)")
    print("\nKey insight: Even crossovers restore parental → RF underestimates crossover frequency!\n")

    # Visualize
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Crossover distribution
    categories = ['None', 'Single', 'Double', 'Triple+']
    counts = [results['no_crossover'], results['single_crossover'],
              results['double_crossover'], results['triple_plus']]
    colors = ['lightblue', 'lightcoral', 'lightgreen', 'plum']

    bars = ax1.bar(categories, counts, color=colors, edgecolor='black', linewidth=1.5)
    ax1.set_ylabel('Number of meioses', fontsize=12)
    ax1.set_title(f'Crossover Distribution (map distance = {map_distance_input} cM)',
                  fontsize=13, weight='bold')
    ax1.grid(axis='y', alpha=0.3)

    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{count:,}\n({count/results["total"]*100:.1f}%)',
                ha='center', va='bottom', fontsize=10)

    # Parental vs recombinant
    outcome_cats = ['Parental\n(even crossovers)', 'Recombinant\n(odd crossovers)']
    outcome_counts = [results['parentals'], results['recombinants']]
    outcome_colors = ['skyblue', 'salmon']

    bars2 = ax2.bar(outcome_cats, outcome_counts, color=outcome_colors,
                    edgecolor='black', linewidth=1.5)
    ax2.set_ylabel('Number of gametes', fontsize=12)
    ax2.set_title('Observable Phenotype', fontsize=13, weight='bold')
    ax2.grid(axis='y', alpha=0.3)

    for bar, count in zip(bars2, outcome_counts):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{count:,}\n({count/results["total"]*100:.1f}%)',
                ha='center', va='bottom', fontsize=11, weight='bold')

    plt.tight_layout()
    plt.show()

def generate_three_point_data_correct(gene_order, dist_12, dist_23, sample_size=1000):
    """
    Generate simulated three-point cross data with CORRECT genotype assignments.
    gene_order: string like 'ABC' specifying order on chromosome (1-2-3)
    dist_12: map distance between first and second gene
    dist_23: map distance between second and third gene

    Key principle: DCO switches ONLY the middle gene relative to parentals
    """
    # Calculate probabilities
    RF_12 = inverse_haldane(dist_12)
    RF_23 = inverse_haldane(dist_23)

    # Approximate class frequencies (no interference)
    P_no_CO = (1 - RF_12) * (1 - RF_23)
    P_CO_region1 = RF_12 * (1 - RF_23)
    P_CO_region2 = (1 - RF_12) * RF_23
    P_CO_both = RF_12 * RF_23

    gene1, gene2, gene3 = gene_order[0], gene_order[1], gene_order[2]

    # Parental chromosomes: all dominant linked or all recessive linked
    # Notation: ABC means A+B+C+ (all dominant on same chromosome)
    parental_1 = f"{gene1} {gene2} {gene3}"
    parental_2 = f"{gene1.lower()} {gene2.lower()} {gene3.lower()}"

    # Single crossover region 1 (between gene1 and gene2)
    # Swaps relationship between gene1 and (gene2-gene3 unit)
    sco1_1 = f"{gene1.lower()} {gene2} {gene3}"
    sco1_2 = f"{gene1} {gene2.lower()} {gene3.lower()}"

    # Single crossover region 2 (between gene2 and gene3)
    # Swaps relationship between (gene1-gene2 unit) and gene3
    sco2_1 = f"{gene1} {gene2} {gene3.lower()}"
    sco2_2 = f"{gene1.lower()} {gene2.lower()} {gene3}"

    # Double crossover (in BOTH regions)
    # ONLY the middle gene switches relative to the outer two
    dco_1 = f"{gene1} {gene2.lower()} {gene3}"
    dco_2 = f"{gene1.lower()} {gene2} {gene3.lower()}"

    # Generate counts
    counts = {
        'Parental_1': int(sample_size * P_no_CO / 2),
        'Parental_2': int(sample_size * P_no_CO / 2),
        'SCO_region1_1': int(sample_size * P_CO_region1 / 2),
        'SCO_region1_2': int(sample_size * P_CO_region1 / 2),
        'SCO_region2_1': int(sample_size * P_CO_region2 / 2),
        'SCO_region2_2': int(sample_size * P_CO_region2 / 2),
        'DCO_1': int(sample_size * P_CO_both / 2),
        'DCO_2': int(sample_size * P_CO_both / 2),
    }

    # Adjust to match sample size
    total = sum(counts.values())
    counts['Parental_1'] += sample_size - total

    genotypes = {
        'Parental_1': parental_1,
        'Parental_2': parental_2,
        'SCO_region1_1': sco1_1,
        'SCO_region1_2': sco1_2,
        'SCO_region2_1': sco2_1,
        'SCO_region2_2': sco2_2,
        'DCO_1': dco_1,
        'DCO_2': dco_2,
    }

    return counts, genotypes, RF_12, RF_23, gene1, gene2, gene3

def analyze_three_point_cross_correct(gene_order_input, dist_12_input, dist_23_input):
    """
    Interactive three-point cross analyzer with CORRECT logic.
    """
    counts, genotypes, RF_12, RF_23, g1, g2, g3 = generate_three_point_data_correct(
        gene_order_input, dist_12_input, dist_23_input, sample_size=1000
    )

    print(f"Gene order on chromosome: {gene_order_input}")
    print(f"Distance {g1}-{g2}: {dist_12_input} cM → RF = {RF_12:.4f}")
    print(f"Distance {g2}-{g3}: {dist_23_input} cM → RF = {RF_23:.4f}")
    print(f"\nSimulated testcross: {g1} {g2} {g3} / {g1.lower()} {g2.lower()} {g3.lower()} "
          f"× {g1.lower()} {g2.lower()} {g3.lower()} / {g1.lower()} {g2.lower()} {g3.lower()}\n")
    print("(Capital = dominant allele, lowercase = recessive allele)")
    print("(All testcross progeny are heterozygous at recessive parent's loci)\n")

    # Create results table
    data_rows = []
    for key in ['Parental_1', 'Parental_2', 'SCO_region1_1', 'SCO_region1_2',
                'SCO_region2_1', 'SCO_region2_2', 'DCO_1', 'DCO_2']:
        phenotype_class = 'Parental' if 'Parental' in key else \
                         (f'SCO Region I ({g1}-{g2})' if 'region1' in key else \
                          (f'SCO Region II ({g2}-{g3})' if 'region2' in key else 'Double CO'))
        data_rows.append({
            'Gamete from heterozygote': genotypes[key],
            'Count': counts[key],
            'Class': phenotype_class
        })

    df = pd.DataFrame(data_rows)

    print("Progeny classes (gamete from heterozygous parent):")
    print(df.to_string(index=False))

    df_summary = df.groupby('Class')['Count'].sum().reset_index()
    df_summary['Percentage'] = (df_summary['Count'] / 1000 * 100).round(1)

    print("\nSummary by class:")
    print(df_summary.to_string(index=False))

    print("\n--- HOW TO DETERMINE GENE ORDER ---")
    print(f"1. Identify PARENTAL classes (most frequent): {counts['Parental_1'] + counts['Parental_2']} total")
    print(f"   Parental 1: {genotypes['Parental_1']}")
    print(f"   Parental 2: {genotypes['Parental_2']}")

    print(f"\n2. Identify DOUBLE CROSSOVER classes (least frequent): {counts['DCO_1'] + counts['DCO_2']} total")
    print(f"   DCO 1: {genotypes['DCO_1']}")
    print(f"   DCO 2: {genotypes['DCO_2']}")

    print("\n3. Compare parentals vs DCO to find the middle gene:")
    print(f"   • Parental 1: {genotypes['Parental_1']}")
    print(f"   • DCO 1:      {genotypes['DCO_1']}")
    print(f"   → Gene {g2} switched (was with {g1} and {g3}, now alone)")
    print(f"   → {g2} is the MIDDLE gene")

    print(f"\n4. Gene order confirmed: {g1}——{g2}——{g3}\n")

    # Visualize
    fig, ax = plt.subplots(figsize=(12, 6))

    classes_order = ['Parental', f'SCO Region I ({g1}-{g2})', f'SCO Region II ({g2}-{g3})', 'Double CO']
    class_counts = [df_summary[df_summary['Class'] == c]['Count'].values[0] if len(df_summary[df_summary['Class'] == c]) > 0 else 0
                    for c in classes_order]
    colors_map = {'Parental': 'skyblue', f'SCO Region I ({g1}-{g2})': 'lightcoral',
                  f'SCO Region II ({g2}-{g3})': 'lightgreen', 'Double CO': 'gold'}
    colors = [colors_map[c] for c in classes_order]

    bars = ax.bar(classes_order, class_counts, color=colors, edgecolor='black', linewidth=2)
    ax.set_ylabel('Number of progeny', fontsize=12)
    ax.set_title(f'Three-Point Cross Results: {gene_order_input} gene order\n'
                 f'({dist_12_input} cM between {g1}-{g2}, {dist_23_input} cM between {g2}-{g3})',
                 fontsize=13, weight='bold')
    ax.grid(axis='y', alpha=0.3)

    for bar, count in zip(bars, class_counts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{count}\n({count/10:.1f}%)',
                ha='center', va='bottom', fontsize=11, weight='bold')

    plt.tight_layout()
    plt.show()