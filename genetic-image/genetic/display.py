"""Affichage : fenêtre temps réel, avancement en console, courbes de convergence."""

import matplotlib.pyplot as plt


class LiveView:
    """Fenêtre mise à jour à chaque instantané : cible, individu, convergence."""

    def __init__(self, target, title=""):
        plt.ion()
        self.figure, self.axes = plt.subplots(1, 3, figsize=(12, 4.2))
        self.axes[0].imshow(target)
        self.axes[0].set_title("image cible")
        self.preview = self.axes[1].imshow(target)
        self.axes[1].set_title("meilleur individu")
        for axis in self.axes[:2]:
            axis.axis("off")
        self.best_curve, = self.axes[2].plot([], [], label="meilleur")
        self.mean_curve, = self.axes[2].plot([], [], label="moyenne", alpha=0.6)
        self.axes[2].set_xlabel("génération")
        self.axes[2].set_ylabel("ressemblance")
        self.axes[2].grid(alpha=0.3)
        self.axes[2].legend(loc="lower right")
        self.title = title
        self.generations, self.best, self.average = [], [], []

    def __call__(self, snapshot):
        self.generations.append(snapshot.generation)
        self.best.append(snapshot.score)
        self.average.append(snapshot.average)
        self.preview.set_data(snapshot.best)
        self.best_curve.set_data(self.generations, self.best)
        self.mean_curve.set_data(self.generations, self.average)
        self.axes[2].relim()
        self.axes[2].autoscale_view()
        self.figure.suptitle(f"{self.title}génération {snapshot.generation} · "
                             f"ressemblance {snapshot.score:.1%} · {snapshot.seconds:.0f} s")
        plt.pause(0.001)

    def hold(self):
        plt.ioff()
        plt.show()


class ConsoleProgress:
    """Les mêmes métriques, en console, pour la démonstration et la vidéo."""

    def __call__(self, snapshot):
        print(f"  génération {snapshot.generation:6}   ressemblance {snapshot.score:7.2%}"
              f"   moyenne {snapshot.average:7.2%}   {snapshot.seconds:6.1f} s")


def save_curve(history, path):
    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot([row[0] for row in history], [row[1] for row in history], label="meilleur")
    axis.plot([row[0] for row in history], [row[2] for row in history], label="moyenne", alpha=0.6)
    axis.set_xlabel("génération")
    axis.set_ylabel("ressemblance")
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=110)
    plt.close(figure)


def save_runs(runs, path, title):
    """Une courbe par configuration comparée."""
    figure, axis = plt.subplots(figsize=(8, 4.5))
    for label, history in runs:
        axis.plot([row[0] for row in history], [row[1] for row in history], label=label)
    axis.set_title(title)
    axis.set_xlabel("génération")
    axis.set_ylabel("ressemblance du meilleur individu")
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=110)
    plt.close(figure)
