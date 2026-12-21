from .flowers import flower_garden_widget
from .meiosis import meiosis_ordering_widget
from .mitosis import mitosis_widget
from .dihybrid_common import dihybrid_inheritance_widget
from .flowers_2 import polygenic_inheritance_widget
from .cytoplasmic_inh import chloroplast_inheritance_widget
from .dihybrid_part1 import single_genotype_widget
from .dihybrid_part2 import multiple_genotypes_widget
from .dihybrid_part3 import phenotype_probability_widget
from .trait_sim import quantitative_trait_widget
from .endosperm_inh import endosperm_inheritance_widget
from .recombination import mouse_recombination_widget
from .recombination1 import crossing_over_widget
from .interactive_gen_recom import (
    visualize_rf_vs_map_distance,
    visualize_crossovers_vs_recombinants,
    analyze_three_point_cross_correct,
)
from .biochemical_pathway import biochemical_pathway_widget
from .seq_cover import sequencing_coverage_widget
from .monte_carlo import simulate_two_children_inheritance_mc, simulate_one_child_inheritance_mc, one_child_convergence, make_colors
from .trait_stim import generate_mendelian_quantitative_comparison
from .mtdna_inh import mitochondrial_bottleneck_widget
from .nat_select import natural_selection_widget 
from .genetic_drift import genetic_drift_widget
from .duplicate_gene import gene_duplication_widget


def __getattr__(name):
    if name == "mutant_growth_widget":
        from .mutant_cha import mutant_growth_widget

        return mutant_growth_widget
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
