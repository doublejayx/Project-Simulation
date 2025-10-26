# visualize.py
import matplotlib.pyplot as plt

def plot_hist_wait_service(stats):
    plt.figure()
    plt.hist(stats.wait, bins=20, color='skyblue', edgecolor='black')
    plt.title("Distribution of Waiting Time (min)")
    plt.xlabel("Minutes")
    plt.ylabel("Number of Customers")

    plt.figure()
    plt.hist(stats.service, bins=20, color='lightgreen', edgecolor='black')
    plt.title("Distribution of Service Time (min)")
    plt.xlabel("Minutes")
    plt.ylabel("Number of Customers")

    plt.tight_layout()
    plt.show()
