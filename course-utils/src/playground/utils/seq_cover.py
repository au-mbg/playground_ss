import numpy as np
import matplotlib.pyplot as plt
import ipywidgets as widgets
from IPython.display import display, clear_output
from matplotlib.patches import Rectangle


def sequencing_coverage_widget():
    """Simulate uniform, error-free reads from a linear 1000 bp genome."""
    G = 1000
    n = widgets.IntSlider(value=25, min=5, max=200, step=5, description='Reads', continuous_update=False)
    length = widgets.IntSlider(value=80, min=20, max=200, step=10, description='Read length', continuous_update=False)
    repeat = widgets.Button(description='Repeat sequencing', icon='refresh')
    out = widgets.Output()
    rng = np.random.default_rng()
    def draw(*_):
        starts = rng.integers(0, G-length.value+1, size=n.value)
        coverage = np.zeros(G, dtype=int)
        for start in starts:
            coverage[start:start+length.value] += 1
        covered = coverage > 0
        regions = np.count_nonzero(covered & ~np.r_[False, covered[:-1]])
        with out:
            clear_output(wait=True)
            fig, (ax, ax2) = plt.subplots(2, 1, figsize=(10, 5), sharex=True, gridspec_kw={'height_ratios':[2,1]})
            # Pack reads into tracks without overlapping within a track.
            ends = []
            for start in sorted(starts):
                end = start + length.value
                track = next((i for i, last in enumerate(ends) if last + 2 <= start), len(ends))
                if track == len(ends):
                    ends.append(end)
                else:
                    ends[track] = end
                ax.add_patch(Rectangle((start, track - .32), length.value, .64,
                                       facecolor='#628fbe', edgecolor='#345d85', linewidth=.4))
            ax.set_ylim(len(ends)-.35, -.7)
            ax.set_title('Reads aligned to their original genomic positions')
            ax.set_xlim(0, G)
            ax.set_ylabel('Sequencing reads')
            ax.set_yticks([])
            ax2.fill_between(np.arange(G), coverage, step='mid', color='#628fbe', alpha=.65)
            ax2.fill_between(np.arange(G), 0, 1, where=~covered, step='mid', color='#c65d5d', label='Uncovered')
            ax2.set(xlabel='Genome position (bp)', ylabel='Reads per base', xlim=(0,G))
            ax2.legend(loc='upper right')
            fig.tight_layout()
            plt.show()
            plt.close(fig)
            print(f'Genome covered: {covered.mean()*100:.1f}%')
            print(f'Uncovered bases: {(~covered).sum()} bp')
            print(f'Continuous covered regions: {regions}')
            print('Covered regions are not necessarily assembled contigs.')
    n.observe(draw, names='value'); length.observe(draw, names='value'); repeat.on_click(draw)
    display(widgets.VBox([n,length,repeat,out])); draw()