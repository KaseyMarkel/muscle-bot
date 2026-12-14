import os
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "figures")
os.makedirs(FIG, exist_ok=True)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
C = {"P": "#2a6fb0", "F": "#d9822b", "v1": "#b03a2e", "v2": "#2e8b57", "gray": "0.5"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 110})

def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, name + ".png"), dpi=160)
    plt.close(fig)
